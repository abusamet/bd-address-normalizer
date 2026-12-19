# Contributing

Thanks for helping Bangladeshi sellers ship to findable addresses.

## Ground rules
- Keep it stdlib-only and offline: no network calls, no API keys.
- Never guess a district from an ambiguous place name; report ambiguity.
- New place/alias data needs a test. Sample data must be obviously fictional.
- Run the tests before opening a PR: `python -m unittest discover -s tests -v`

## Adding places
Add entries to `PLACES` in `bd_address_normalizer/data.py` with every
district the name occurs in, plus a test in `tests/test_core.py`.
