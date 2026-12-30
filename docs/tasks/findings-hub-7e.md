---
role: implementer
level: 2
edit: tools/prs.py, tools/test_prs.py, tools/run_tasks.py, tools/test_run_task.py
verify: python3 -m unittest tools/test_prs.py && python3 -m unittest tools/test_run_task.py
---
Two findings from the review.

1. `tools/prs.py` reads the last 100 conversations of a pull request and does not ask whether there are more. With more than 100, an old open one is missing and the tool may say "ready". Ask for the `pageInfo` of `reviewThreads`, and report incomplete data as a failure, the way the pull requests and the checks already do.
2. `lanes` in `tools/run_tasks.py` loses the order of the tasks when a task joins two lanes. The tasks "API one, UI one, API two, both" come back with the UI task first, and with other orders a later task can overtake an earlier one of the same repo. Inside every lane the tasks keep the order in which they were given. Tasks without a repo in common stay in different lanes.

One test for each that fails without the fix. For the second, use tasks for one repo, for another, and for both, in more than one order.
