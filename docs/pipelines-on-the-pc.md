# Pipelines in parallel on the gaming PC

Plan, written 2027-01-01. **Nothing here is set up or tried yet.** It needs the owner: a purchase, a token and some work on the PC.

## Cost per month
| Item | Cost | Note |
| :--- | ---: | :--- |
| One extra self-hosted parallel job | **US$15** | Without it a second agent only waits: one job runs at a time |
| Electricity, if the PC is on all day just for this | about 45 to 60 kWh | Estimate, not measured: about 60 W idle, 180 W while it builds. Multiply by your price for 1 kWh |
| Electricity, if the PC is on anyway for the local model | about 2 to 5 kWh | Only the extra work of the builds |
| Agent software, Ubuntu, runs | US$0 | Self-hosted jobs have no minute limit |

**Total: US$15 plus electricity, so US$180 a year.** A third agent would be US$15 more.

Price from [Microsoft's pricing page](https://azure.microsoft.com/pricing/details/devops/azure-devops-services/), read 2027-01-01. The first self-hosted job is free for a private project, and the Azure DevOps project is private, although the code on GitHub is public. Public Azure DevOps projects, which had free parallel jobs, are [retired](https://learn.microsoft.com/azure/devops/organizations/projects/public-projects-retirement).

## Is it worth it?
Measured over 177 runs on three busy days, 2026-12-30 to 2027-01-01:

| | Total | Per run |
| :--- | ---: | ---: |
| Running | 513 minutes | about 3 |
| Waiting for the agent | 644 minutes | about 4 |

Runs wait longer than they work, so a second agent helps on days with many pull requests. On quiet days it changes nothing. A run does not get faster, and the review by Claude is not affected.

## Other ways
| Way | Cost per month | Why not, or when |
| :--- | ---: | :--- |
| Move the only agent to the PC | US$0 | No parallel runs, but the Mac stops building while you work on it |
| A Microsoft-hosted job beside the Mac | US$0 up to 1,800 minutes, then US$40 | Another project of the organisation already runs on hosted agents, so the free minutes are shared and may not be enough. Look at Organization settings, Parallel jobs |
| GitHub Actions on hosted runners | US$0 for public repos ([billing](https://docs.github.com/billing/managing-billing-for-github-actions/about-billing-for-github-actions)) | Runs in parallel, no computer of yours, no code from strangers on it. Costs work: all four pipelines and the merge rules move. The best long-term choice if US$15 is not wanted |

## Before you start: safety
The repos are public, and a self-hosted agent runs the code of a pull request on your computer.

- Keep builds of forks **off** in every pipeline. Check it after each new pipeline.
- Run the agent in its own Ubuntu (WSL 2), with the Windows drives and Windows programs closed to it (step 1). A PC you also use holds sign-ins and private files.
- WSL is not a strong wall. Do not keep secrets in that Ubuntu.

## Setup
The pipelines use `bash`, so the agent runs on Linux, not on Windows directly. No pipeline file has to change: both agents join the pool `Default`, and whichever is free takes the next job.

1. **Ubuntu for the agent only.** In PowerShell: `wsl --install -d Ubuntu-24.04`. In that Ubuntu, write `/etc/wsl.conf`, then run `wsl --shutdown`:
   ```
   [boot]
   systemd=true
   [automount]
   enabled=false
   [interop]
   enabled=false
   appendWindowsPath=false
   ```
2. **Memory.** With 48 GB, give WSL 16 GB in `%UserProfile%\.wslconfig` (`[wsl2]`, `memory=16GB`), so the local model keeps room.
3. **Docker.** Docker Desktop, Settings, Resources, WSL integration: switch on the new Ubuntu.
4. **Tools.** `sudo apt install git curl python3`. The pipelines install .NET and Node themselves. The UI and e2e pipelines run `playwright install --with-deps`, which needs `sudo` without a password: allow it for the agent's user for `apt-get` only, and try one run.
5. **Buy the job.** Azure DevOps, Organization settings, Billing: set self-hosted parallel jobs to 2.
6. **Token.** Create a personal access token with only "Agent Pools: read and manage", valid for one day. It is used once, at setup. Type it yourself; do not paste it to an agent.
7. **Agent.** Organization settings, Agent pools, `Default`, New agent, Linux. Then in the Ubuntu:
   ```
   ./config.sh                      # organisation URL, the token, pool Default, name gaming-pc
   sudo ./svc.sh install && sudo ./svc.sh start
   ```
8. **Keep it running.** WSL stops when nothing uses it. In Windows Task Scheduler, at sign-in: `wsl -d Ubuntu-24.04 --exec sleep infinity`. The PC must be signed in and must not sleep.

## Check before you rely on it
1. Both agents show "online" in the pool.
2. Switch the Mac agent off and run each of the four pipelines once on the PC. The browser tests have only ever run on macOS: a layout test can fail on Linux fonts.
3. Switch the Mac on, open two pull requests, and see two runs at the same time.
4. Do not run your own Docker containers on the PC during an e2e run: `run-on-agent.sh` removes every container that appeared while it ran.

## Undo
Set self-hosted parallel jobs back to 1, run `sudo ./svc.sh uninstall` and `./config.sh remove`, and remove the Ubuntu with `wsl --unregister Ubuntu-24.04`. Then change [architecture.md](architecture.md), which says the pipelines run one at a time.
