#!/usr/bin/env bash
# codex-review.sh <prompt-file> <name> — run one read-only Codex review non-interactively.
#
# A second opinion during development, and the merge review under the core "Autonomy"
# checklist. Run it from the playbook, from inside the repo under review:
#   "$PLAYBOOK_HOME"/tools/codex-review.sh <prompt-file> <name>
# Codex runs under a permissions profile built from the ":workspace" built-in: it writes only
# to a fresh temp workspace, and the OS denies it reads of the personal folders in DENY_READ.
# A repo inside one of them (a project under ~/Documents) stays readable: the script denies
# that folder's other entries instead, because a nested "read" can't override a parent
# "deny" (probed on codex-cli 0.163).
# Its final message lands in /private/tmp/codex-reviews/<name>-<time>/review.md. Findings
# are inputs, not approvals.
#
# The model is Codex's own default (`model` in ~/.codex/config.toml, else the CLI's), so reviews
# follow it when it changes. Effort is set here, because that default can be low.
# Medium is a trial that began 2026-12-16; it was high before.
#
# The model that ran comes from Codex's own session log. It's printed, added to the end of
# review.md, and kept in REVIEW_LOG, one line per review; a changed default prints a warning.
# If Codex changes its log format the model reads "unknown", and the review still counts.
#
# Overrides: CODEX_BIN, CODEX_MODEL, CODEX_EFFORT, CODEX_TIER, CODEX_REVIEW_LOG.
set -euo pipefail
CODEX="${CODEX_BIN:-/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex}"
EFFORT="${CODEX_EFFORT:-medium}"
TIER="${CODEX_TIER:-priority}"
REVIEW_LOG="${CODEX_REVIEW_LOG:-$HOME/.config/playbook/codex-reviews.tsv}"
DENY_READ=("$HOME/Documents" "$HOME/Desktop" "$HOME/Downloads" "$HOME/Library/Mobile Documents"
           "$HOME/Library/Mail" "$HOME/Library/Messages" "$HOME/.ssh" "$HOME/.aws")

usage() { echo "usage: codex-review.sh <prompt-file> <name>" >&2; exit 2; }
fail() { echo "✗ $*" >&2; exit 2; }
[[ $# -eq 2 ]] || usage
PROMPT_FILE="$1" NAME="$2"
[[ "$NAME" =~ ^[a-z0-9][a-z0-9-]*$ ]] || fail "name must match [a-z0-9-]+: $NAME"
[[ -f "$PROMPT_FILE" ]] || fail "prompt file not found: $PROMPT_FILE"
[[ -x "$CODEX" ]] || fail "codex CLI not found: $CODEX"
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
[[ -n "$REPO_ROOT" ]] && REPO_ROOT="$(cd "$REPO_ROOT" && pwd -P)"

deny=""
add_deny() { local p="${1//\\/\\\\}"; p="${p//\"/\\\"}"; deny+="${deny:+, }\"$p\"=\"deny\""; }
for d in "${DENY_READ[@]}"; do
  if [[ -z "$REPO_ROOT" || "$REPO_ROOT/" != "$d/"* ]]; then add_deny "$d"; continue; fi
  while [[ "$d" != "$REPO_ROOT" ]]; do   # deny the siblings at each level down to the repo
    rest="${REPO_ROOT#"$d"/}"
    next="$d/${rest%%/*}"
    while IFS= read -r -d '' e; do [[ "$e" == "$next" ]] || add_deny "$e"; done \
      < <(find "$d" -mindepth 1 -maxdepth 1 -print0)
    d="$next"
  done
done

OUT="/private/tmp/codex-reviews/$NAME-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT/work"
cp "$PROMPT_FILE" "$OUT/prompt.md"
# Codex starts in the empty $OUT/work, so name the repo it should review.
[[ -n "$REPO_ROOT" ]] && printf '\n\nThe repository under review is %s. Your working folder is an empty scratch folder; read the repository with `git -C %s ...` and absolute paths.\n' \
  "$REPO_ROOT" "$REPO_ROOT" >> "$OUT/prompt.md"

echo "codex: $("$CODEX" --version) | model: ${CODEX_MODEL:-Codex default} | out: $OUT"
start=$(date +%s)
set +e
"$CODEX" exec \
  ${CODEX_MODEL:+-m "$CODEX_MODEL"} -c "model_reasoning_effort=$EFFORT" -c "service_tier=$TIER" \
  -c 'default_permissions="playbook-review"' \
  -c 'permissions.playbook-review.extends=":workspace"' \
  -c "permissions.playbook-review.filesystem={$deny}" \
  -C "$OUT/work" --skip-git-repo-check \
  --json -o "$OUT/review.md" \
  - < "$OUT/prompt.md" > "$OUT/run.jsonl" 2> "$OUT/stderr.txt"
rc=$?
set -e
secs=$(( $(date +%s) - start ))

python3 - "$OUT" "$rc" "$secs" "$NAME" "$REVIEW_LOG" "${CODEX_MODEL:+override}" <<'EOF'
import glob, json, os, sys, time
out, rc, secs, name, log, override = sys.argv[1:]
path = f"{out}/run.jsonl"
tools = 0; usage = {}; thread = "?"; failed = None
for line in open(path):
    try: o = json.loads(line)
    except Exception: continue
    t = o.get("type")
    if t == "thread.started": thread = o.get("thread_id", "?")
    if t == "turn.completed": usage = o.get("usage", {})
    if t in ("turn.failed", "error"): failed = json.dumps(o)[:300]
    if t == "item.completed" and o.get("item", {}).get("type") in ("command_execution", "mcp_tool_call", "file_change"):
        tools += 1
print(f"exit={rc} secs={secs} thread={thread} tool_items={tools} "
      f"in={usage.get('input_tokens')} out={usage.get('output_tokens')} reasoning={usage.get('reasoning_output_tokens')}")
if failed: print("FAILED:", failed)

# The --json stream doesn't name the model; the session log's turn_context entries do.
ran = []
home = os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")
for f in glob.glob(f"{home}/sessions/*/*/*/*{glob.escape(thread)}.jsonl"):
    for line in open(f, errors="replace"):
        try: o = json.loads(line)
        except Exception: continue
        if not isinstance(o, dict) or o.get("type") != "turn_context": continue
        p = o.get("payload") or {}
        pair = (p.get("model") or "unknown", p.get("effort") or "unknown")
        if pair not in ran: ran.append(pair)
model = "+".join(dict.fromkeys(m for m, _ in ran)) or "unknown"
effort = "+".join(dict.fromkeys(e for _, e in ran)) or "unknown"
source = override or "default"
print(f"model={model} effort={effort} source={source}")

review = f"{out}/review.md"
if os.path.exists(review) and os.path.getsize(review):
    with open(review, "a") as f: f.write(f"\n\n_Reviewed by Codex: {model}, {effort} effort._\n")
    try:
        previous = None
        if os.path.exists(log):
            for line in open(log, errors="replace"):
                row = line.rstrip("\n").split("\t")
                if len(row) == 5 and row[4] == "default" and row[2] != "unknown": previous = row[2]
        if source == "default" and "unknown" not in model and previous and previous != model:
            print(f"⚠ Codex's default model changed since the last review: {previous} → {model}. Tell the user.")
        os.makedirs(os.path.dirname(os.path.abspath(log)), exist_ok=True)
        with open(log, "a") as f:
            f.write("\t".join([time.strftime("%Y-%m-%dT%H:%M:%S%z"), name, model, effort, source]) + "\n")
    except OSError as e: print(f"⚠ couldn't update {log}: {e}")
EOF
[[ -s "$OUT/review.md" ]] && echo "review: $OUT/review.md" || { echo "✗ no review text; see $OUT/stderr.txt" >&2; exit 1; }
