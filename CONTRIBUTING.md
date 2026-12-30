# Contributing and repository change policy

## Protected main-branch workflow

The `main` branch is the release and production branch. Do not commit, push, or merge changes directly to `main`.

Every change must follow this workflow:

1. Update your local view of `main` and create a dedicated feature or fix branch from the latest `main`.
2. Make only the changes needed for the task.
3. Add or update appropriate automated tests. For bug fixes, add a regression test that reproduces the bug and would fail before the fix.
4. Run the complete test suite locally and fix failures. Do not delete, weaken, or rewrite existing tests just to make a change pass.
5. Push the branch and open a pull request targeting `main`. Explain the change, test coverage, and test results.
6. Wait for the GitHub Actions **Tests** workflow to pass. A failing, missing, or still-running required check means the PR is not ready to merge.
7. Review the diff and merge through the pull request only after checks pass. Prefer squash merge for a focused change.

These rules apply to every contributor and every coding assistant, including AI-generated changes. The identity of the author or tool does not create an exception.

## Review checklist

- [ ] Branch was created from the latest `main`.
- [ ] Change is focused and does not contain unrelated edits.
- [ ] Appropriate tests were added or updated.
- [ ] Existing tests were preserved unless a justified change was explicitly explained.
- [ ] Full test suite passes locally.
- [ ] GitHub Actions **Tests** check passes on the PR.
- [ ] PR diff was reviewed before merging.

## Enforcement note

This document and the pull-request template communicate the repository policy. GitHub branch protection or a repository ruleset must also be enabled on `main` to technically block direct pushes and require the **Tests** status check. Documentation and CI workflows alone cannot prevent an administrator or a user with bypass permission from pushing directly.
