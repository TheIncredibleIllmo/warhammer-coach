---
role: tester
edit: tools/test_format_age.py
read: tools/workspace.py
verify: test -f tools/test_format_age.py && python3 -m unittest discover -s tools -p test_format_age.py
---
Write the new file tools/test_format_age.py. It tests `format_age` in tools/workspace.py, which turns a
time in the past into a short age.

Start the file with these lines:

    import time
    import unittest

    import workspace


    class FormatAgeTest(unittest.TestCase):

Add four test methods. Each calls workspace.format_age with time.time() minus a number of seconds:
- 95 seconds gives "1m"
- 7300 seconds gives "2h"
- 180000 seconds gives "2d"
- time.time() plus 100 (a time in the future) gives "0s"

Nothing else.
