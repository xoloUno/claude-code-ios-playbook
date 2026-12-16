#!/usr/bin/env bash
# create-web.sh — create an app's website repo, <app>-web, from packs/ios/web-template/.
#
# Every app has two repos: <app>-app (private, the code) and <app>-web (public, the website).
# bootstrap.sh runs this for a new app; run it yourself for an app that has no web repo yet.
#
# Usage:
#   create-web.sh <app-repo>             create ../<app>-web next to the playbook, with a first
#                                        commit. Local only: it never contacts GitHub.
#   create-web.sh --publish <app-repo>   create the public GitHub repo from that folder and push
#                                        it. An agent needs the owner's OK first.
#   create-web.sh --url <app-repo>       print the site's base URL and exit
#
# From the environment:
#   APP_NAME, BUNDLE_ID   required to create
#   WEB_DOMAIN            the site's domain, e.g. myapp.com (optional)
#   ORG, TEAM_ID, DEVELOPER_NAME, CONTACT_EMAIL, WORKERS_SUBDOMAIN
#                         read from .env.playbook when ORG isn't set
# DEVELOPER_NAME and CONTACT_EMAIL appear on the public pages. DEVELOPER_EMAIL is never used: it
# may be personal, and the first commit would keep it in the public history.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="$SCRIPT_DIR/packs/ios/web-template"
fail() { echo "❌ $*" >&2; exit 1; }
usage() { echo "usage: create-web.sh [--publish | --url] <app-repo>" >&2; exit 2; }

MODE=create
case "${1:-}" in
  --publish) MODE=publish; shift ;;
  --url) MODE=url; shift ;;
esac
[[ $# -eq 1 ]] || usage
APP_REPO="$1"
[[ "$APP_REPO" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || usage

if [[ -z "${ORG:-}" && -f "$SCRIPT_DIR/.env.playbook" ]]; then
  # shellcheck source=.env.playbook.example
  source "$SCRIPT_DIR/.env.playbook"
fi
WEB_REPO="${APP_REPO%-app}-web"
WEB_DIR="$(cd "$SCRIPT_DIR/.." && pwd)/$WEB_REPO"
# Worker names allow only lowercase letters, digits and dashes.
WORKER_NAME="$(echo "$WEB_REPO" | tr '[:upper:]._' '[:lower:]--')"
if [[ -n "${WEB_DOMAIN:-}" ]]; then
  WEB_URL="https://$WEB_DOMAIN"
else
  WEB_URL="https://$WORKER_NAME.${WORKERS_SUBDOMAIN:-YOUR_SUBDOMAIN}.workers.dev"
fi

if [[ "$MODE" == url ]]; then
  echo "$WEB_URL"
  exit 0
fi

if [[ "$MODE" == publish ]]; then
  [[ -n "${ORG:-}" ]] || fail "ORG is not set (see .env.playbook.example)"
  [[ "$(git -C "$WEB_DIR" rev-parse --show-toplevel 2>/dev/null)" -ef "$WEB_DIR" ]] \
    || fail "$WEB_DIR is not a git repo. Run create-web.sh $APP_REPO first."
  [[ "$(git -C "$WEB_DIR" branch --show-current)" == main ]] || fail "$WEB_REPO is not on main"
  [[ -z "$(git -C "$WEB_DIR" status --porcelain)" ]] || fail "$WEB_REPO has uncommitted changes"
  ! git -C "$WEB_DIR" remote get-url origin &>/dev/null || fail "$WEB_REPO already has an origin remote"
  gh repo create "$ORG/$WEB_REPO" --public --source "$WEB_DIR" --push
  echo "✓ https://github.com/$ORG/$WEB_REPO created and pushed"
  echo "  Next, in the Cloudflare dashboard: Workers & Pages → Create → import $ORG/$WEB_REPO."
  echo "  Leave the build command empty; the deploy command is npx wrangler deploy."
  [[ -z "${WEB_DOMAIN:-}" ]] || echo "  Then add $WEB_DOMAIN under the Worker's Settings → Domains & Routes."
  exit 0
fi

for var in APP_NAME BUNDLE_ID; do
  [[ -n "${!var:-}" ]] || fail "$var is not set"
done
[[ ! -e "$WEB_DIR" ]] || fail "$WEB_DIR already exists"
command -v python3 >/dev/null || fail "python3 is required"
[[ -f "$TEMPLATE/wrangler.jsonc" ]] || fail "web template missing: $TEMPLATE"

APP_NAME="$APP_NAME" APP_REPO="$APP_REPO" BUNDLE_ID="$BUNDLE_ID" WEB_REPO="$WEB_REPO" \
WEB_URL="$WEB_URL" WORKER_NAME="$WORKER_NAME" TEAM_ID="${TEAM_ID:-YOUR_TEAM_ID}" \
DEVELOPER_NAME="${DEVELOPER_NAME:-[DEVELOPER_NAME]}" \
CONTACT_EMAIL="${CONTACT_EMAIL:-[CONTACT_EMAIL]}" YEAR="$(date +%Y)" \
python3 - "$TEMPLATE" "$WEB_DIR" <<'PY'
import html, os, re, shutil, sys

src, dst = sys.argv[1:]
shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".DS_Store"))
for folder, _, names in os.walk(dst):
    for name in names:
        path = os.path.join(folder, name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        # One pass, so a value that looks like a token is never replaced again. HTML gets escaped.
        escape = html.escape if name.endswith(".html") else str
        text = re.sub(r"__([A-Z]+(?:_[A-Z]+)*)__", lambda m: escape(os.environ[m.group(1)]), text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
PY
ln -s AGENTS.md "$WEB_DIR/CLAUDE.md"
git -C "$WEB_DIR" init -q -b main
git -C "$WEB_DIR" add -A
git -C "$WEB_DIR" commit -q -m "feat(site): add the website template for $APP_REPO"
echo "✓ $WEB_DIR created ($WEB_URL). It is local only."
[[ "$WEB_URL" != *YOUR_SUBDOMAIN* ]] \
  || echo "⚠️  No WEB_DOMAIN or WORKERS_SUBDOMAIN is set, so the site's links hold a placeholder address."
echo "  Replace the [bracketed] text in public/, commit, then publish with:"
echo "  bash $(printf '%q' "$SCRIPT_DIR/create-web.sh") --publish $APP_REPO"
