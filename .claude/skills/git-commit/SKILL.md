---
name: git-commit
description: >
  Load when asked to commit, to split changes into several commits, or for a conventional commit. Covers staging one
  logical change, the message, committing during a merge or conflict, and safety rules. Not for pushing, pull requests,
  rebasing, or writing a message without committing.
sources:
  - path: .reference/skills.sh/.agents/skills/git-commit
    date: 2026-12-21
    hash: 90716f49501831c6c0679509b295495021eae83923d6a39035ce7c2d9cd2e8f2
---

# Git commit

Messages follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/). This skill adds the
procedure around them. Run each Git command on its own, not chained with `&&`. In a subdirectory, use
`git -C <root> ...`; `git rev-parse --show-toplevel` prints the root.

## Message

```text
<type>(<scope>): <summary>

<body>

<footer>
```

- Types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`. Only `feat` and
  `fix` come from the specification; the rest are the Angular convention. A repository's own list wins.
- Summary: imperative mood, first line at most 72 characters, no final period. The body says what changed and why.
- Footers: write `Token: value`. Conventional Commits also accepts `Token #value`, but Git reads only the first form
  as a trailer. Use `-` in place of a space in a token.
- Breaking change: `!` before the colon, or a `BREAKING CHANGE:` footer in uppercase.

## Procedure

1. **Read the repository's rules** before writing: a commitlint configuration, `CONTRIBUTING.md`, the project's agent
   instructions, and `git log --oneline -10`. Where they differ from this skill, they win. A decision record under
   `knowledge/` is committed with the change it explains.

2. **Examine the changes.**

   ```bash
   git status --porcelain
   git diff --staged
   git diff
   ```

   With nothing to commit, run the checks in step 3. Unless they find `MERGE_HEAD`, report what `git status --long`
   shows. Never make an empty commit.

3. **Check for an operation in progress.**

   ```bash
   git rev-parse -q --verify --symbolic-full-name MERGE_HEAD
   git rev-parse -q --verify --symbolic-full-name CHERRY_PICK_HEAD
   git rev-parse -q --verify --symbolic-full-name REVERT_HEAD
   git diff --name-only --diff-filter=U --no-relative
   git status --long
   ```

   Each `rev-parse` prints a ref name when its operation is in progress, and otherwise prints nothing and exits 1. The
   `git diff` lists unmerged files, including conflicts that have no ref, such as those from `git stash pop`.

4. **Stage.** Which branch applies depends on step 3.

   **An operation is in progress, or files are unmerged.** The index holds the operation's result, so do not unstage
   anything and do not split the commit. Unstaging drops the other side's changes or a conflict entry.

   - Stop and tell the user when `git status --long` reports a rebase, an `am` session, a cherry-pick, or a revert in
     progress.
   - `git status --porcelain=v2` marks unmerged files with a leading `u`. Resolve one yourself only when its line
     starts with `u UU N...` or `u AA N...`, every mode on the line is `100644`, `100755`, or `000000`, and
     `git diff --no-relative` does not report `Binary files differ` for it. Ask the user about every other unmerged
     file: Git cannot find conflict markers in those, so the commands below would stage them without warning. Stage
     each one only after the user resolves it.
   - Stage the files you may resolve with `git add --resolved -- <paths>` (Git 2.56 or later). On older Git, run
     `git diff --check -- <paths>` and stage with `git add -- <paths>` only if it reports no "leftover conflict
     marker"; ignore whitespace warnings that come from the other branch.
   - Then run `git diff --name-only --no-relative` and `git ls-files --others --exclude-standard`. Show the user the
     edits in other files, skipping those still unmerged, and stage only the paths they approve.
   - `git add` fails on a path Git prints in quotes, such as one with non-ASCII characters. Ask the user about it.

   **Nothing is in progress.** Put one logical change in each commit. Unstage the files of other changes first, then
   stage this one's:

   ```bash
   git reset -q -- path/to/other-file
   git add -- path/to/file1 path/to/file2
   git add -- '*.test.*'
   ```

   - Quote a glob. Unquoted, the shell expands it and misses files in subdirectories.
   - Never use `git add -p` or `git add -i`; they wait for a person.
   - Review `git diff --staged --name-only`. Do not commit secrets: `.env` files, credentials, private keys.

5. **Write the message** from the diff: the type is the kind of change, the scope is the area it touches, and the
   summary says what changed.

6. **Commit.**

   - After `MERGE_HEAD`, `CHERRY_PICK_HEAD`, or `REVERT_HEAD`: `git commit --no-edit`, with no paths, no `--cleanup`,
     and no `-m`. This keeps the message Git prepared, including its `Conflicts:` comment lines.
   - Otherwise pass each paragraph as its own `-m`; Git separates them with a blank line, in any shell. For a long
     message, write it to a temporary file and use `git commit -F <file>`.

   ```bash
   git commit -m "fix(parser): accept empty input" -m "An empty file caused a crash." -m "Closes: #123"
   ```

7. **Confirm** with `git log -1 --stat --first-parent` and `git status --porcelain`.

## Safety rules

- Do not change the Git configuration.
- Do not use `--no-verify` unless the user says to. Hooks can live in `.git/hooks` or in the Git configuration.
- When a hook fails, Git has made no commit. Fix the problem, stage again, and rerun the same `git commit`. Do not
  use `--amend`, which would change the previous commit.
- Do not rewrite history unless the user says to: no `git reset --hard`, `git rebase`, or `git history`.
- Do not push unless the user says to, and never force push to the default branch.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `documentation-and-adrs` (`.claude/skills/documentation-and-adrs/`): load when the change needs a decision record
  or a changelog entry.
