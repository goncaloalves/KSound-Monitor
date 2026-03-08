# Contributing

Thanks for your interest in KSound-Monitor.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Guidelines

- Keep the project Linux- and KDE-focused
- Prefer small, reviewable pull requests
- Update `README.md` when behavior changes
- Add or update tests when changing parsing or switching logic
- Keep the curated icon picker useful for common audio-output scenarios
