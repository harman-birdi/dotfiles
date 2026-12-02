---
name: review-mock-integration-prs
description: Use when reviewing or tracking the open VantaInc/obsidian PRs that mock data or integrations, such as the GCP, Azure, Tenable, Wiz, and Workday stacks. Also use to refresh the PR tracker, run agent reviews of mock data set, mock fetcher, or CDC mock PRs, walk through verdicts, post reviews, or handle a stale review.
---

# Review mock integration PRs

## Before you start

- `<me>` below is the GitHub login of the person you work for: `gh api user --jq .login`.
- If `/mnt/shared/ai-dev/open-mock-integration-prs/tracker.md` does not exist on this box, stop and
  tell the user. Do not create it.
- **Never post for the user without explicit approval.** Before any `gh pr review` or
  `gh pr comment`, show the user the exact body and the command, and wait for them to approve that
  exact text in this conversation. Approval covers one post. If the text changes, ask again.

## Tracker

The tracker is `/mnt/shared/ai-dev/open-mock-integration-prs/tracker.md`. It holds the scope, the review priority, and the PR table with one row for each PR. The verdict files are in the same folder.

Keep the tracker up to date. Update it after each step below that changes the state of a PR, and commit it with jj in `/mnt/shared/ai-dev/open-mock-integration-prs`. When you add a PR to the table, put it in its stack in stack order.

## Review procedure

### 0. Refresh the tracker

Do this at the start of each session, and before you report the PR status to the user.

1. Get the current head of each PR in the tracker table:
   `gh pr view <n> --json headRefOid,reviewDecision,isDraft,state`
2. Get your latest approve or request-changes review on each PR:
   `gh api "repos/VantaInc/obsidian/pulls/<n>/reviews?per_page=100" --paginate --jq '[.[] | select(.user.login == "<me>" and (.state == "APPROVED" or .state == "CHANGES_REQUESTED" or .state == "DISMISSED"))] | last | "\(.state) \(.commit_id[0:8]) \(.submitted_at[0:10])"'`
3. Update "Current head", "My review" and the snapshot time in the column notes. Write "My review" as `Approved on <sha> (<date>)`, `Changes requested on <sha> (<date>)`, `Dismissed on <sha> (<date>)`, or `None`.
4. If a head moved after the reviewed head, update "Next step".
5. Commit the tracker with jj.

### 1. Run the agent reviews

1. Find the PRs with no verdict, or with a head that moved after the last verdict.
2. Fetch each PR head before you start the agents, so that the agents do not fetch at the same time:
   `git fetch origin "+pull/<n>/head:refs/remotes/origin/pr/<n>"`, then `git fetch origin main`.
3. Start one subagent for each PR, all at the same time. Use the `general-purpose` type, the Opus model and high effort. Use the prompt basis below and add:
   - The PR link, title, author, base branch and the head SHA to review.
   - Stack context: the other PRs in the stack, and the open data set PRs to check for overlap.
   - The worktree path: `git -C /workspaces/obsidian worktree add --detach <scratchpad>/worktrees/pr-<n> origin/pr/<n>`. Retry on a git lock error.
   - Delete the worktree when the review is finished, also when the review stops early: `git -C /workspaces/obsidian worktree remove --force <path>`, then `git -C /workspaces/obsidian worktree prune`.
   - Load the `demo-domains:generate-mock-data` and `demo-domains:mock-an-integration` skills.
   - Read-only: post nothing on GitHub, and do not commit in `/mnt/shared/ai-dev/open-mock-integration-prs`.
   - Before the review starts, read the latest head and every comment on the PR, so that the review has the full context:
     - `gh pr view <n> --json headRefOid,body,comments,reviews`
     - `gh api "repos/VantaInc/obsidian/pulls/<n>/comments?per_page=100" --paginate` (inline review comments and replies)
     - `gh api "repos/VantaInc/obsidian/issues/<n>/comments?per_page=100" --paginate` (conversation comments)
   - Check the PR head again at the end, and say so if it moved.
   - Write the verdict to `/mnt/shared/ai-dev/open-mock-integration-prs/pr-<n>-verdict.md`, or `/mnt/shared/ai-dev/open-mock-integration-prs/pr-<n>-verdict-v2.md` for a re-review. Start the file with `Verdict: APPROVE` or `Verdict: CHANGES SUGGESTED`, then `Reviewed head: <sha>`.
   - For a re-review, add a section that marks each point of the earlier review as RESOLVED, PARTLY RESOLVED, STILL OPEN or ANSWERED. Points that the user chose to leave out must not come back as blocking. A change to the real CDC behavior is the exception: it is always blocking.
4. When all agents are done, check that no review worktree is left (`git -C /workspaces/obsidian worktree list`). Remove any that remain.
5. Link each PR to its verdict file in the tracker, and commit the tracker with jj.

Prompt basis for each subagent:

> You must review the given PR. It is part of a stack that mocks data or integrations. It can add a mock data set (`demo-domains:generate-mock-data` skill), add mock fetchers or CDC mock sync handlers (`demo-domains:mock-an-integration` skill), or do other work that the stack needs, such as a mock credential, a demo domain seed, or shared mock files.
>
> Use git (ignore jj) to create a separate worktree for the PR review.
>
> For a mock data set PR, the most important thing is that it reuses or extends any existing mock data set that has already been merged into main or is in an open PR. Additionally, the mock data sets should be named as generically as possible and not be completely coupled to a single integration/vendor. Check every blueprint field against the rule mapping in building-a-data-set.md. A field with a stated count must use exactly. A test outcome on one record must use a named pin. A filler mix must use cycle, and a dependent field must use when or derive. Flag any blueprint where byIndex sets a field that is not a true per-record value, such as a name from a shared ID list, and list the rule that field should use instead.
>
> For a mock fetcher PR, the most important thing is that it reflects the real fetcher as closely as possible. The mock fetcher should also ensure to filter the mock data so that only the resources that a real fetcher fetches appear in the mock API payload.
>
> For any other change in the PR, such as a mock credential, a mock CDC connection ID, a demo domain seed, or shared mock files, the most important thing is that it does the same thing in the same way as the integrations that are already mocked on main. Check it against the `demo-domains:mock-an-integration` skill.
>
> Any change to the behavior of the real (non-mock) CDC path is an absolute blocker. This includes the connection generators in `packages/cloud-data-capture-connection-vanta/src/services/` and the real CDC plugins. Examples: a new or removed credential fetch option (such as `throwExceptionIfNoCredentials: false`), and any change to `decode`, `loadConnection` or `getMetadata`. The migration to a mock-aware base class that the `demo-domains:mock-an-integration` skill prescribes is allowed only if a real credential gets the same connection IDs, the same errors and the same connection as on main. Compare each changed line of the real path with main, and list every behavior change as blocking.
>
> For all PRs, ensure that they follow the established patterns defined in the skills. If there are outstanding comments/reviews on the PR, check if the review is valid.
>
> Read the latest comments on the PR and the latest head before you start. Read every comment from the PR author: the PR description, replies to reviews, inline comments, and comments in the author's own reviews. The author often explains a choice there. Use those explanations as context, and say in the verdict whether each explanation is valid.
>
> This review is strictly about integration mocking. Do not report CI failures, CI status, or PR size. The CI jobs report their own failures.
>
> If everything looks good, suggest an approval. Otherwise, list the reasons why an approval is not suggested. Write your verdict to a file in /mnt/shared/ai-dev/open-mock-integration-prs/.
>
> Delete your git worktree when you finish the review.

### 2. Walk through the verdicts with the user

Go one PR at a time, in the review priority order in the tracker.

1. Check that the PR head is still the reviewed head. If it moved, re-run the agent review on the new head first.
2. Read the comments that were posted on the PR after the verdict was written, including comments from the author. If a comment answers or changes a verdict point, tell the user when you show that point.
3. Show the user the PR link, the verdict file path and the full verdict: blocking reasons, should-fix items, non-blocking items, existing comments and what is correct. Leave out points about CI failures, CI status, or PR size.
4. Wait for the user's decision. The user chooses:
   - Approve, or request changes. A change to the real CDC behavior is always blocking.
   - Which points to include, which to drop, and which to ask as questions to the author.
   - Extra requests, for example "split the PR into a data set PR and a fetcher PR".
   - If the user says only "Request changes", include the blocking items, the should-fix items and a short list of the non-blocking items.
5. Write the review body in the scratchpad (`review-<n>.md`):
   - Address the author. Give file:line references and a fix for each point.
   - Do not speak for the user about things the user did not say, for example an earlier approval.
   - Do not mention CI failures, CI status, or PR size. Leave CI failures to the CI jobs.
   - End with the disclosure line: `🤖 Posted by Claude Code on <me>'s behalf after <me> <provenance>.`
6. Show the user the full review body and the exact `gh pr review` command. Wait for explicit approval of that text. Right before you post, check the PR head again. If it moved, stop and tell the user.
7. Post with `gh pr review <n> --request-changes --body-file <file>`, or `--approve`. Confirm that `reviewDecision` changed.
8. Update the row in the tracker (status, my review, reviewed head, next step), and commit the tracker with jj. "My review" gets the type of review, the head that you posted it on, and the date.

### 3. Handle a stale review

A review is stale when the author pushed after the verdict was written but before the review was posted.

1. Re-run the agent review on the new head, with a section on the status of each posted point.
2. Draft a follow-up comment. It says which points the new commits resolved, which points are withdrawn, and which are still open. It does not add new points. Bring new points to the user first. Show the user the exact comment and post it (`gh pr comment`) only after they approve that text.
3. Add the follow-up link to the tracker, and commit the tracker with jj.

A review is not stale when the author pushed after it was posted. Then the PR needs a re-review, not a follow-up.
