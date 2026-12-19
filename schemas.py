"""Pydantic schemas and dynamic schema builder for Structura."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Literal, Optional, Type

from pydantic import BaseModel, ConfigDict, Field, create_model, field_validator


# ---------------------------------------------------------------------------
# Built-in Template Models
# ---------------------------------------------------------------------------


class ActionItem(BaseModel):
    model_config = ConfigDict(extra="ignore")

    owner: Optional[str] = Field(default=None, description="Person responsible for the task, or null if unspecified.")
    task: Optional[str] = Field(default=None, description="Clear description of the action item.")
    due_date: Optional[str] = Field(
        default=None,
        description="Due date in ISO 8601 format (YYYY-MM-DD), or null if no due date is stated.",
    )


class MeetingNotes(BaseModel):
    model_config = ConfigDict(extra="ignore")

    date: Optional[str] = Field(
        default=None,
        description="Meeting date in ISO 8601 format (YYYY-MM-DD), or null if missing.",
    )
    topic: Optional[str] = Field(default=None, description="Main meeting topic or title, or null if missing.")
    attendees: List[str] = Field(default_factory=list, description="List of attendee names explicitly mentioned.")
    budget: Optional[float] = Field(
        default=None,
        description="Numeric budget amount without currency symbols, or null if not mentioned.",
    )
    action_items: List[ActionItem] = Field(
        default_factory=list,
        description="List of action items with owner, task, and ISO due_date (null if missing).",
    )

    @field_validator("attendees", mode="before")
    @classmethod
    def _coerce_attendees(cls, v: Any) -> List[str]:
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return [str(x).strip() for x in v if x is not None and str(x).strip()]


class Resume(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: Optional[str] = Field(default=None, description="Candidate full name, or null if missing.")
    email: Optional[str] = Field(default=None, description="Candidate email address, or null if missing.")
    phone: Optional[str] = Field(default=None, description="Candidate phone number, or null if missing.")
    skills: List[str] = Field(default_factory=list, description="List of technical and soft skills explicitly stated.")
    experience_years: Optional[float] = Field(
        default=None,
        description="Total years of experience as a number, or null if not stated.",
    )
    education: Optional[str] = Field(default=None, description="Highest degree / institution summary, or null if missing.")

    @field_validator("skills", mode="before")
    @classmethod
    def _coerce_skills(cls, v: Any) -> List[str]:
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return [str(x).strip() for x in v if x is not None and str(x).strip()]


class InvoiceItem(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: Optional[str] = Field(default=None, description="Line item description or product name.")
    qty: Optional[float] = Field(default=None, description="Numeric quantity, or null if missing.")
    price: Optional[float] = Field(default=None, description="Unit price as a number, or null if missing.")


class Invoice(BaseModel):
    model_config = ConfigDict(extra="ignore")

    vendor: Optional[str] = Field(default=None, description="Vendor or seller name, or null if missing.")
    invoice_number: Optional[str] = Field(default=None, description="Invoice ID or number, or null if missing.")
    date: Optional[str] = Field(
        default=None,
        description="Invoice date in ISO 8601 format (YYYY-MM-DD), or null if missing.",
    )
    items: List[InvoiceItem] = Field(default_factory=list, description="List of billed line items.")
    total: Optional[float] = Field(
        default=None,
        description="Final invoice total as a number without currency symbols, or null if missing.",
    )


class JobPosting(BaseModel):
    model_config = ConfigDict(extra="ignore")

    title: Optional[str] = Field(default=None, description="Job title or role name, or null if missing.")
    company: Optional[str] = Field(default=None, description="Hiring company name, or null if missing.")
    location: Optional[str] = Field(default=None, description="Work location or remote policy, or null if missing.")
    salary: Optional[str] = Field(default=None, description="Salary or compensation range as stated, or null if missing.")
    skills: List[str] = Field(default_factory=list, description="Required or preferred skills mentioned.")
    experience: Optional[str] = Field(default=None, description="Required experience level/years as stated, or null if missing.")

    @field_validator("skills", mode="before")
    @classmethod
    def _coerce_skills(cls, v: Any) -> List[str]:
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return [str(x).strip() for x in v if x is not None and str(x).strip()]


class ProductReview(BaseModel):
    model_config = ConfigDict(extra="ignore")

    product: Optional[str] = Field(default=None, description="Name of the reviewed product, or null if missing.")
    rating: Optional[float] = Field(
        default=None,
        description="Numeric rating (e.g., out of 5), or null if not stated.",
    )
    pros: List[str] = Field(default_factory=list, description="Positive points explicitly mentioned.")
    cons: List[str] = Field(default_factory=list, description="Negative points explicitly mentioned.")
    sentiment: Optional[Literal["positive", "negative", "neutral", "mixed"]] = Field(
        default=None,
        description="Overall sentiment: 'positive', 'negative', 'neutral', or 'mixed', or null if unclear.",
    )

    @field_validator("pros", "cons", mode="before")
    @classmethod
    def _coerce_str_list(cls, v: Any) -> List[str]:
        if v is None:
            return []
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return [str(x).strip() for x in v if x is not None and str(x).strip()]

    @field_validator("sentiment", mode="before")
    @classmethod
    def _normalize_sentiment(cls, v: Any) -> Optional[str]:
        if v is None:
            return None
        s = str(v).strip().lower()
        if s in {"positive", "negative", "neutral", "mixed"}:
            return s
        return None


# ---------------------------------------------------------------------------
# Template Registry
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TemplateSpec:
    key: str
    label: str
    icon: str
    tagline: str
    accent: str
    fields_preview: List[str]
    model: Optional[Type[BaseModel]] = None


TEMPLATES: Dict[str, TemplateSpec] = {
    "meeting_notes": TemplateSpec(
        key="meeting_notes",
        label="Meeting Notes",
        icon="🗓️",
        tagline="Dates, attendees, budget & action items",
        accent="#f4978e",
        fields_preview=["date", "topic", "attendees[]", "budget", "action_items[]"],
        model=MeetingNotes,
    ),
    "resume": TemplateSpec(
        key="resume",
        label="Resume",
        icon="🧑‍💻",
        tagline="Contact info, skills, experience & education",
        accent="#a78bfa",
        fields_preview=["name", "email", "phone", "skills[]", "experience_years", "education"],
        model=Resume,
    ),
    "invoice": TemplateSpec(
        key="invoice",
        label="Invoice",
        icon="🧾",
        tagline="Vendor, invoice #, line items & total",
        accent="#34d399",
        fields_preview=["vendor", "invoice_number", "date", "items[]", "total"],
        model=Invoice,
    ),
    "job_posting": TemplateSpec(
        key="job_posting",
        label="Job Posting",
        icon="💼",
        tagline="Role, company, salary & required skills",
        accent="#60a5fa",
        fields_preview=["title", "company", "location", "salary", "skills[]", "experience"],
        model=JobPosting,
    ),
    "product_review": TemplateSpec(
        key="product_review",
        label="Product Review",
        icon="⭐",
        tagline="Rating, pros, cons & sentiment analysis",
        accent="#fbbf24",
        fields_preview=["product", "rating", "pros[]", "cons[]", "sentiment"],
        model=ProductReview,
    ),
    "custom": TemplateSpec(
        key="custom",
        label="Custom Schema",
        icon="🧩",
        tagline="Define your own JSON fields & types",
        accent="#f472b6",
        fields_preview=["your custom fields..."],
        model=None,
    ),
}


# ---------------------------------------------------------------------------
# Dynamic Custom Schema Builder
# ---------------------------------------------------------------------------

CUSTOM_TYPE_MAP: Dict[str, Any] = {
    "string": (Optional[str], None),
    "number": (Optional[float], None),
    "integer": (Optional[int], None),
    "boolean": (Optional[bool], None),
    "list[string]": (List[str], list),
}

CUSTOM_TYPE_LABELS: Dict[str, str] = {
    "string": "Text (string)",
    "number": "Number (float)",
    "integer": "Integer (int)",
    "boolean": "Boolean (true/false)",
    "list[string]": "List of strings",
}


def sanitize_field_name(name: str) -> str:
    """Convert an arbitrary label into a safe snake_case JSON key."""
    cleaned = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip().lower()).strip("_")
    if not cleaned:
        return ""
    if cleaned[0].isdigit():
        cleaned = f"field_{cleaned}"
    return cleaned


def build_custom_model(fields_spec: List[Dict[str, str]]) -> Type[BaseModel]:
    """Build a Pydantic model dynamically from user-defined field specs.

    Each item in ``fields_spec`` should have keys:
    ``name`` (str), ``type`` (one of CUSTOM_TYPE_MAP), and optional ``description`` (str).
    """
    model_fields: Dict[str, Any] = {}
    for spec in fields_spec:
        raw_name = str(spec.get("name", "")).strip()
        key = sanitize_field_name(raw_name)
        if not key:
            continue
        field_type = str(spec.get("type", "string")).strip().lower()
        py_type, default_factory = CUSTOM_TYPE_MAP.get(field_type, (Optional[str], None))
        description = str(spec.get("description", "")).strip() or f"Extracted value for {key}, or null if missing."

        if default_factory is not None:
            model_fields[key] = (py_type, Field(default_factory=default_factory, description=description))
        else:
            model_fields[key] = (py_type, Field(default=None, description=description))

    if not model_fields:
        raise ValueError("Add at least one valid field name to build a custom schema.")

    return create_model("CustomExtractedData", __config__=ConfigDict(extra="ignore"), **model_fields)


def get_schema_json(model: Type[BaseModel]) -> str:
    """Return a compact, clean JSON Schema string for LLM prompting."""
    schema = model.model_json_schema()
    return json.dumps(schema, indent=2)


def get_schema_template_example(model: Type[BaseModel]) -> str:
    """Return a readable skeleton JSON showing every expected field."""
    props = model.model_json_schema().get("properties", {})
    skeleton: Dict[str, Any] = {}
    for key, info in props.items():
        if info.get("type") == "array":
            skeleton[key] = []
        else:
            skeleton[key] = None
    return json.dumps(skeleton, indent=2)
