---
role: implementer
edit: tools/run_task.py
read: tools/test_run_task.py
verify: python3 -m unittest discover tools
---
Fix a bug in `run_session`. Do not change any test. `test_stopping_a_session_also_stops_what_it_started` fails because of it.

`process.terminate()` stops only the program we started. Cline is a small wrapper, and the real program is its child: it lives on, keeps the output open, and the loop over `process.stdout` never ends. A time limit then does nothing.

- Start the tool in its own process group (`start_new_session=True`) and send the signal to the whole group.
- When the group is still there 5 seconds after SIGTERM, send SIGKILL. A group that is already gone is no error.
- Ending twice must be safe: the timer, the window limit and Ctrl-C can all come at once. The first reason stays.
- Ctrl-C and SIGTERM to the runner must still end the tool and still count its tokens, as today.

Standard library only. At most 3 parameters per function. Match the style of the file.
