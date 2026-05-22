import os
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CALCULATOR_FILE = ROOT / "calculator.py"
TEST_FILE = ROOT / "tests" / "test_calculator.py"


def extract_python_code(text: str) -> str:
    """Extract Python code from markdown response if needed."""
    match = re.search(r"```(?:python)?\n(.*?)```", text, re.DOTALL)
    if match:
        return match.group(1).strip() + "\n"
    return text.strip() + "\n"


def call_gemini(old_code: str, tests: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is not set. Skipping improvement.")
        return old_code

    model = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"

    prompt = f"""
You are improving a small Python calculator module.

Rules:
- Return ONLY valid Python code.
- Do NOT use markdown unless unavoidable.
- Keep these function names unchanged: add, subtract, multiply, divide.
- Do NOT break existing tests.
- Keep the code simple and readable.
- You may improve docstrings, type hints, validation, and style.

Current calculator.py:
{old_code}

Existing tests:
{tests}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 2048,
        },
    }

    for attempt in range(5):
        response = requests.post(url, json=payload, timeout=60)

        if response.status_code == 429:
            wait_time = 20 * (attempt + 1)
            print(f"Gemini rate limit. Waiting {wait_time}s...")
            time.sleep(wait_time)
            continue

        if response.status_code == 404:
            print(f"Gemini model '{model}' not found. Skipping improvement safely.")
            print(response.text)
            return old_code

        response.raise_for_status()
        data = response.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return extract_python_code(text)

    print("Gemini API is still rate limited. Skipping improvement safely.")
    return old_code


def main() -> int:
    old_code = CALCULATOR_FILE.read_text()
    tests = TEST_FILE.read_text()

    new_code = call_gemini(old_code, tests)

    required_names = ["def add", "def subtract", "def multiply", "def divide"]
    if not all(name in new_code for name in required_names):
        print("LLM output removed required function names. Skipping.")
        return 0

    if new_code != old_code:
        CALCULATOR_FILE.write_text(new_code)
        print("calculator.py improved.")
    else:
        print("No changes.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
