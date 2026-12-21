#!/usr/bin/env bash
# ---
# name: okf-validate-hook
# description: >
#   Claude Code PostToolUse hook, registered in .claude/settings.json. When an agent writes a Markdown file under
#   knowledge/, validates the whole OKF bundle and sends any errors or warnings back to the agent.
#   Only reads the bundle. Edits made through shell commands do not trigger it.
# usage: called by Claude Code with the tool call as JSON on stdin
# requires:
#   - git
#   - jq
#   - uv
# ---

set -u -o pipefail

file="$(jq -r '.tool_input.file_path // empty')" || exit 1
[[ "$file" == */knowledge/*.md ]] || exit 0

# Resolve the root from the file, not CLAUDE_PROJECT_DIR, so edits in a Git worktree check that worktree's bundle.
root="$(git -C "$(dirname "$file")" rev-parse --show-toplevel 2>/dev/null)" || exit 0
[[ "$file" == "$root"/knowledge/* ]] || exit 0

output="$(uv run --quiet --no-project --with pyyaml \
    "$root/.claude/skills/okf-generate/scripts/validate.py" "$root/knowledge" --strict 2>&1)"
status=$?

case "$status" in
    0) exit 0 ;;
    # Exit 2 shows stderr to the agent. The write has already happened, so nothing is blocked.
    1) printf 'OKF validation of knowledge/ failed. Fix these before finishing:\n%s\n' "$output" >&2; exit 2 ;;
    # The validator could not run. Tell the user without distracting the agent.
    *) printf 'okf-validate-hook could not run the validator:\n%s\n' "$output" >&2; exit 1 ;;
esac
