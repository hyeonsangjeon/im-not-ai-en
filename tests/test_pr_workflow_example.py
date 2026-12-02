from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / "examples" / "pr-copyedit-check.yml"


def extract_embedded_python(workflow_text: str) -> str:
    match = re.search(
        r"(?ms)^[ \t]*python3 - <<'PY'\n(.*?)\n[ \t]*PY$",
        workflow_text,
    )
    if not match:
        raise AssertionError("Missing quoted python3 heredoc in workflow example")
    return textwrap.dedent(match.group(1))


class PrWorkflowExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow_text = WORKFLOW.read_text(encoding="utf-8")
        cls.script = extract_embedded_python(cls.workflow_text)

    def test_workflow_hardening_invariants(self) -> None:
        self.assertNotIn("--show-values", self.workflow_text)
        self.assertNotIn("pull_request_target", self.workflow_text)
        self.assertRegex(self.workflow_text, r"(?m)^permissions:\s*\{\}$")
        self.assertRegex(self.workflow_text, r"(?m)^\s+contents:\s*read$")
        self.assertNotRegex(self.workflow_text, r"(?m):\s*write\b")

        uses_lines = re.findall(r"(?m)^\s*uses:\s*([^\s#]+)", self.workflow_text)
        self.assertGreaterEqual(len(uses_lines), 3)
        for action_ref in uses_lines:
            with self.subTest(action=action_ref):
                self.assertRegex(action_ref, r"^[^@]+@[0-9a-f]{40}$")

        checkout_count = sum(
            1 for ref in uses_lines if ref.startswith("actions/checkout@")
        )
        self.assertEqual(
            len(re.findall(r"(?m)^\s*persist-credentials:\s*false$", self.workflow_text)),
            checkout_count,
        )

        # Ensure zero GitHub Actions expression interpolation inside the run block.
        run_section = self.workflow_text.split("run: |", 1)[1]
        self.assertNotIn("${{", run_section)
        self.assertIn('"--",', self.script)
        self.assertNotIn("shell=True", self.script)
        compile(self.script, str(WORKFLOW), "exec")

    def _run_embedded_script(
        self,
        *,
        rel_path: str,
        before: str,
        after: str,
    ) -> tuple[subprocess.CompletedProcess[str], dict]:
        with tempfile.TemporaryDirectory() as tmpdir:
            workspace = Path(tmpdir)
            repo = workspace / "repo"
            verifier_repo = workspace / "verifier"
            repo.mkdir()
            shutil.copytree(ROOT / "im-not-ai-en", verifier_repo / "im-not-ai-en")

            def git(*args: str) -> str:
                proc = subprocess.run(
                    ["git", *args],
                    cwd=repo,
                    capture_output=True,
                    text=True,
                    check=True,
                )
                return proc.stdout.strip()

            git("init", "-q")
            git("config", "user.email", "test@example.test")
            git("config", "user.name", "Test")

            target = repo / rel_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(before, encoding="utf-8")
            git("add", "--", rel_path)
            git("commit", "-q", "-m", "base")
            base_sha = git("rev-parse", "HEAD")

            target.write_text(after, encoding="utf-8")
            git("add", "--", rel_path)
            git("commit", "-q", "-m", "copyedit")

            env = os.environ.copy()
            env["BASE_SHA"] = base_sha
            env["PROSE_PATHS"] = "docs rfcs"

            completed = subprocess.run(
                [sys.executable, "-c", self.script],
                cwd=workspace,
                env=env,
                capture_output=True,
                text=True,
                timeout=15,
                check=False,
            )
            self.assertEqual(completed.stderr, "")
            return completed, json.loads(completed.stdout)

    def test_embedded_verifier_passes_clean_copyedit(self) -> None:
        completed, payload = self._run_embedded_script(
            rel_path="docs/retry.md",
            before=(
                "# Retry policy\n\n"
                "At a high level, the worker caps delays at 15 minutes and stops after 8 attempts.\n"
            ),
            after=(
                "# Retry policy\n\n"
                "The worker caps delays at 15 minutes and stops after 8 attempts.\n"
            ),
        )
        self.assertEqual(completed.returncode, 0, payload)
        self.assertEqual(payload["checked"], 1)
        self.assertEqual(payload["failed"], 0)
        self.assertEqual(payload["results"][0]["status"], "pass")

    def test_embedded_verifier_handles_weird_filename_and_redacts_failures(self) -> None:
        completed, payload = self._run_embedded_script(
            rel_path="docs/-space and quote's file.md",
            before="Contact secret-owner@example.test before the 15 minutes timeout.\n",
            after="Contact leaked-other@example.test before the 20 minutes timeout.\n",
        )
        self.assertEqual(completed.returncode, 1, payload)
        self.assertEqual(payload["checked"], 1)
        self.assertEqual(payload["failed"], 1)
        self.assertEqual(payload["results"][0]["status"], "fail")
        self.assertNotIn("secret-owner@example.test", completed.stdout)
        self.assertNotIn("leaked-other@example.test", completed.stdout)
        self.assertIn("<redacted>", completed.stdout)

    def test_embedded_verifier_blocks_copy_ready_preamble(self) -> None:
        completed, payload = self._run_embedded_script(
            rel_path="rfcs/001-note.md",
            before="Keep the rollout at 10% until Monday.\n",
            after="Here is the revised text:\n\nKeep the rollout at 10% until Monday.\n",
        )
        self.assertEqual(completed.returncode, 1, payload)
        self.assertEqual(payload["failed"], 1)
        self.assertEqual(payload["results"][0]["status"], "fail")
        self.assertNotIn("Here is the revised text:", completed.stdout)


if __name__ == "__main__":
    unittest.main()
