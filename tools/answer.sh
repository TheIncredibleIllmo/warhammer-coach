#!/bin/sh
# Reply to one finding of a review and resolve its conversation: tools/answer.sh warhammer-coach-api 4 <comment id> "<text>"
set -eu
[ $# -eq 4 ] || { sed -n 2p "$0" >&2; exit 2; }
owner=TheIncredibleIllmo repo=$1 pr=$2 comment=$3
# A short name works too: api, ui, e2e or extractor.
case "$repo" in warhammer-coach*) ;; *) repo=warhammer-coach-$repo ;; esac
gh api "repos/$owner/$repo/pulls/$pr/comments/$comment/replies" -f body="$4" --silent
# shellcheck disable=SC2016 # the $ belong to GraphQL
thread=$(gh api graphql -F pr="$pr" -f owner="$owner" -f repo="$repo" -f query='
  query($owner: String!, $repo: String!, $pr: Int!) {
    repository(owner: $owner, name: $repo) { pullRequest(number: $pr) {
      reviewThreads(first: 100) { nodes { id comments(first: 1) { nodes { databaseId } } } } } } }' \
  --jq ".data.repository.pullRequest.reviewThreads.nodes[] | select(.comments.nodes[0].databaseId == $comment) | .id")
[ -n "$thread" ] || { echo "Replied, but found no conversation that starts with $comment." >&2; exit 1; }
# shellcheck disable=SC2016
gh api graphql -f thread="$thread" -f query='mutation($thread: ID!) { resolveReviewThread(input: {threadId: $thread}) { thread { isResolved } } }' \
  --jq '"Resolved: \(.data.resolveReviewThread.thread.isResolved)"'
