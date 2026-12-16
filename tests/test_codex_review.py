"""codex-review.sh records the model Codex ran, using a stub Codex that writes a session log."""
import os
import re
import stat
import subprocess
import tempfile
import unittest
import uuid
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "tools/codex-review.sh"

STUB = r'''#!/usr/bin/env bash
[[ "$1" == "--version" ]] && { echo "codex-cli stub"; exit 0; }
while [[ $# -gt 0 ]]; do [[ "$1" == "-o" ]] && out="$2"; shift; done
cat > /dev/null
[[ -n "${STUB_FAIL:-}" ]] && exit 1
echo '{"type":"thread.started","thread_id":"t-1"}'
echo '{"type":"turn.completed","usage":{"input_tokens":1,"output_tokens":1}}'
echo "No findings." > "$out"
rm -rf "$CODEX_HOME/sessions"
if [[ -n "${STUB_MODEL:-}" ]]; then
  mkdir -p "$CODEX_HOME/sessions/2026/12/16"
  echo "{\"type\":\"turn_context\",\"payload\":{\"model\":\"$STUB_MODEL\",\"effort\":\"medium\"}}" \
    > "$CODEX_HOME/sessions/2026/12/16/rollout-x-t-1.jsonl"
fi
'''


class CodexReviewModelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "state/reviews.tsv"
        self.name = f"stub-{uuid.uuid4().hex}"  # parallel test runs share /private/tmp/codex-reviews
        self.stub = self.root / "codex"
        self.stub.write_text(STUB)
        self.stub.chmod(self.stub.stat().st_mode | stat.S_IXUSR)
        (self.root / "prompt.md").write_text("Review this.")

    def review(self, model="", log=None, **env):
        clean = {k: v for k, v in os.environ.items() if not k.startswith("CODEX_")}
        result = subprocess.run(
            ["bash", str(SCRIPT), str(self.root / "prompt.md"), self.name],
            capture_output=True, text=True, cwd=self.root,
            env={**clean, "CODEX_BIN": str(self.stub), "CODEX_HOME": str(self.root / "home"),
                 "CODEX_REVIEW_LOG": str(log or self.log), "STUB_MODEL": model, **env})
        self.out = Path(re.search(r"out: (\S+)", result.stdout)[1])
        self.addCleanup(subprocess.run, ["rm", "-rf", str(self.out)])
        return result

    def rows(self):
        return [line.split("\t")[1:] for line in self.log.read_text().splitlines()]

    def test_records_the_model_that_ran(self):
        result = self.review("model-a")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("model=model-a effort=medium source=default", result.stdout)
        self.assertIn("_Reviewed by Codex: model-a, medium effort._", (self.out / "review.md").read_text())
        self.assertEqual(self.rows(), [[self.name, "model-a", "medium", "default"]])

    def test_warns_only_when_the_default_changes(self):
        self.assertNotIn("changed", self.review("model-a").stdout)
        self.assertNotIn("changed", self.review("model-a").stdout)
        self.assertNotIn("changed", self.review("model-x", CODEX_MODEL="model-x").stdout)
        self.assertNotIn("changed", self.review("model-a").stdout)
        self.assertIn("model-a → model-b", self.review("model-b").stdout)

    def test_missing_session_log_reads_unknown_and_keeps_the_review(self):
        self.review("model-a")
        result = self.review("")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("model=unknown", result.stdout)
        self.assertNotIn("changed", result.stdout)
        self.assertIn("model-a → model-b", self.review("model-b").stdout)

    def test_unwritable_log_keeps_the_review(self):
        result = self.review("model-a", log=self.stub / "reviews.tsv")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("couldn't update", result.stdout)

    def test_failed_run_still_fails_and_is_not_logged(self):
        result = self.review("model-a", STUB_FAIL="1")
        self.assertEqual(result.returncode, 1)
        self.assertFalse(self.log.exists())


if __name__ == "__main__":
    unittest.main()
