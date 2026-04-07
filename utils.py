"""
utils.py - LLM integration and safe code execution logic
for Auto Data Analyst (Chat with CSV)
"""

import json
import re
import traceback
import pandas as pd
import requests
from typing import Optional


# ─────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────

OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-4o-mini"

SYSTEM_PROMPT = """You are a professional data analyst. Given dataset columns and a user query, generate:
1. Insight in simple English
2. Pandas code using 'df'
3. Chart type

Rules:
- Only use Pandas operations on the variable 'df'
- Do not import any libraries
- Do not use external files or APIs
- Do not use os, sys, subprocess, open(), exec(), eval(), or any file/system calls
- The code result must be stored in a variable called 'result'
- Output STRICTLY in JSON format with no markdown, no code fences, no extra text

Output format:
{
  "analysis": "plain English insight about the data",
  "code": "pandas code using df, result must be stored in 'result'",
  "chart": "bar | line | pie | scatter | histogram | none"
}"""


# ─────────────────────────────────────────────
# LLM CALL
# ─────────────────────────────────────────────

def call_llm(
    user_query: str,
    columns: list[str],
    dtypes: dict,
    sample_data: str,
    api_key: str,
    model: str = DEFAULT_MODEL,
) -> dict:
    """
    Call the OpenRouter LLM API and return a structured response dict.
    Returns: {"analysis": str, "code": str, "chart": str}
    """
    column_info = "\n".join(
        [f"  - {col} ({dtype})" for col, dtype in dtypes.items()]
    )

    user_message = f"""Dataset columns and types:
{column_info}

Sample data (first 3 rows):
{sample_data}

User question: {user_query}

Respond ONLY with valid JSON. No markdown, no explanation outside JSON."""

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://auto-data-analyst.app",
        "X-Title": "Auto Data Analyst",
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.2,
        "max_tokens": 1000,
    }

    try:
        response = requests.post(
            OPENROUTER_API_URL,
            headers=headers,
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        raw = response.json()["choices"][0]["message"]["content"].strip()

        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)

        parsed = json.loads(raw)

        # Validate expected keys
        for key in ("analysis", "code", "chart"):
            if key not in parsed:
                parsed[key] = "" if key != "chart" else "none"

        return {"success": True, "data": parsed}

    except requests.exceptions.HTTPError as e:
        return {"success": False, "error": f"API HTTP error: {e}"}
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out. Please try again."}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"LLM returned invalid JSON: {e}. Raw: {raw[:300]}"}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}


# ─────────────────────────────────────────────
# SAFE CODE EXECUTION
# ─────────────────────────────────────────────

# Forbidden patterns — blocked for security
FORBIDDEN_PATTERNS = [
    r"\bimport\b",
    r"\b__import__\b",
    r"\bopen\s*\(",
    r"\bexec\s*\(",
    r"\beval\s*\(",
    r"\bos\s*\.",
    r"\bsys\s*\.",
    r"\bsubprocess\b",
    r"\bshutil\b",
    r"\bpathlib\b",
    r"\bbuiltins\b",
    r"\bglobals\s*\(",
    r"\blocals\s*\(",
    r"\bgetattr\s*\(",
    r"\bsetattr\s*\(",
    r"\bdelattr\s*\(",
    r"__\w+__",          # dunder attributes
    r"\bcompile\s*\(",
]


def is_code_safe(code: str) -> tuple[bool, str]:
    """
    Check whether the LLM-generated code is safe to execute.
    Returns (is_safe, reason).
    """
    for pattern in FORBIDDEN_PATTERNS:
        if re.search(pattern, code):
            return False, f"Forbidden pattern detected: '{pattern}'"
    return True, ""


def execute_code(code: str, df: pd.DataFrame) -> dict:
    """
    Safely execute LLM-generated Pandas code against a DataFrame.
    The code must assign its output to a variable named 'result'.
    Returns: {"success": bool, "result": any, "error": str}
    """
    # Safety check
    safe, reason = is_code_safe(code)
    if not safe:
        return {
            "success": False,
            "result": None,
            "error": f"Code blocked for security: {reason}",
        }

    # Execution sandbox — only expose 'df' and 'pd'
    local_ns = {"df": df.copy(), "pd": pd}

    try:
        exec(compile(code, "<llm_code>", "exec"), {"__builtins__": {}}, local_ns)

        if "result" not in local_ns:
            return {
                "success": False,
                "result": None,
                "error": "Code did not assign output to 'result'.",
            }

        return {"success": True, "result": local_ns["result"], "error": None}

    except Exception:
        return {
            "success": False,
            "result": None,
            "error": traceback.format_exc(limit=3),
        }


# ─────────────────────────────────────────────
# DATA HELPERS
# ─────────────────────────────────────────────

def detect_date_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Attempt to auto-convert columns that look like dates.
    Returns the modified DataFrame.
    """
    for col in df.columns:
        if df[col].dtype == object:
            try:
                converted = pd.to_datetime(df[col], infer_datetime_format=True)
                if converted.notna().sum() > len(df) * 0.7:
                    df[col] = converted
            except Exception:
                pass
    return df


def get_column_summary(df: pd.DataFrame) -> dict:
    """Return a lightweight summary dict for the dataset."""
    return {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "nulls": df.isnull().sum().to_dict(),
        "numeric_cols": list(df.select_dtypes(include="number").columns),
        "categorical_cols": list(df.select_dtypes(include=["object", "category"]).columns),
        "date_cols": list(df.select_dtypes(include=["datetime64"]).columns),
    }


def generate_example_questions(df: pd.DataFrame) -> list[str]:
    """
    Generate 3 context-aware example questions based on column types.
    """
    summary = get_column_summary(df)
    questions = []

    num_cols = summary["numeric_cols"]
    cat_cols = summary["categorical_cols"]
    date_cols = summary["date_cols"]
    cols = summary["columns"]

    if num_cols:
        questions.append(f"What is the average {num_cols[0]}?")
    if len(num_cols) >= 2:
        questions.append(f"Show the distribution of {num_cols[0]} as a histogram.")
    if cat_cols and num_cols:
        questions.append(f"What is the total {num_cols[0]} by {cat_cols[0]}? Show a bar chart.")
    if date_cols and num_cols:
        questions.append(f"How does {num_cols[0]} change over {date_cols[0]}? Show a line chart.")
    if cat_cols:
        questions.append(f"What are the top 5 values in {cat_cols[0]}?")
    if len(num_cols) >= 2:
        questions.append(f"Is there a correlation between {num_cols[0]} and {num_cols[1]}?")
    if not questions:
        questions.append(f"Show me a summary of the {cols[0]} column.")
        questions.append("How many rows are there in total?")
        questions.append("Which column has the most missing values?")

    return questions[:3]