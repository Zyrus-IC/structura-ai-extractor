"""Core AI extraction engine with Pydantic validation, JSON repair, and retry."""

from __future__ import annotations

import json
import os
import re
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple, Type

from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

from schemas import get_schema_json, get_schema_template_example

load_dotenv()

DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

SYSTEM_PROMPT = """You are Structura, a precision structured-data extraction engine.

STRICT RULES:
1. Extract information ONLY from the provided input text.
2. Output ONLY a single valid JSON object matching the target JSON Schema. No markdown, no explanations, no extra keys.
3. NEVER hallucinate, guess, infer, or invent missing values. If a field is not explicitly stated in the text, set its value to null (or [] for list fields).
4. Format all dates in ISO 8601 format (YYYY-MM-DD) when a full date is clearly stated; otherwise set the date to null.
5. For numeric fields (budget, total, qty, price, experience_years, rating), output plain JSON numbers without currency symbols or commas (e.g., 45000 or 12.5). If not stated, use null.
6. For Product Review sentiment, use only one of: "positive", "negative", "neutral", "mixed", or null if unclear.
7. Keep array items factual and grounded directly in the text.
"""


@dataclass
class ExtractionResult:
    status: str  # "valid" | "fixed" | "error"
    data: Optional[Dict[str, Any]] = None
    json_str: str = ""
    raw_output: str = ""
    provider: str = ""
    model: str = ""
    elapsed_ms: int = 0
    attempts: int = 0
    repairs: List[str] = field(default_factory=list)
    error: Optional[str] = None
    field_count: int = 0
    populated_count: int = 0
    null_count: int = 0


# ---------------------------------------------------------------------------
# Provider Discovery & LLM Callers
# ---------------------------------------------------------------------------


def get_available_providers(
    gemini_key: Optional[str] = None,
    groq_key: Optional[str] = None,
) -> Dict[str, bool]:
    """Check which API providers currently have credentials available."""
    g_key = (gemini_key or os.getenv("GEMINI_API_KEY") or "").strip()
    q_key = (groq_key or os.getenv("GROQ_API_KEY") or "").strip()
    return {
        "gemini": bool(g_key and not g_key.startswith("your_")),
        "groq": bool(q_key and not q_key.startswith("your_")),
    }


def resolve_provider(
    preferred: str = "auto",
    gemini_key: Optional[str] = None,
    groq_key: Optional[str] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """Return (provider_name, api_key) for the chosen or auto-detected provider."""
    g_key = (gemini_key or os.getenv("GEMINI_API_KEY") or "").strip()
    q_key = (groq_key or os.getenv("GROQ_API_KEY") or "").strip()
    has_g = bool(g_key and not g_key.startswith("your_"))
    has_q = bool(q_key and not q_key.startswith("your_"))

    pref = preferred.strip().lower()
    if pref == "gemini":
        return ("gemini", g_key) if has_g else (None, None)
    if pref == "groq":
        return ("groq", q_key) if has_q else (None, None)
    if has_g:
        return ("gemini", g_key)
    if has_q:
        return ("groq", q_key)
    return (None, None)


def _call_gemini(prompt: str, api_key: str, model: str) -> str:
    """Invoke Google Gemini via the google-genai SDK."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.0,
            response_mime_type="application/json",
        ),
    )
    return (response.text or "").strip()


def _call_groq(prompt: str, api_key: str, model: str) -> str:
    """Invoke Groq LLM via the groq SDK."""
    from groq import Groq

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model=model,
        temperature=0.0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )
    return (completion.choices[0].message.content or "").strip()


# ---------------------------------------------------------------------------
# JSON Repair Helpers
# ---------------------------------------------------------------------------


def _strip_code_fences(text: str) -> Tuple[str, bool]:
    """Remove ```json ... ``` wrappers if present."""
    stripped = text.strip()
    match = re.match(r"^```(?:json|JSON)?\s*([\s\S]*?)\s*```$", stripped)
    if match:
        return match.group(1).strip(), True
    if "```" in stripped:
        cleaned = re.sub(r"```(?:json|JSON)?", "", stripped).replace("```", "").strip()
        return cleaned, True
    return stripped, False


def _extract_json_object(text: str) -> Tuple[str, bool]:
    """Extract the first balanced {...} JSON object from surrounding prose."""
    start = text.find("{")
    if start == -1:
        return text, False
    depth = 0
    in_string = False
    escape = False
    end = -1
    for i in range(start, len(text)):
        ch = text[i]
        if escape:
            escape = False
            continue
        if ch == "\\":
            escape = True
            continue
        if ch == '"':
            in_string = not in_string
            continue
        if not in_string:
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
    if end != -1:
        candidate = text[start : end + 1]
        return candidate, (start > 0 or end < len(text) - 1)
    return text[start:], True


def repair_json_text(raw: str) -> Tuple[str, List[str]]:
    """Apply safe, deterministic repairs to malformed JSON text."""
    repairs: List[str] = []
    text, fenced = _strip_code_fences(raw)
    if fenced:
        repairs.append("Removed markdown code fences")

    # Normalize smart quotes
    smart_fixed = (
        text.replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2018", "'")
        .replace("\u2019", "'")
    )
    if smart_fixed != text:
        text = smart_fixed
        repairs.append("Normalized smart quotes")

    # Extract outer JSON object if extra prose surrounds it
    extracted, had_prose = _extract_json_object(text)
    if had_prose:
        text = extracted
        repairs.append("Isolated JSON object from surrounding text")

    # Strip single-line // comments outside strings
    no_comments = re.sub(r"(?m)^\s*//.*$", "", text)
    if no_comments != text:
        text = no_comments
        repairs.append("Removed inline comments")

    # Remove trailing commas before } or ]
    no_trailing = re.sub(r",\s*([}\]])", r"\1", text)
    if no_trailing != text:
        text = no_trailing
        repairs.append("Removed trailing commas")

    # Close unbalanced brackets/braces at end if truncated
    open_braces = text.count("{") - text.count("}")
    open_brackets = text.count("[") - text.count("]")
    if open_brackets > 0:
        text += "]" * open_brackets
        repairs.append(f"Closed {open_brackets} unclosed array bracket(s)")
    if open_braces > 0:
        text += "}" * open_braces
        repairs.append(f"Closed {open_braces} unclosed object brace(s)")

    return text.strip(), repairs


def validate_json_against_model(
    raw_text: str,
    model_cls: Type[BaseModel],
) -> Tuple[Optional[Dict[str, Any]], bool, List[str], Optional[str]]:
    """Parse and validate JSON text against a Pydantic model.

    Returns: (validated_dict_or_None, was_repaired_locally, repair_notes, error_message)
    """
    # Fast path: strict parse + validate with zero modifications
    try:
        parsed = json.loads(raw_text)
        validated = model_cls.model_validate(parsed)
        return validated.model_dump(mode="json"), False, [], None
    except (json.JSONDecodeError, ValidationError):
        pass

    # Repair path: apply safe deterministic JSON fixes then validate
    repaired_text, repair_notes = repair_json_text(raw_text)
    try:
        parsed = json.loads(repaired_text)
        validated = model_cls.model_validate(parsed)
        return validated.model_dump(mode="json"), True, repair_notes or ["Normalized JSON structure"], None
    except json.JSONDecodeError as exc:
        return None, True, repair_notes, f"Invalid JSON syntax: {exc}"
    except ValidationError as exc:
        issues = "; ".join(
            f"{'.'.join(str(p) for p in err['loc'])}: {err['msg']}"
            for err in exc.errors()
        )
        return None, True, repair_notes, f"Schema validation error: {issues}"


def _count_fields(data: Dict[str, Any]) -> Tuple[int, int, int]:
    """Return (total_fields, populated_count, null_count) for top-level keys."""
    total = len(data)
    nulls = 0
    for val in data.values():
        if val is None:
            nulls += 1
        elif isinstance(val, list) and len(val) == 0:
            nulls += 1
    return total, total - nulls, nulls


# ---------------------------------------------------------------------------
# Prompt Builders
# ---------------------------------------------------------------------------


def build_extraction_prompt(text: str, model_cls: Type[BaseModel]) -> str:
    schema_str = get_schema_json(model_cls)
    skeleton_str = get_schema_template_example(model_cls)
    return f"""Extract structured JSON from the input text below so it strictly conforms to this JSON Schema.

TARGET JSON SCHEMA:
{schema_str}

SKELETON (fill only values explicitly present; keep missing fields null or []):
{skeleton_str}

INPUT TEXT:
\"\"\"
{text.strip()}
\"\"\"

Return ONLY the raw JSON object."""


def build_repair_prompt(
    text: str,
    model_cls: Type[BaseModel],
    broken_output: str,
    error_message: str,
) -> str:
    schema_str = get_schema_json(model_cls)
    return f"""Your previous JSON output failed validation. Fix it and return ONLY a valid JSON object matching the schema.

ERROR:
{error_message}

PREVIOUS OUTPUT:
{broken_output}

TARGET JSON SCHEMA:
{schema_str}

ORIGINAL INPUT TEXT (never hallucinate missing values; use null if absent):
\"\"\"
{text.strip()}
\"\"\"

Return ONLY the corrected raw JSON object."""


# ---------------------------------------------------------------------------
# Main Extraction Entrypoint
# ---------------------------------------------------------------------------


def extract_structured_data(
    text: str,
    model_cls: Type[BaseModel],
    provider: str = "auto",
    model: Optional[str] = None,
    gemini_key: Optional[str] = None,
    groq_key: Optional[str] = None,
    max_retries: int = 1,
    llm_caller: Optional[Callable[[str], str]] = None,
) -> ExtractionResult:
    """Extract, validate, repair, and (if needed) retry structured JSON extraction."""
    start_ts = time.perf_counter()

    if not text or not text.strip():
        return ExtractionResult(
            status="error",
            error="Please paste some unstructured text before extracting.",
        )

    if llm_caller is None:
        resolved_provider, api_key = resolve_provider(provider, gemini_key, groq_key)
        if not resolved_provider or not api_key:
            return ExtractionResult(
                status="error",
                error=(
                    "No API key detected. Add GEMINI_API_KEY or GROQ_API_KEY to your .env file "
                    "(or enter one in Settings) to run live extraction."
                ),
            )
        selected_model = model or (
            DEFAULT_GEMINI_MODEL if resolved_provider == "gemini" else DEFAULT_GROQ_MODEL
        )

        def _invoke(prompt: str) -> str:
            if resolved_provider == "gemini":
                return _call_gemini(prompt, api_key, selected_model)
            return _call_groq(prompt, api_key, selected_model)

        caller = _invoke
    else:
        resolved_provider = provider if provider != "auto" else "mock"
        selected_model = model or "custom-caller"
        caller = llm_caller

    attempts = 0
    repairs: List[str] = []
    last_raw = ""
    last_error = ""

    prompt = build_extraction_prompt(text, model_cls)

    for attempt_idx in range(max_retries + 1):
        attempts += 1
        try:
            last_raw = caller(prompt)
        except Exception as exc:
            elapsed = int((time.perf_counter() - start_ts) * 1000)
            return ExtractionResult(
                status="error",
                provider=resolved_provider,
                model=selected_model,
                elapsed_ms=elapsed,
                attempts=attempts,
                error=f"API request failed ({resolved_provider}): {exc}",
            )

        data, was_repaired, notes, err = validate_json_against_model(last_raw, model_cls)
        if data is not None:
            elapsed = int((time.perf_counter() - start_ts) * 1000)
            all_repairs = repairs + notes
            status = "fixed" if (was_repaired or attempt_idx > 0) else "valid"
            total_f, pop_f, null_f = _count_fields(data)
            return ExtractionResult(
                status=status,
                data=data,
                json_str=json.dumps(data, indent=2, ensure_ascii=False),
                raw_output=last_raw,
                provider=resolved_provider,
                model=selected_model,
                elapsed_ms=elapsed,
                attempts=attempts,
                repairs=all_repairs,
                field_count=total_f,
                populated_count=pop_f,
                null_count=null_f,
            )

        last_error = err or "Unknown validation failure"
        if notes:
            repairs.extend(notes)
        if attempt_idx < max_retries:
            repairs.append(f"Attempt {attempt_idx + 1} failed ({last_error}); retried with repair prompt")
            prompt = build_repair_prompt(text, model_cls, last_raw, last_error)

    elapsed = int((time.perf_counter() - start_ts) * 1000)
    return ExtractionResult(
        status="error",
        raw_output=last_raw,
        provider=resolved_provider,
        model=selected_model,
        elapsed_ms=elapsed,
        attempts=attempts,
        repairs=repairs,
        error=f"Could not produce valid JSON after {attempts} attempt(s): {last_error}",
    )
