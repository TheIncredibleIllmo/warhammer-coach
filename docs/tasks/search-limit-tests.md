---
role: tester
level: 1
edit: extractor/tests/test_ask.py
read: extractor/ask.py
verify: cd extractor && python3 -m unittest discover tests && [ $(grep -c "    def test_" tests/test_ask.py) -eq 6 ] && grep -q "test_search_gives_no_more_than_the_limit" tests/test_ask.py && grep -q "test_search_without_a_match_is_empty" tests/test_ask.py
---
Add two tests to the class `AskTests` in `extractor/tests/test_ask.py`. Put them directly after `test_search_puts_the_best_match_first`. Change nothing else.

```python
    def test_search_gives_no_more_than_the_limit(self):
        chunks = [("a", "charge"), ("b", "charge roll"), ("c", "charge again")]
        self.assertEqual(2, len(ask.search("charge", chunks, 2)))
```

The second one, `test_search_without_a_match_is_empty`, uses the same three chunks, searches for `"morale"` with the limit 2, and expects an empty list `[]`.
