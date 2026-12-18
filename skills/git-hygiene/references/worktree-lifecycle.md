# Worktree and checkout lifecycle

Every checkout an agent creates needs an owner, an end condition and a cleanup
step. Most leftover checkouts belong to tasks that stopped at "PR opened" and
never returned after the merge. Use this reference when creating a checkout,
when ending a task before its merge, and when starting new work in a repository
that earlier tasks touched.

## Create checkouts that can be found and removed

- Add a linked worktree of the existing local checkout. Do not clone a second
  copy of a repository that is already checked out locally. Linked worktrees
  share refs, so unpushed commits stay visible to the main checkout after the
  worktree is gone.
- Name the branch and directory after the task, and include a date when the
  task may outlive the session. Record the path, branch and base SHA in the
  task channel or handoff.
- When the tool needs a full clone (another host, a bare mirror, a fleet-wide
  operation), put every clone under one dated task directory outside the
  project folders. Delete the whole directory at the endpoint after preserving
  its unpushed refs (below).
- Write screenshots, reports and build output to a recorded scratch location,
  not into the worktree, so removal does not mean auditing ignored files.

## Retain on purpose, never by default

A worktree that outlives its task must have a stated reason and release
condition. Report it as retained with that condition: "remove after PR #N
merges", "remove after the benchmark evidence is filed", or a review date.

`git worktree lock` only prevents pruning. Use it for portable or removable
media, or a checkout that other records reference by path. Put the owner,
reason and release condition in the lock message:

```sh
git worktree lock --reason "owner: TASK; holds source for EVIDENCE; release after CONDITION or by YYYY-MM-DD" PATH
```

When the condition is met, unlock and remove the worktree. Do not keep a lock
because its reason sounds important; check whether the condition still holds.

## Never leave work only on a local branch

A commit that exists only on a local branch has one copy and no record of its
purpose. Before a task ends, every branch it created is one of:

- merged, then deleted with [branch cleanup](branch-cleanup.md);
- pushed with an open PR (a draft PR when the work is unfinished) that states
  what remains;
- abandoned: archived under a non-branch ref such as `refs/archive/branches/NAME`
  and deleted, with the reason in the handoff.

Do not leave unpushed branches for a later task to rediscover. If pushing is
not authorized, report each local-only branch, its tip and what remains.

## Ending before the merge

When the endpoint is an open PR or a pushed branch, the worktree stays until
the merge, but cleanup remains this task's obligation:

1. Commit or deliberately discard all work. Push the branch so the worktree
   holds nothing unique.
2. Remove task-owned scratch output now; do not leave it for the post-merge
   step.
3. Report the retained worktree, its branch, the PR and the release condition.
4. If the session can wait for the merge, run [branch cleanup](branch-cleanup.md)
   when it lands. Otherwise leave the record for the next sweep.

## Sweep earlier leftovers when starting work

Before creating a new worktree in a repository, list its existing worktrees
(`git worktree list --porcelain`) and identify ones earlier tasks created.
For each, establish one of the following and act on it within existing
authority:

- **Integrated:** its HEAD is an ancestor of the base, its tree matches what
  the base would contain after merging it (squash or rebase merges), or the
  host reports its PR merged with that exact head. Remove it with
  [branch cleanup](branch-cleanup.md).
- **Superseded:** the work is not merged, but the base has since rewritten the
  same files or adopted the change differently. Archive it (below) and remove
  it. Record the evidence for the verdict.
- **Still relevant:** open PR, recent activity, unique work not on the base, or
  an active process uses it. Keep it and report it.
- **Orphaned:** its repository was moved or deleted. Check the moved
  repository, if any, for unpushed refs and uncommitted changes before
  deleting the directory.

Do not sweep another active task's worktrees. Check running processes, recent
modification times and lock reasons first. When unsure, report the candidate
instead of removing it.

## Preserve before removal

Removing a worktree must never be the only copy of anything.

- Record the HEAD under a non-branch ref in the owning repository, for example
  `refs/archive/worktrees/BRANCH` or `refs/archive/worktrees/detached-SHA`, so
  that deleting the branch does not orphan the commit.
- Snapshot uncommitted and untracked work as a commit object built from a
  temporary index, and record it under the same archive name with an
  `-uncommitted` suffix. Leave regenerable screenshots and build output out of
  the snapshot rather than bloating the repository.
- For a temporary full clone, fetch its unpushed branches and archive refs into
  the main checkout under `refs/archive/clones/CLONE/...` and verify each ref
  resolves to the same commit before deleting the clone.

Recover with `git worktree add PATH refs/archive/worktrees/NAME`.

## Remove completely

Remove the worktree with `git worktree remove`. Then remove what the task
created around it: empty parent directories, wrapper directories that held
several checkouts, and tool bookkeeping files such as an agent app's worktree
name marker when they are the only content left. Delete only paths this task
created and has verified are empty or disposable. Run `git worktree prune`
only for entries whose directories are already gone and are not locked.
