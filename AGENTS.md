# Engineering guide

This is a dependency-free Python project. `north_pole/` contains four independent modules: `routing.py`, `classification.py`, `inventory.py`, and `payload.py`. `tests/` contains standard-library unittest behavior tests organized by module. `logs/production.log` is fictional diagnostic context; `incidents/REPORT_TEMPLATE.md` is the blank report template. `.github/workflows/tests.yml` runs the suite in GitHub Actions.

Run all tests from the repository root:

```sh
python3 -m unittest discover -s tests -v
```

Run one system with, for example, `python3 -m unittest discover -s tests -p 'test_routing.py' -v`. The baseline has four known failures, one in each system; the command exits nonzero. Preserve truthful assertions and investigate behavior against the documented contracts. Do not hide failures with skips or expected-failure annotations.

Keep changes small and readable. Use only the standard library, retain independent modules, and test observable behavior with `unittest`. Validate inputs at public boundaries when the contract calls for it. Keep units explicit, avoid adding persistence or network dependencies, and update documentation when behavior or commands change. For incidents, copy the template to a new descriptive file and support findings with reproducible evidence. Never put real personal data or secrets in this repository.
