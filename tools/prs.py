#!/usr/bin/env python3
"""Show open pull requests and unresolved review conversations."""
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

import repos


# GitHub charges for every conversation that could come back: 100 pull requests would use up the hourly limit in ten runs.
QUERY = """
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    name
    pullRequests(first: 10, states: OPEN) {
      pageInfo { hasNextPage }
      nodes {
        number headRefName mergeable autoMergeRequest { enabledAt }
        reviewThreads(last: 100) {
          pageInfo { hasPreviousPage }
          nodes {
            isResolved path line originalLine
            comments(first: 1) { nodes { databaseId body } }
          }
        }
        commits(last: 1) {
          nodes { commit { statusCheckRollup {
            contexts(first: 100) {
              pageInfo { hasNextPage }
              nodes {
                __typename
                ... on CheckRun { name status conclusion }
                ... on StatusContext { context state }
              }
            }
          } } }
        }
      }
    }
  }
}
"""
TIMEOUT = 30


def gh(folder, *args):
    return subprocess.run(
        ["gh", *args], cwd=repos.ROOT / folder, capture_output=True,
        text=True, timeout=TIMEOUT, check=True,
    ).stdout


def one_line(text):
    return " ".join("".join(char if char.isprintable() else " " for char in text).split())


def checks(pr):
    commits = pr["commits"]["nodes"]
    rollup = commits[-1]["commit"]["statusCheckRollup"] if commits else None
    if not rollup:
        return []
    contexts = rollup["contexts"]
    if contexts["pageInfo"]["hasNextPage"]:
        raise ValueError("more than 100 checks")
    result = []
    for check in contexts["nodes"]:
        if check["__typename"] == "CheckRun":
            name = check["name"]
            state = check["conclusion"] if check["status"] == "COMPLETED" else check["status"]
        else:
            name, state = check["context"], check["state"]
        if name == "auto-merge":
            continue
        if state in ("SUCCESS", "NEUTRAL", "SKIPPED"):
            status = "passed"
        elif state in ("FAILURE", "ERROR", "CANCELLED", "TIMED_OUT",
                       "ACTION_REQUIRED", "STALE", "STARTUP_FAILURE"):
            status = "failed"
        else:
            status = "running"
        result.append((name, status))
    return result


def render(name, pr):
    enabled = pr["autoMergeRequest"] is not None
    lines = [f"{name} #{pr['number']}  {pr['headRefName']}  auto-merge {'on' if enabled else 'off'}"]
    results = checks(pr)
    if results:
        lines.append("  " + "   ".join(f"{name}: {status}" for name, status in results))
    review_threads = pr["reviewThreads"]
    if review_threads["pageInfo"]["hasPreviousPage"]:
        raise ValueError("more than 100 review conversations")
    threads = [thread for thread in review_threads["nodes"] if not thread["isResolved"]]
    waits = [name for name, status in results if status != "passed"]
    if threads:
        waits.append("open conversations")
    if pr["mergeable"] == "CONFLICTING":
        waits.append("conflict")
    elif pr["mergeable"] == "UNKNOWN":
        waits.append("mergeability")
    if not enabled:
        waits.append("auto-merge off")
    lines.append("  waits for: " + (", ".join(waits) if waits else "ready"))
    for thread in threads:
        comments = thread["comments"]["nodes"]
        if not comments or comments[0]["databaseId"] is None:
            raise ValueError("a conversation has no usable first comment")
        comment = comments[0]
        line = thread["line"] if thread["line"] is not None else thread["originalLine"]
        location = f"{one_line(thread['path'])}:{line if line is not None else 'unknown'}"
        text = one_line(comment["body"])[:600]
        lines.extend((f"  #{comment['databaseId']} {location}", f"    {text}"))
    return "\n".join(lines)


def read_repo(folder):
    label = folder or repos.ROOT.name
    try:
        origin = repos.git(folder, "remote", "get-url", "origin").strip()
        match = re.fullmatch(r"(?:https://github\.com/|git@github\.com:)([^/\s?#:]+)/([^/\s?#:]+?)(?:\.git)?", origin)
        if not match:
            return [], f"{label}: origin is not a GitHub repo."
        owner, name = match.groups()
        label = name
        response = json.loads(gh(folder, "api", "graphql", "-f", f"owner={owner}",
                                 "-f", f"name={name}", "-f", f"query={QUERY}"))
        if response.get("errors"):
            if any(error.get("type") == "RATE_LIMIT"
                   or "rate limit" in str(error.get("message", "")).lower()
                   for error in response["errors"] if isinstance(error, dict)):
                return [], f"{label}: the hourly GitHub limit is used up; wait, do not try again and again."
            raise ValueError("GitHub returned a GraphQL error")
        pull_requests = response["data"]["repository"]["pullRequests"]
        if pull_requests["pageInfo"]["hasNextPage"]:
            raise ValueError("more than 10 open pull requests")
        return [render(name, pr) for pr in pull_requests["nodes"]], None
    except FileNotFoundError:
        reason = "gh is not installed"
    except subprocess.TimeoutExpired:
        reason = "the GitHub request timed out"
    except subprocess.CalledProcessError as error:
        label = folder or repos.ROOT.name
        if "rate limit" in f"{error.stdout or ''} {error.stderr or ''}".lower():
            reason = "the hourly GitHub limit is used up; wait, do not try again and again"
        else:
            reason = "gh could not access GitHub; check authentication and network"
    except OSError:
        reason = "gh could not be started"
    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        reason = "GitHub returned incomplete or invalid pull request data"
    return [], f"{label}: {reason}."


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(read_repo, repos.folders()))
    failed = False
    found = False
    for entries, error in results:
        if error:
            print(error)
            failed = True
        for entry in entries:
            print(entry)
            found = True
    if not found and not failed:
        print("No open pull requests.")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
