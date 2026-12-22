#!/usr/bin/env bash
# ---
# name: protect-reference-hook
# description: >
#   Claude Code PreToolUse hook. Blocks Write, Edit, and MultiEdit on any file under .reference/skills.sh/, which must
#   hold exactly what scripts/sync-reference-skills.sh downloaded. Refined skills belong in .claude/skills/, and
#   hand-written reference skills in .reference/local/.
# usage: configured in .claude/settings.json; reads the hook's JSON from stdin
# requires:
#   - jq
# ---

set -eu -o pipefail

FILE_PATH="$(jq -r '.tool_input.file_path // empty')"

case "${FILE_PATH}" in
    */.reference/skills.sh/*)
        {
            echo "Blocked: ${FILE_PATH} is vendored by scripts/sync-reference-skills.sh and must not be edited."
            echo "Write refined skills under .claude/skills/, or house-preference skills under .reference/local/."
        } >&2
        exit 2
        ;;
esac
