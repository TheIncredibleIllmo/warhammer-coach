---
role: implementer
edit: tools/claims.py, tools/run_task.py, .agents/hooks/agent_hook.py
read: tools/test_run_task.py, tools/test_agent_hook.py
verify: python3 -m unittest discover tools
---
Close three gaps in the guards between agents. Do not change any test; the new ones fail until this is done.

1. `undo_strays` in `tools/run_task.py`: when the model runs `git mv` on a file that already had unsaved changes, the content comes back but the deletion stays staged. Also unstage a stray that no longer exists after the run (`after[name]` is None), not only one that was unchanged before. Leave the staging of other files alone.
   Test: `test_renaming_a_file_with_unsaved_work_leaves_nothing_staged`.
2. `load_released` in `tools/claims.py`: it breaks on valid JSON with the wrong shape. Keep only entries that are an object with a text `owner` and a number `at`. Anything else counts as not there.
   Test: `test_broken_notes_about_finished_work_stop_nothing`.
3. `.agents/hooks/agent_hook.py`: a relative path is read from the shared root, also when the agent works inside `API/`. Read it from `event["cwd"]` when that folder is inside `ROOT`, else from `ROOT`. Use the same function for the claim in `collision` and for formatting and settling in `post`. Do not use the working directory of the hook process: Antigravity starts the hook in `.agents/`. `judge` stays as it is.
   Tests: `test_a_path_is_read_from_the_folder_the_agent_works_in`, `test_a_path_from_a_folder_elsewhere_is_read_from_the_shared_root`.

At most 3 parameters per function. Standard library only. Small changes, in the style of the files.
