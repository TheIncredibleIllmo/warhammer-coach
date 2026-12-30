---
role: implementer
edit: tools/usage.py
read: tools/test_run_task.py
verify: python3 -m unittest discover tools
---
Make the token report fair. Do not change any test; `test_the_report_compares_tools_with_and_without_a_cache` fails until this is done and shows the exact columns.

Why: Cline reports no cached tokens for Gemma, so everything it reads again counts in full, while the other tools list it apart. And a run that was not judged (`passed` is None: interrupted, or the check was wrong) says nothing about the model, but its tokens count against it today.

- `per_pass()` counts only the tokens of judged runs. Failed runs stay in.
- New column `With cached` after `Tokens per passed task`: tokens in, cached and out of the judged runs, divided by the runs that passed. `no pass yet` when none did.
- New column `Out per second` after `Out`: tokens out divided by seconds, over all runs of the row, one decimal. 0 seconds must not crash.
- Change the paragraph under the table so that it says: tokens per passed task counts in plus out of judged runs, failed ones included. Gemma's tool reports no cache, so compare tools by `With cached`. A low `Out per second` for Gemma means a busy computer, not a bad model.
- The Roles table stays as it is.

At most 3 parameters per function. Reuse what is there. Match the style of the file.
