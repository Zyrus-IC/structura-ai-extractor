"""Unit tests for Structura schemas, JSON repair, retry flow, and validation."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extractor import extract_structured_data, repair_json_text, validate_json_against_model
from samples import SAMPLE_TEXTS, SPARSE_SAMPLE_TEXT
from schemas import (
    Invoice,
    JobPosting,
    MeetingNotes,
    ProductReview,
    Resume,
    build_custom_model,
    sanitize_field_name,
)


class TestSchemas(unittest.TestCase):
    def test_meeting_notes_iso_date_budget_and_null_due_date(self) -> None:
        payload = json.dumps(
            {
                "date": "2026-03-14",
                "topic": "Product Launch Sync",
                "attendees": ["Priya Nair", "Daniel Kim", "Ananya Sharma", "Marcus Chen"],
                "budget": 45000,
                "action_items": [
                    {"owner": "Daniel Kim", "task": "Finalize preview video", "due_date": "2026-03-20"},
                    {"owner": "Marcus Chen", "task": "Investigate push latency", "due_date": None},
                ],
            }
        )
        res = extract_structured_data(
            text=SAMPLE_TEXTS["meeting_notes"],
            model_cls=MeetingNotes,
            llm_caller=lambda _p: payload,
        )
        self.assertEqual(res.status, "valid")
        self.assertEqual(res.data["date"], "2026-03-14")
        self.assertIsInstance(res.data["budget"], (int, float))
        self.assertEqual(res.data["budget"], 45000.0)
        self.assertIsNone(res.data["action_items"][1]["due_date"])

    def test_resume_skills_array_extracted(self) -> None:
        payload = json.dumps(
            {
                "name": "Arjun Mehta",
                "email": "arjun.mehta.dev@gmail.com",
                "phone": "+91-98765-43210",
                "skills": ["Python", "FastAPI", "Streamlit", "Pydantic"],
                "experience_years": 4.5,
                "education": "B.Tech in Computer Science and Engineering, VIT Vellore",
            }
        )
        res = extract_structured_data(
            text=SAMPLE_TEXTS["resume"],
            model_cls=Resume,
            llm_caller=lambda _p: payload,
        )
        self.assertEqual(res.status, "valid")
        self.assertIsInstance(res.data["skills"], list)
        self.assertIn("Python", res.data["skills"])
        self.assertEqual(res.data["experience_years"], 4.5)

    def test_missing_info_returns_null(self) -> None:
        sparse_json = json.dumps(
            {
                "date": None,
                "topic": "Updating slides",
                "attendees": ["Sam"],
                "budget": None,
                "action_items": [],
            }
        )
        res = extract_structured_data(
            text=SPARSE_SAMPLE_TEXT["meeting_notes"],
            model_cls=MeetingNotes,
            llm_caller=lambda _p: sparse_json,
        )
        self.assertEqual(res.status, "valid")
        self.assertIsNone(res.data["date"])
        self.assertIsNone(res.data["budget"])
        self.assertEqual(res.null_count, 3)

    def test_invoice_job_review_models(self) -> None:
        inv, repaired, _, err = validate_json_against_model(
            json.dumps(
                {
                    "vendor": "CloudScale",
                    "invoice_number": "INV-2026-0842",
                    "date": "2026-02-28",
                    "items": [{"name": "PostgreSQL Cluster", "qty": 1, "price": 240.0}],
                    "total": 240.0,
                }
            ),
            Invoice,
        )
        self.assertIsNone(err)
        self.assertFalse(repaired)
        self.assertEqual(inv["total"], 240.0)

        job, _, _, err = validate_json_against_model(
            json.dumps(
                {
                    "title": "Junior AI Product Engineer",
                    "company": "Lumina Health Tech",
                    "location": "Hybrid",
                    "salary": "₹10–14 LPA",
                    "skills": "Python, SQL, Pydantic",
                    "experience": "1–3 years",
                }
            ),
            JobPosting,
        )
        self.assertIsNone(err)
        self.assertEqual(job["skills"], ["Python", "SQL", "Pydantic"])

        rev, _, _, err = validate_json_against_model(
            json.dumps(
                {
                    "product": "AeroPods Pro",
                    "rating": 4.5,
                    "pros": ["Great ANC"],
                    "cons": ["Sensitive touch"],
                    "sentiment": "Positive",
                }
            ),
            ProductReview,
        )
        self.assertIsNone(err)
        self.assertEqual(rev["sentiment"], "positive")

    def test_custom_schema_builder(self) -> None:
        self.assertEqual(sanitize_field_name("Due Date!"), "due_date")
        self.assertEqual(sanitize_field_name("1st Owner"), "field_1st_owner")

        CustomModel = build_custom_model(
            [
                {"name": "sender", "type": "string", "description": "Sender name"},
                {"name": "requires_reply", "type": "boolean", "description": "Reply needed"},
                {"name": "priority_score", "type": "integer", "description": "1 to 5"},
                {"name": "tags", "type": "list[string]", "description": "Keywords"},
            ]
        )
        data, _, _, err = validate_json_against_model(
            json.dumps({"sender": "Sarah", "requires_reply": True, "priority_score": 5, "tags": ["figma"]}),
            CustomModel,
        )
        self.assertIsNone(err)
        self.assertTrue(data["requires_reply"])
        self.assertEqual(data["tags"], ["figma"])

    def test_custom_schema_empty_raises(self) -> None:
        with self.assertRaises(ValueError):
            build_custom_model([{"name": "   ", "type": "string"}])


class TestJsonRepairAndRetry(unittest.TestCase):
    def test_local_repair_fences_prose_and_trailing_comma(self) -> None:
        messy = (
            "Here is the extracted result:\n"
            "```json\n"
            "{\n"
            '  "date": "2026-03-14",\n'
            '  "topic": “Launch Sync”,\n'
            '  "attendees": ["Priya",],\n'
            '  "budget": 45000,\n'
            '  "action_items": [],\n'
            "}\n"
            "```\n"
            "Hope this helps!"
        )
        repaired_text, notes = repair_json_text(messy)
        self.assertTrue(len(notes) >= 3)
        parsed = json.loads(repaired_text)
        self.assertEqual(parsed["topic"], "Launch Sync")

        res = extract_structured_data(
            text=SAMPLE_TEXTS["meeting_notes"],
            model_cls=MeetingNotes,
            llm_caller=lambda _p: messy,
        )
        self.assertEqual(res.status, "fixed")
        self.assertEqual(res.attempts, 1)
        self.assertTrue(len(res.repairs) > 0)

    def test_retry_succeeds_after_broken_first_response(self) -> None:
        calls = {"n": 0}

        def flaky_llm(_prompt: str) -> str:
            calls["n"] += 1
            if calls["n"] == 1:
                return "{not valid json at all"
            return json.dumps(
                {
                    "date": "2026-03-14",
                    "topic": "Fixed Sync",
                    "attendees": ["Priya"],
                    "budget": 1000,
                    "action_items": [],
                }
            )

        res = extract_structured_data(
            text=SAMPLE_TEXTS["meeting_notes"],
            model_cls=MeetingNotes,
            llm_caller=flaky_llm,
            max_retries=1,
        )
        self.assertEqual(res.status, "fixed")
        self.assertEqual(res.attempts, 2)
        self.assertEqual(res.data["topic"], "Fixed Sync")
        self.assertTrue(any("retried" in r.lower() for r in res.repairs))

    def test_empty_input_returns_error(self) -> None:
        res = extract_structured_data(text="   ", model_cls=MeetingNotes, llm_caller=lambda _p: "{}")
        self.assertEqual(res.status, "error")

    def test_unrecoverable_json_returns_error(self) -> None:
        res = extract_structured_data(
            text="Some text",
            model_cls=MeetingNotes,
            llm_caller=lambda _p: "no json here",
            max_retries=1,
        )
        self.assertEqual(res.status, "error")
        self.assertEqual(res.attempts, 2)


if __name__ == "__main__":
    unittest.main()
