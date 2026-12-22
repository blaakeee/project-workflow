"""The guard is a safety control, so it's tested like code (LESSONS.md L-010).

Run: python3 -m unittest discover -s tests
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest

GUARD = os.path.join(os.path.dirname(__file__), "..", "hooks", "guard_protected.py")


def run(agent: str, event: dict | str) -> tuple[int, str, str]:
    data = event if isinstance(event, str) else json.dumps(event)
    p = subprocess.run([sys.executable, GUARD, agent], input=data, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class GuardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.realpath(self.tmp.name)
        subprocess.run(["git", "init", "-q", self.repo], check=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def edit(self, path: str, tool: str = "Edit") -> dict:
        return {"tool_name": tool, "cwd": self.repo, "tool_input": {"file_path": path}}

    def bash(self, command: str) -> dict:
        return {"tool_name": "Bash", "cwd": self.repo, "tool_input": {"command": command}}

    def assertRefused(self, event: dict) -> None:
        code, _, err = run("codex", event)
        self.assertEqual(code, 2, f"codex should refuse: {event}")
        self.assertIn("Guarded", err)
        code, out, _ = run("claude", event)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["hookSpecificOutput"]["permissionDecision"], "ask")

    def assertAllowed(self, event: dict) -> None:
        for agent in ("codex", "claude"):
            code, out, err = run(agent, event)
            self.assertEqual((code, out), (0, ""), f"{agent} should allow {event}: {err}")

    # Instruction files and gates
    def test_instruction_files_at_any_depth(self) -> None:
        for p in ("CLAUDE.md", "AGENTS.md", "apps/web/AGENTS.md", "AGENTS.override.md"):
            self.assertRefused(self.edit(os.path.join(self.repo, p)))
            self.assertRefused(self.edit(p, tool="Write"))

    def test_guard_dirs_and_merge_script(self) -> None:
        for p in (".claude/settings.json", ".codex/hooks.json", ".githooks/pre-push",
                  "scripts/merge-pr.sh", ".protected-paths"):
            self.assertRefused(self.edit(p))

    def test_ordinary_files_allowed(self) -> None:
        for p in ("src/app.ts", "docs/CLAUDE-notes.txt", "README.md", "scripts/build.sh"):
            self.assertAllowed(self.edit(p))

    def test_paths_outside_the_repo_ignored(self) -> None:
        # An agent's own memory lives under ~/.claude; that isn't this repo's .claude/.
        self.assertAllowed(self.edit(os.path.expanduser("~/.claude/projects/x/memory/MEMORY.md")))
        self.assertAllowed(self.edit("/tmp/elsewhere/CLAUDE.md"))

    def test_extra_protected_paths(self) -> None:
        with open(os.path.join(self.repo, ".protected-paths"), "w") as f:
            f.write("# release gate\ninfra/deploy.sh\n")
        self.assertRefused(self.edit("infra/deploy.sh"))
        self.assertRefused(self.bash("sed -i '' s/a/b/ infra/deploy.sh"))
        self.assertAllowed(self.edit("infra/other.sh"))

    # Shell
    def test_shell_writes_to_protected_files(self) -> None:
        for c in ("echo x >> CLAUDE.md", "sed -i '' s/a/b/ AGENTS.md", "cp x .githooks/pre-push",
                  "git checkout -- .claude/settings.json", "python3 fix.py CLAUDE.md"):
            self.assertRefused(self.bash(c))

    def test_shell_reads_allowed(self) -> None:
        for c in ("cat CLAUDE.md", "git diff AGENTS.md", "grep -n Gate AGENTS.md", "npm test", "ls .claude"):
            self.assertAllowed(self.bash(c))

    def test_destructive_commands(self) -> None:
        for c in ("git push --force", "git push origin main -f", "git push --no-verify",
                  "git commit -m x --no-verify", "git reset --hard HEAD~1", "rm -rf build",
                  "rm -fr build", "gh pr merge 12"):
            self.assertRefused(self.bash(c))
        for c in ("git push", "git push -u origin feat/x", "rm build.log", "git reset HEAD file"):
            self.assertAllowed(self.bash(c))

    def test_destructive_commands_any_option_order(self) -> None:
        for c in ("git -C ../other push --force", "git push origin +main", "git push -uf origin main",
                  "git push origin main --force-if-includes", "git push --force-with-lease=main:abc",
                  "git push --mirror", "git -c core.hooksPath=/dev/null push", "git commit -nm x",
                  "git -c core.hookspath= commit -m x", "rm -r -f build", "rm -Rf build",
                  "rm --recursive --force build", "/usr/bin/git push -f", "env X=1 git push -f",
                  "git status && git push -f", "git status\ngit push -f", "sh -c 'git push -f'",
                  "bash -lc \"rm -r -f build\"", "gh pr --repo o/r merge 12",
                  "gh api -X PUT repos/o/r/pulls/12/merge"):
            self.assertRefused(self.bash(c))
        for c in ("git -C ../other push", "git push origin main:main", "git commit -am 'fix: n things'",
                  "git log -n 5 --format=%H", "rm -r build", "rm -f build.log", "git -c color.ui=false push",
                  "gh pr view 12", "gh api repos/o/r/pulls/12", "git status; ls -f"):
            self.assertAllowed(self.bash(c))

    def test_unbalanced_quotes_still_checked(self) -> None:
        self.assertRefused(self.bash("git push --force 'oops"))
        self.assertAllowed(self.bash("echo 'oops"))

    # Codex patches
    def test_codex_patch(self) -> None:
        patch = "*** Begin Patch\n*** Update File: AGENTS.md\n@@\n-a\n+b\n*** End Patch"
        self.assertRefused({"tool_name": "apply_patch", "cwd": self.repo, "tool_input": {"command": patch}})
        ok = "*** Begin Patch\n*** Update File: src/a.ts\n@@\n-a\n+b\n*** End Patch"
        self.assertAllowed({"tool_name": "apply_patch", "cwd": self.repo, "tool_input": {"command": ok}})

    # Fails closed
    def test_unreadable_input_refuses(self) -> None:
        for agent in ("codex", "claude"):
            code, _, _ = run(agent, "not json")
            self.assertEqual(code, 2)


class HookCommandTest(unittest.TestCase):
    """The script can't refuse if it never starts, so the hook commands have to."""

    ROOT = os.path.realpath(os.path.join(os.path.dirname(__file__), ".."))

    def command(self, path: str) -> str:
        with open(os.path.join(self.ROOT, path)) as f:
            return json.load(f)["hooks"]["PreToolUse"][0]["hooks"][0]["command"]

    def run_hook(self, command: str, plugin_root: str) -> int:
        event = json.dumps({"tool_name": "Bash", "cwd": self.ROOT, "tool_input": {"command": "ls"}})
        env = dict(os.environ, CLAUDE_PLUGIN_ROOT=plugin_root)
        return subprocess.run(command, shell=True, input=event, capture_output=True, text=True,
                              cwd=self.ROOT, env=env).returncode

    def test_claude_hook_runs_and_refuses_when_script_is_missing(self) -> None:
        command = self.command("hooks/hooks.json")
        self.assertEqual(self.run_hook(command, self.ROOT), 0)
        self.assertEqual(self.run_hook(command, "/nowhere"), 2)

    def test_codex_hook_refuses_when_script_is_missing(self) -> None:
        # This repo has no .codex/hooks/, so the template's command can't find its script.
        self.assertEqual(self.run_hook(self.command("templates/.codex/hooks.json"), self.ROOT), 2)


if __name__ == "__main__":
    unittest.main()
