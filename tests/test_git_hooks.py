"""Checks for the local secret guard in .githooks (enable per clone: git config core.hooksPath .githooks).

The gitleaks cases need gitleaks on PATH or in ~/.local/bin and are skipped without it; the main-branch
rule in pre-push is checked either way.
"""
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".githooks"
GITLEAKS = shutil.which("gitleaks") or str(pathlib.Path.home() / ".local" / "bin" / "gitleaks")
HAVE_GITLEAKS = os.access(GITLEAKS, os.X_OK)
ZERO = "0" * 40


def git(repo, *args, env=None, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env, check=check)


class TestHookFiles(unittest.TestCase):
    def test_hooks_exist_and_are_executable(self):
        for name in ("pre-commit", "pre-push"):
            path = HOOKS / name
            self.assertTrue(path.is_file(), name)
            self.assertTrue(os.access(path, os.X_OK), f"{name} is not executable")

    def test_hooks_redact_findings(self):
        for name in ("pre-commit", "pre-push"):
            text = (HOOKS / name).read_text()
            self.assertIn("gitleaks", text.lower())
            self.assertIn("--redact", text)


class TestHooksInARepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = pathlib.Path(self.tmp.name)
        git(self.repo, "init", "-q", "-b", "work")
        git(self.repo, "config", "user.email", "test@example.invalid")
        git(self.repo, "config", "user.name", "Hook Test")
        git(self.repo, "config", "commit.gpgsign", "false")
        shutil.copytree(HOOKS, self.repo / ".githooks")
        git(self.repo, "config", "core.hooksPath", ".githooks")

    def tearDown(self):
        self.tmp.cleanup()

    def run_pre_push(self, remote_ref, env_extra=None, local_sha=ZERO, remote_sha=ZERO):
        env = {**os.environ, "PATH": os.environ.get("PATH", "") + os.pathsep + str(pathlib.Path(GITLEAKS).parent)}
        env.pop("ALLOW_MAIN_PUSH", None)
        env.update(env_extra or {})
        line = f"refs/heads/work {local_sha} {remote_ref} {remote_sha}\n"
        return subprocess.run(["sh", str(self.repo / ".githooks" / "pre-push"), "origin"], input=line,
                              capture_output=True, text=True, cwd=self.repo, env=env)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_pre_push_refuses_main(self):
        result = self.run_pre_push("refs/heads/main")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refused", result.stderr)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_pre_push_allows_a_branch_deletion(self):
        self.assertEqual(self.run_pre_push("refs/heads/feature").returncode, 0)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_clean_commit_passes(self):
        (self.repo / "notes.txt").write_text("hello\n")
        git(self.repo, "add", "-A")
        self.assertEqual(git(self.repo, "commit", "-q", "-m", "clean", check=False).returncode, 0)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_commit_with_a_key_shaped_string_is_blocked(self):
        # Built at run time so this test file never holds a key-shaped literal.
        fake = "ghp_" + "Zx9Qw3Er7Ty1Ui5Op8As2Df6Gh4Jk0Lz3Xc"
        (self.repo / "config.js").write_text(f'const token = "{fake}";\n')
        git(self.repo, "add", "-A")
        result = git(self.repo, "commit", "-q", "-m", "leak", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn(fake, result.stdout + result.stderr)
        self.assertNotEqual(git(self.repo, "rev-parse", "-q", "--verify", "HEAD", check=False).returncode, 0)

    def commit_unhooked(self, name, text):
        """Commit without running pre-commit, so pre-push is the only guard under test. Returns the new sha."""
        (self.repo / name).write_text(text)
        git(self.repo, "add", "-A")
        git(self.repo, "-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", name)
        return git(self.repo, "rev-parse", "HEAD").stdout.strip()

    # A tip the remote has and this clone does not.
    UNKNOWN_TIP = "1" * 40

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_pre_push_scans_when_the_remote_tip_is_unknown(self):
        fake = "ghp_" + "Zx9Qw3Er7Ty1Ui5Op8As2Df6Gh4Jk0Lz3Xc7"  # 36 after the prefix, so the GitHub rule matches by itself
        head = self.commit_unhooked("config.js", f'const token = "{fake}";\n')
        result = self.run_pre_push("refs/heads/feature", local_sha=head, remote_sha=self.UNKNOWN_TIP)
        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertIn("possible secret", result.stderr)
        self.assertNotIn(fake, result.stdout + result.stderr)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_pre_push_allows_a_clean_push_over_an_unknown_tip(self):
        head = self.commit_unhooked("notes.txt", "hello\n")
        result = self.run_pre_push("refs/heads/feature", local_sha=head, remote_sha=self.UNKNOWN_TIP)
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipUnless(HAVE_GITLEAKS, "gitleaks not installed")
    def test_pre_push_blocks_when_the_scan_errors(self):
        head = self.commit_unhooked("notes.txt", "hello\n")
        blob = git(self.repo, "rev-parse", "HEAD:notes.txt").stdout.strip()
        (self.repo / ".git" / "objects" / blob[:2] / blob[2:]).unlink()  # git log -p now fails part way
        result = self.run_pre_push("refs/heads/feature", local_sha=head)
        self.assertNotEqual(result.returncode, 0, result.stderr)
        self.assertIn("not fully scanned", result.stderr)


if __name__ == "__main__":
    unittest.main()
