#!/usr/bin/env python3
"""Acceptance tests for the AGENTS.md core-block generator (compose-claude.sh opt-in path).

Run from anywhere:  python3 tests/test_compose_agents_md.py
Builds throwaway fixtures, runs the real compose-claude.sh, and compares bytes.

The legacy gate composes an unmarked project with the pre-canary playbook (LEGACY_BASE) and
with this tree. The two must emit the same file set, and the differences must equal the
reviewed fixture tests/fixtures/legacy-intended.diff exactly, so an unreviewed edit to a
legacy-visible file fails. After an intentional change to one of those files, review the new
diff and regenerate the fixture:  REGEN_LEGACY_FIXTURE=1 python3 tests/test_compose_agents_md.py
"""
import difflib
import hashlib
import os
import re
import shlex
import shutil
import stat
import subprocess
import tempfile
import unittest

PLAYBOOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Pre-canary playbook main. Pinned (not "main") so the gate stays meaningful after merge.
LEGACY_BASE = os.environ.get("LEGACY_BASE", "764806c")
LEGACY_FIXTURE = os.path.join(PLAYBOOK, "tests", "fixtures", "legacy-intended.diff")
BEGIN = b"<!-- playbook:core:begin -->"
END = b"<!-- playbook:core:end -->"
CORE_RULES = ["assertion-discipline.md", "git-workflow.md", "manual-tasks.md",
              "playbook-inbox.md", "session-health.md", "work-log.md"]
ENV = {k: v for k, v in os.environ.items()
       if k not in ("XCODE_SCHEME", "PRIMARY_SIM", "PROVISIONING_PROFILES", "METADATA_LOCALES")}
ENV["PLAYBOOK_HOME"] = "/fixture/playbook-home"
# Composed files changed on purpose for unmarked (legacy) projects too: the canary's
# instructions-file wording, R3 attribution fix, worklog format and one-sentence ASC
# addition, the 2026-10-22 autonomy policy, and the 2026-10-28 single home for the inbox
# entry format, the 2026-11-05 and 2026-11-16 inbox rounds' iOS rule additions, and the 2026-12-16 web repo
# layout (legal-urls, preflight). Their exact contents are
# pinned by LEGACY_FIXTURE.
INTENDED_LEGACY_CHANGES = {
    os.path.join(".claude", "commands", n) for n in (
        "wrapup.md", "status.md", "inbox.md", "upgrade.md", "conform.md",
        "context-health.md", "deploy.md", "feature.md", "preflight.md",
        "release.md", "review.md", "capture-manual-surfaces.md")
} | {os.path.join(".claude", "command-profile.md")} | {
    os.path.join(".claude", "rules", n) for n in (
        "asc-troubleshooting.md", "git-workflow.md", "metadata-translation.md",
        "app-intents.md", "build-deploy.md", "screenshot-pipeline.md", "simulator.md",
        "testing.md", "wwdc26-ios27.md", "playbook-inbox.md", "code-style.md",
        "legal-urls.md", "privacy-manifest.md", "wwdc25-ios26.md")
}

PREFIX = b"# AGENTS.md \xe2\x80\x94 Fixture\n\nProject intro line.\n\n" + BEGIN + b"\n"
SUFFIX = END + b"\n\n## Current State\n\nFixture state.\n"
OPTED_IN = PREFIX + b"stale block text\n" + SUFFIX
ALIAS = object()  # project(claude=ALIAS): CLAUDE.md as the relative symlink to AGENTS.md
# What bootstrap.sh pins for new projects: .xcode-version (Xcode 27.1 builds for iPhone Duo) and
# the runner label (only GitHub's xcode-27 runner has Xcode 27). Change these only together with
# bootstrap.sh.
BOOTSTRAP_XCODE = "27.1"
BOOTSTRAP_RUNNER = "xcode-27"


def compose(target, playbook=PLAYBOOK, pack="ios", env=None):
    return subprocess.run(["bash", os.path.join(playbook, "compose-claude.sh"), target, pack],
                          capture_output=True, env=dict(ENV, **(env or {})))


def unified(a_root, b_root, paths):
    out = []
    for rel in sorted(paths):
        a = read(os.path.join(a_root, rel)).decode("utf-8").splitlines(True)
        b = read(os.path.join(b_root, rel)).decode("utf-8").splitlines(True)
        out.extend(difflib.unified_diff(a, b, "a/" + rel, "b/" + rel, n=1))
    return "".join(out)


def snapshot(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames + [d for d in dirnames if os.path.islink(os.path.join(dirpath, d))]):
            p = os.path.join(dirpath, name)
            rel = os.path.relpath(p, root)
            if os.path.islink(p):
                out.append(("L", rel, os.readlink(p)))
            else:
                with open(p, "rb") as f:
                    out.append(("F", rel, hashlib.sha256(f.read()).hexdigest()))
    return out


def read(path):
    with open(path, "rb") as f:
        return f.read()


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


class ComposeAgentsMdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="agents-md-test-")
        self.body = read(os.path.join(PLAYBOOK, "core", "agents-core.md"))

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def project(self, name, agents=OPTED_IN, claude=ALIAS):
        """claude: bytes = regular CLAUDE.md, ALIAS = symlink to AGENTS.md, None = absent."""
        root = os.path.join(self.tmp, name)
        write(os.path.join(root, "README.md"), b"fixture\n")
        write(os.path.join(root, ".claude", "rules", "project-owned.md"), b"project rule\n")
        if agents is not None:
            write(os.path.join(root, "AGENTS.md"), agents)
        if claude is ALIAS:
            os.symlink("AGENTS.md", os.path.join(root, "CLAUDE.md"))
        elif claude is not None:
            write(os.path.join(root, "CLAUDE.md"), claude)
        return root

    def playbook_copy(self, name):
        dst = os.path.join(self.tmp, name)
        shutil.copytree(PLAYBOOK, dst, ignore=shutil.ignore_patterns(".git", "tests", "PlaybookLauncher"))
        return dst

    # --- legacy -------------------------------------------------------------------
    def test_legacy_output_differs_from_base_only_by_reviewed_diff(self):
        base = os.path.join(self.tmp, "base-playbook")
        os.makedirs(base)
        archive = subprocess.run(["git", "-C", PLAYBOOK, "archive", LEGACY_BASE], capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", base], input=archive.stdout, check=True)
        a = self.project("legacy-a", agents=None, claude=b"# Project\n")
        b = self.project("legacy-b", agents=None, claude=b"# Project\n")
        self.assertEqual(compose(a, base).returncode, 0)
        r = compose(b)
        self.assertEqual(r.returncode, 0, r.stderr)
        sa = {(k, p): h for k, p, h in snapshot(a)}
        sb = {(k, p): h for k, p, h in snapshot(b)}
        self.assertEqual(set(sa), set(sb), "legacy compose must emit the same file set")
        changed = {p for (k, p) in sa if sa[(k, p)] != sb[(k, p)]}
        unintended = changed - INTENDED_LEGACY_CHANGES
        self.assertFalse(unintended, f"unintended legacy output changes: {sorted(unintended)}")
        actual = unified(a, b, changed)
        if os.environ.get("REGEN_LEGACY_FIXTURE") == "1":
            write(LEGACY_FIXTURE, actual.encode("utf-8"))
            self.skipTest(f"regenerated {LEGACY_FIXTURE}; review it before committing")
        self.assertEqual(actual, read(LEGACY_FIXTURE).decode("utf-8"),
                         "legacy output changed beyond the reviewed fixture")

    def test_unmarked_agents_md_stays_legacy(self):
        agents = b"# AGENTS.md\n\nNo markers here.\n"
        p = self.project("unmarked", agents=agents, claude=b"@AGENTS.md\n")
        r = compose(p)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), agents)
        for rule in CORE_RULES:
            self.assertTrue(os.path.exists(os.path.join(p, ".claude", "rules", rule)), rule)

    # --- opted-in ------------------------------------------------------------------
    def test_opted_in_renders_block_and_skips_core_rules(self):
        p = self.project("opted")
        r = compose(p)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), PREFIX + self.body + SUFFIX)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")).count(BEGIN), 1)
        for rule in CORE_RULES:
            self.assertFalse(os.path.exists(os.path.join(p, ".claude", "rules", rule)), rule)
        self.assertTrue(os.path.exists(os.path.join(p, ".claude", "rules", "code-style.md")))
        self.assertEqual(read(os.path.join(p, ".claude", "rules", "project-owned.md")), b"project rule\n")
        self.assertEqual(os.readlink(os.path.join(p, "CLAUDE.md")), "AGENTS.md")

    def test_repeat_run_is_idempotent(self):
        p = self.project("idem")
        self.assertEqual(compose(p).returncode, 0)
        first = snapshot(p)
        r = compose(p)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(b"already current", r.stdout)
        self.assertEqual(snapshot(p), first)

    def test_source_change_touches_only_marked_region(self):
        p = self.project("region")
        self.assertEqual(compose(p).returncode, 0)
        pb2 = self.playbook_copy("pb-changed")
        changed = self.body + b"\nAn added source line.\n"
        write(os.path.join(pb2, "core", "agents-core.md"), changed)
        r = compose(p, pb2)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), PREFIX + changed + SUFFIX)

    def test_block_only_writer_changes_only_agents_md(self):
        p = self.project("block-only")
        self.assertEqual(compose(p).returncode, 0)
        write(os.path.join(p, "AGENTS.md"), OPTED_IN)  # make the block stale again
        before = [e for e in snapshot(p) if e[1] != "AGENTS.md"]
        r = subprocess.run(["python3", os.path.join(PLAYBOOK, "compose-agents-md.py"),
                            "write", p, PLAYBOOK], capture_output=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([e for e in snapshot(p) if e[1] != "AGENTS.md"], before)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), PREFIX + self.body + SUFFIX)

    def test_crlf_outside_bytes_preserved_and_block_uses_crlf(self):
        crlf = OPTED_IN.replace(b"\n", b"\r\n")
        p = self.project("crlf", agents=crlf)
        r = compose(p)
        self.assertEqual(r.returncode, 0, r.stderr)
        expected_block = b"".join(l.rstrip(b"\r\n") + b"\r\n" for l in self.body.splitlines(True))
        self.assertEqual(read(os.path.join(p, "AGENTS.md")),
                         PREFIX.replace(b"\n", b"\r\n") + expected_block + SUFFIX.replace(b"\n", b"\r\n"))

    def test_missing_final_newline_after_end_is_preserved(self):
        p = self.project("no-eol", agents=PREFIX + b"x\n" + END)
        r = compose(p)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), PREFIX + self.body + END)

    # --- failures leave the whole tree unchanged ------------------------------------
    def assert_rejected(self, p, playbook=PLAYBOOK, msg=None, pack="ios"):
        before = snapshot(p)
        r = compose(p, playbook, pack)
        self.assertNotEqual(r.returncode, 0, f"expected failure; stdout={r.stdout!r}")
        self.assertIn(b"Nothing was written", r.stderr)
        if msg:
            self.assertIn(msg.encode(), r.stderr)
        self.assertEqual(snapshot(p), before)

    def test_reject_reversed_markers(self):
        self.assert_rejected(self.project("rev", agents=END + b"\nx\n" + BEGIN + b"\n"), msg="reversed")

    def test_reject_duplicate_begin(self):
        self.assert_rejected(self.project("dup", agents=BEGIN + b"\n" + OPTED_IN), msg="exactly one")

    def test_reject_missing_end(self):
        self.assert_rejected(self.project("noend", agents=PREFIX + b"x\n"), msg="exactly one")

    def test_reject_inline_marker_text(self):
        agents = OPTED_IN + b"See " + BEGIN + b" for details.\n"
        self.assert_rejected(self.project("inline", agents=agents), msg="not exactly a delimiter")

    # --- the "-scheme [APP_NAME]" placeholder in build-deploy.md and testing.md ----------
    def scheme_args(self, p):
        """The -scheme argument of each composed xcodebuild line, split the way a shell would."""
        args = []
        for name in ("build-deploy.md", "testing.md"):
            text = read(os.path.join(p, ".claude", "rules", name)).decode()
            for line in text.splitlines():
                if line.startswith("xcodebuild ") and " -scheme " in line:
                    words = shlex.split(line)
                    args.append(words[words.index("-scheme") + 1])
        self.assertEqual(len(args), 2, "expected one xcodebuild line in each rule")
        return args

    def compose_with_name(self, label, yml, env=None):
        p = self.project("scheme-" + label, agents=None, claude=b"# P\n")
        if yml is not None:
            write(os.path.join(p, "project.yml"), yml)
        r = compose(p, env=env)
        self.assertEqual(r.returncode, 0, r.stderr)
        return p, r

    def test_scheme_resolves_to_one_exact_shell_argument(self):
        cases = {
            "plain": (b"name: Demo\noptions:\n  x: 1\n", "Demo"),
            "plain-comment": (b"name: Demo # app\n", "Demo"),
            "spaces": (b"name: Demo App\n", "Demo App"),
            "amp-comment": (b'name: "Demo & Co" # app\n', "Demo & Co"),
            "quoted-hash": (b'name: "Demo # Co" # app\n', "Demo # Co"),
            "trailing-ws": (b'name: "Demo"   \n', "Demo"),
            "apostrophe": (b"name: 'Bob''s App'\n", "Bob's App"),
            "metachars": (b'name: "A$(x)`y`;z"\n', "A$(x)`y`;z"),
            "crlf": (b"name: Demo\r\n", "Demo"),
        }
        for label, (yml, want) in cases.items():
            with self.subTest(label):
                p, r = self.compose_with_name(label, yml)
                self.assertEqual(self.scheme_args(p), [want, want])
                self.assertNotIn(b"[APP_NAME]", r.stderr)

    def test_scheme_env_overrides_project_yml(self):
        p, _ = self.compose_with_name("env", b"name: Demo\n", env={"XCODE_SCHEME": "It's A&B"})
        self.assertEqual(self.scheme_args(p), ["It's A&B", "It's A&B"])

    def test_scheme_unresolved_forms_keep_placeholder_and_warn(self):
        cases = {"no-project-yml": None, "empty": b"name:\n", "comment-only": b"name: # app\n",
                 "anchor": b"name: &n Demo\n", "escaped": b'name: "De\\"mo"\n',
                 "flow": b"name: [a, b]\n", "nested-only": b"options:\n  name: Nope\n"}
        for label, yml in cases.items():
            with self.subTest(label):
                p, r = self.compose_with_name(label, yml)
                self.assertEqual(self.scheme_args(p), ["[APP_NAME]", "[APP_NAME]"])
                self.assertIn(b"keeps the [APP_NAME] scheme placeholder", r.stderr)

    def test_compose_inserts_exactly_the_resolver_output(self):
        p, _ = self.compose_with_name("shared", b'name: "Demo & Co"\n')
        resolved = subprocess.run(["bash", os.path.join(PLAYBOOK, "resolve-xcode-scheme.sh"), p],
                                  capture_output=True, env=ENV).stdout.decode().strip()
        self.assertEqual(resolved, "'Demo & Co'")
        testing = read(os.path.join(p, ".claude", "rules", "testing.md")).decode()
        self.assertIn("-scheme " + resolved + " -destination", testing)

    # --- PRIMARY_SIM in build-deploy.md and testing.md ----------------------------------------
    def test_primary_sim_swaps_only_the_destination_lines(self):
        default, _ = self.compose_with_name("sim-default", b"name: Demo\n")
        custom, _ = self.compose_with_name("sim-custom", b"name: Demo\n", env={"PRIMARY_SIM": "iPhone Air"})
        for name in ("build-deploy.md", "testing.md"):
            a = read(os.path.join(default, ".claude", "rules", name)).decode().splitlines()
            b = read(os.path.join(custom, ".claude", "rules", name)).decode().splitlines()
            self.assertEqual(len(a), len(b), name)
            changed = [(x, y) for x, y in zip(a, b) if x != y]
            self.assertEqual(len(changed), 1, name)  # its one xcodebuild -destination line
            x, y = changed[0]
            self.assertIn(" -destination 'platform=iOS Simulator,name=iPhone 17 Pro'", x)
            self.assertEqual(y, x.replace("name=iPhone 17 Pro'", "name=iPhone Air'"))
        table = read(os.path.join(custom, ".claude", "rules", "build-deploy.md")).decode()
        self.assertIn('| **iPhone with Dynamic Island (medium)** | **iPhone 17 Pro** |', table)
        self.assertIn('| iPhone with Dynamic Island (large) | iPhone 17 Pro Max |', table)

    def conform_scheme(self, p):
        """/conform's documented sequence: load the project's .env.project, then run the resolver."""
        script = ('set -a; [ -f .env.project ] && . ./.env.project; set +a; '
                  f'bash "{PLAYBOOK}/resolve-xcode-scheme.sh" .')
        return subprocess.run(["bash", "-c", script], cwd=p, capture_output=True,
                              env=ENV).stdout.decode().strip()

    def test_bootstrap_compose_call_matches_conform(self):
        lines = [l.strip() for l in read(os.path.join(PLAYBOOK, "bootstrap.sh")).decode().splitlines()
                 if 'compose-claude.sh" "$PWD" ios' in l and not l.strip().startswith("#")]
        self.assertEqual(len(lines), 1, lines)
        p = self.project("bootstrap-call", agents=None, claude=b"# P\n")
        write(os.path.join(p, "project.yml"), b"name: Demo\n")
        harness = (f'set -euo pipefail; PLAYBOOK_DIR="{PLAYBOOK}"; '
                   'export PRIMARY_SIM PROVISIONING_PROFILES METADATA_LOCALES; ' + lines[0])
        r = subprocess.run(["bash", "-c", harness], cwd=p, capture_output=True,
                           env=dict(ENV, XCODE_SCHEME="Custom Scheme"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.scheme_args(p), ["Demo", "Demo"])
        self.assertEqual(self.conform_scheme(p), "Demo")

    def bootstrap_lines(self, start, stop):
        """bootstrap.sh lines from the one starting with `start` up to (not including) `stop`."""
        lines = read(os.path.join(PLAYBOOK, "bootstrap.sh")).decode().splitlines()
        i = next(n for n, l in enumerate(lines) if l.startswith(start))
        j = next(n for n, l in enumerate(lines) if n > i and l.startswith(stop))
        return lines[i:j]

    def test_bootstrap_births_the_opted_in_layout(self):
        """bootstrap's own instructions-file and compose lines give a valid, current layout."""
        section = self.bootstrap_lines("# --- Instructions file", "# --- Playbook version marker")
        p = self.project("bootstrap-birth", agents=None, claude=None)
        write(os.path.join(p, "project.yml"), b"name: Demo\n")
        harness = "\n".join([
            "set -euo pipefail",
            'require_file() { [[ -f "$1" ]] || { echo "missing $1" >&2; exit 1; }; }',
            f'SCRIPT_DIR="{PLAYBOOK}"; APP_NAME=Demo; BUNDLE_ID=com.example.demo; REPO_NAME=demo-app',
            'TEAM_ID=ABCDE12345; ORG=ExampleOrg; WEB_REPO=demo-web; WEB_URL=https://demo.example',
            *section])
        # bootstrap resolves the playbook from PLAYBOOK_HOME, as a real run does.
        r = subprocess.run(["bash", "-c", harness], cwd=p, capture_output=True,
                           env=dict(ENV, PLAYBOOK_HOME=PLAYBOOK))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(os.readlink(os.path.join(p, "CLAUDE.md")), "AGENTS.md")
        agents = read(os.path.join(p, "AGENTS.md"))
        self.assertTrue(agents.startswith(b"# AGENTS.md \xe2\x80\x94 Demo\n"), agents[:60])
        self.assertNotIn(b"[APP_NAME]", agents)
        self.assertIn(b"**Team ID:** ABCDE12345\n", agents)
        self.assertIn(b"**Website:** `../demo-web` (public repo `ExampleOrg/demo-web`, live at "
                      b"https://demo.example)", agents)
        for token in (b"[WEB_REPO]", b"[WEB_URL]", b"[ORG]"):
            self.assertNotIn(token, agents)
        self.assertIn(BEGIN + b"\n" + self.body + END + b"\n", agents)
        rules = os.listdir(os.path.join(p, ".claude", "rules"))
        self.assertFalse(set(CORE_RULES) & set(rules), rules)
        check = subprocess.run(["python3", os.path.join(PLAYBOOK, "compose-agents-md.py"), "check", p, PLAYBOOK],
                               capture_output=True)
        self.assertEqual(check.returncode, 0, check.stderr)
        # /conform Check D: a fresh project has every H2 the template has.
        h2 = lambda b: {l for l in b.decode().splitlines() if l.startswith("## ")}
        template = read(os.path.join(PLAYBOOK, "CLAUDE-TEMPLATE.md")).replace(b"[APP_NAME]", b"Demo")
        self.assertEqual(h2(template) - h2(agents), set())
        before = snapshot(p)
        self.assertEqual(compose(p).returncode, 0)
        self.assertEqual(snapshot(p), before)

    def bootstrap_workflows(self):
        """{file name: body} for each workflow heredoc in bootstrap.sh."""
        text = read(os.path.join(PLAYBOOK, "bootstrap.sh")).decode()
        return {name: body for name, _, body in
                re.findall(r"^cat > \.github/workflows/(\S+) << '(\w+)'\n(.*?)^\2$", text, re.M | re.S)}

    def workflow_step(self, body, name):
        """The `run: |` script of the workflow step called `name`, unindented."""
        m = re.search(rf"^      - name: {re.escape(name)}\n        run: \|\n((?:          .*\n)+)", body, re.M)
        self.assertIsNotNone(m, name)
        return "".join(l[10:] for l in m.group(1).splitlines(True))

    def test_bootstrap_xcode_pins(self):
        """bootstrap writes the reviewed Xcode to .xcode-version and project.yml; every workflow runs
        on the reviewed runner and reads .xcode-version instead of naming an Xcode.
        Bump BOOTSTRAP_XCODE / BOOTSTRAP_RUNNER together with bootstrap.sh."""
        section = self.bootstrap_lines("# --- Xcode pin", "# --- Create source directory")
        p = self.project("bootstrap-xcode", agents=None, claude=None)
        harness = "\n".join(["set -euo pipefail",
                             "APP_NAME=Demo; BUNDLE_ID=com.example.demo; MINIMUM_IOS=26.0; TEAM_ID=TEAM",
                             *section])
        r = subprocess.run(["bash", "-c", harness], cwd=p, capture_output=True, env=ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(read(os.path.join(p, ".xcode-version")), BOOTSTRAP_XCODE.encode() + b"\n")
        self.assertEqual(re.findall(r'^  xcodeVersion: "(.*)"$', read(os.path.join(p, "project.yml")).decode(),
                                    re.M), [BOOTSTRAP_XCODE])
        workflows = self.bootstrap_workflows()
        self.assertEqual(sorted(workflows), ["build-check.yml", "release.yml", "testflight.yml"])
        select = self.workflow_step(workflows["build-check.yml"], "Select Xcode")
        self.assertIn("< .xcode-version", select)
        for name, body in workflows.items():
            with self.subTest(workflow=name):
                self.assertEqual(re.findall(r"^    runs-on: (\S+)$", body, re.M), [BOOTSTRAP_RUNNER])
                self.assertEqual(self.workflow_step(body, "Select Xcode"), select)
                self.assertNotRegex(body, r"Xcode_[0-9]")

    def test_bootstrap_xcode_pin_readers(self):
        """Build Check's pin check passes the emitted pin (CRLF too) and matches it literally, and
        Select Xcode fails, listing the installed Xcodes, when the runner lacks the pinned one."""
        workflows = self.bootstrap_workflows()
        check = self.workflow_step(workflows["build-check.yml"], "Check Xcode pins agree")
        select = self.workflow_step(workflows["build-check.yml"], "Select Xcode")
        p = self.project("xcode-readers", agents=None, claude=None)

        def run(script, pin, xcode_version):
            write(os.path.join(p, ".xcode-version"), pin)
            write(os.path.join(p, "project.yml"), b'name: Demo\noptions:\n  xcodeVersion: "%s"\n' % xcode_version)
            # GitHub Actions runs a bash `run:` step as `bash -e`.
            return subprocess.run(["bash", "-e", "-c", script], cwd=p, capture_output=True, env=ENV)

        v = BOOTSTRAP_XCODE.encode()
        for pin, xcode_version, ok in [(v + b"\n", v, True), (v + b"\r\n", v, True),
                                       (v + b"\n", v.replace(b".", b"0"), False),  # "." is not a wildcard
                                       (v + b"\n", b"26.3", False)]:
            with self.subTest(pin=pin, xcode_version=xcode_version):
                r = run(check, pin, xcode_version)
                self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
                if not ok:
                    self.assertIn(b"::error::project.yml xcodeVersion must equal .xcode-version", r.stdout)
        # An Xcode no runner has: the step stops before xcode-select.
        r = run(select, b"0.0\n", b"0.0")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertIn(b"::error::Xcode 0.0 from .xcode-version is not on this runner. Installed: ", r.stdout)

    def test_project_env_scheme_agrees_between_upgrade_and_conform(self):
        p = self.project("env-callers", agents=None, claude=b"# P\n")
        write(os.path.join(p, "project.yml"), b"name: Demo\n")
        write(os.path.join(p, ".env.project"), b'XCODE_SCHEME="Custom Scheme"\n')
        upgrade = (f'set -a; source "{p}/.env.project" 2>/dev/null; set +a; '
                   f'bash "{PLAYBOOK}/compose-claude.sh" "{p}" ios')   # plugin/commands/upgrade.md
        r = subprocess.run(["bash", "-c", upgrade], capture_output=True, env=ENV)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.scheme_args(p), ["Custom Scheme", "Custom Scheme"])
        self.assertEqual(self.conform_scheme(p), "'Custom Scheme'")

    def test_reject_missing_scheme_resolver(self):
        pb = self.playbook_copy("pb-no-resolver")
        os.remove(os.path.join(pb, "resolve-xcode-scheme.sh"))
        self.assert_rejected(self.project("no-resolver", agents=None, claude=b"# P\n"),
                             playbook=pb, msg="scheme resolver is missing")

    # --- CLAUDE.md must be exactly the relative alias "CLAUDE.md -> AGENTS.md" ----------
    def test_reject_import_wrapper_file(self):
        self.assert_rejected(self.project("import-wrapper", claude=b"@AGENTS.md\n"), msg="must be a symlink")

    def test_reject_regular_claude_md_with_content(self):
        self.assert_rejected(self.project("claude-file", claude=b"# Project\n"), msg="must be a symlink")

    def test_reject_missing_claude_md(self):
        self.assert_rejected(self.project("claude-missing", claude=None), msg="must be a symlink")

    def test_reject_claude_md_symlink_to_other_target(self):
        p = self.project("claude-other", claude=None)
        write(os.path.join(p, "OTHER.md"), b"other\n")
        os.symlink("OTHER.md", os.path.join(p, "CLAUDE.md"))
        self.assert_rejected(p, msg="must be a symlink")

    def test_reject_claude_md_symlink_with_dot_slash_or_absolute_target(self):
        for name, target in (("claude-dotslash", "./AGENTS.md"), ("claude-abs", None)):
            p = self.project(name, claude=None)
            os.symlink(target or os.path.join(p, "AGENTS.md"), os.path.join(p, "CLAUDE.md"))
            self.assert_rejected(p, msg="must be a symlink")

    def test_reject_symlinked_agents_md(self):
        p = self.project("sym-agents", agents=None)
        write(os.path.join(p, "real-agents.md"), OPTED_IN)
        os.symlink("real-agents.md", os.path.join(p, "AGENTS.md"))
        self.assert_rejected(p, msg="AGENTS.md is a symlink")

    def test_reject_second_instruction_body(self):
        p = self.project("dot-claude")
        write(os.path.join(p, ".claude", "CLAUDE.md"), b"extra\n")
        self.assert_rejected(p, msg=".claude/CLAUDE.md")

    def test_reject_source_containing_marker(self):
        pb = self.playbook_copy("pb-bad-source")
        write(os.path.join(pb, "core", "agents-core.md"), self.body + BEGIN + b"\n")
        self.assert_rejected(self.project("bad-source"), playbook=pb, msg="must not contain marker")

    # --- required sources are checked before writing --------------------------------
    def test_reject_unknown_pack(self):
        self.assert_rejected(self.project("bad-pack", agents=None, claude=b"# P\n"),
                             pack="nosuchpack", msg="unknown pack")

    def test_reject_missing_universal_commands(self):
        pb = self.playbook_copy("pb-no-commands")
        shutil.rmtree(os.path.join(pb, ".claude", "commands"))
        self.assert_rejected(self.project("no-commands", agents=None, claude=b"# P\n"),
                             playbook=pb, msg="universal commands are missing")

    def test_reject_missing_core_rules_for_legacy(self):
        pb = self.playbook_copy("pb-no-core")
        shutil.rmtree(os.path.join(pb, "core", "rules"))
        self.assert_rejected(self.project("no-core", agents=None, claude=b"# P\n"),
                             playbook=pb, msg="core rules are missing")

    def test_reject_missing_pack_rules_dir(self):
        pb = self.playbook_copy("pb-no-ios-rules")
        shutil.rmtree(os.path.join(pb, "packs", "ios", "rules"))
        self.assert_rejected(self.project("no-ios-rules"), playbook=pb,
                             msg="required pack source missing or empty: packs/ios/rules/")

    def test_reject_empty_pack_rules_dir(self):
        pb = self.playbook_copy("pb-empty-ios-rules")
        rules = os.path.join(pb, "packs", "ios", "rules")
        for name in os.listdir(rules):
            os.remove(os.path.join(rules, name))
        self.assert_rejected(self.project("empty-ios-rules", agents=None, claude=b"# P\n"),
                             playbook=pb, msg="required pack source missing or empty")

    def test_reject_missing_pack_manifest(self):
        pb = self.playbook_copy("pb-no-manifest")
        os.remove(os.path.join(pb, "packs", "ios", "required.txt"))
        self.assert_rejected(self.project("no-manifest"), playbook=pb, msg="no required.txt manifest")

    def test_pack_without_rules_composes_when_its_manifest_allows(self):
        p = self.project("python-pack", agents=None, claude=b"# P\n")
        r = compose(p, pack="python")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.exists(os.path.join(p, ".claude", "command-profile.md")))

    def test_reject_missing_generator_for_opted_in(self):
        pb = self.playbook_copy("pb-no-generator")
        os.remove(os.path.join(pb, "compose-agents-md.py"))
        self.assert_rejected(self.project("no-generator"), playbook=pb, msg="generator is missing")

    # --- a failure after writing begins is reported, never auto-restored -------------
    def test_post_write_failure_reports_possible_partial_changes(self):
        p = self.project("read-only-root")
        os.chmod(p, stat.S_IRUSR | stat.S_IXUSR)  # .claude/ stays writable; AGENTS.md can't be replaced
        try:
            r = compose(p)
        finally:
            os.chmod(p, stat.S_IRWXU)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b"may be partially updated", r.stderr)
        self.assertNotIn(b"Nothing was written", r.stderr)
        self.assertEqual(read(os.path.join(p, "AGENTS.md")), OPTED_IN)

    def test_reject_empty_source(self):
        pb = self.playbook_copy("pb-empty-source")
        write(os.path.join(pb, "core", "agents-core.md"), b"\n")
        self.assert_rejected(self.project("empty-source"), playbook=pb, msg="empty")


if __name__ == "__main__":
    unittest.main(verbosity=2)
