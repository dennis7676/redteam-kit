# Contributing

From the repository root on macOS or Linux with Python 3.9 or later, run the isolated tests and synthetic workflow.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B plugins/redteam-kit/scripts/main.py example
```

Keep dependencies in the standard library. Use temporary projects and homes, synthetic examples and no external processes in tests. Include a failing case and a valid one for each rule.

To add a language, start from both files for one language in `plugins/redteam-kit/scripts/lang`. Translate the template, headings, column labels, vocabulary, patterns and messages. Preserve template variables, IDs, canonical keys and the order of lists. Register the language in common.py and main.py, then test brief generation, citation checks, decisions, measurement and a mixed-language ledger. Update the format guide and both entry documents. Keep model evaluation separate from format tests.
