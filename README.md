# Task 1 - Git Automation Self Improvement

Minimal repository for automatic LLM-based code improvement.

## What it does

- Has a simple `calculator.py` module.
- Has pytest tests.
- Runs tests before improvement.
- Calls Gemini to improve `calculator.py`.
- Runs tests after improvement.
- Commits changes back to GitHub if tests pass.
- Runs manually or every 2 hours.

## Required GitHub Secret

Repository → Settings → Secrets and variables → Actions → New repository secret:

```text
GEMINI_API_KEY=your_google_ai_studio_key
```

Optional variable:

```text
GEMINI_MODEL=gemini-2.0-flash-lite
```

## Local test

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```
