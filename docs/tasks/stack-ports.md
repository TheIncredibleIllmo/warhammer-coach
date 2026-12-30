---
role: implementer
level: 2
edit: tools/stack.sh, tools/test_stack.py
read: tools/tunnel.sh, tools/test_prs.py, API/src/AppHost/Properties/launchSettings.json
verify: sh -n tools/stack.sh && python3 -m unittest tools/test_stack.py
---
`tools/stack.sh up` and `e2e` fail with "Failed to start the AppHost" and a path to a log when something else already uses their ports. That happens whenever a pipeline runs on this Mac: it tests the same app on the same ports, through an `ssh` process. The person or agent then has to dig through logs, and nothing says that waiting is enough.

- Before `up` starts anything, check the ports the app needs: 5173, 15080 and 20080. When one is taken, start nothing, print one line that names the port and the program that holds it, and say what to do: when it is `ssh`, a pipeline is probably running, so wait for it; otherwise stop that program or run `tools/stack.sh down`. Exit with 1.
- `e2e` runs `down` first, so our own app never counts as a stranger. After `down` a port may need a moment to become free: try for up to 10 seconds before you give up.
- `up` while our own app already runs works as it does today. Find out how it behaves now and keep that.
- Never stop a program this script did not start.
- It stays a small `sh` script that runs on macOS.

`tools/test_stack.py`: tests with fake `aspire`, `lsof`, `curl` and `npm` first on the `PATH`, in a temporary folder. They must not start the app, open a port, or need the network. Cover a free port, a port held by `ssh`, a port held by something else, and a port that becomes free while the script waits. Check that `aspire run` was not called when a port was taken. Do not make the tests wait for real seconds.

Do not run `tools/stack.sh` itself: a pipeline is using the ports.
