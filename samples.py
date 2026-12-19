"""Realistic sample texts for each Structura template."""

from __future__ import annotations

from typing import Dict, List

DEFAULT_CUSTOM_FIELDS: List[Dict[str, str]] = [
    {"name": "sender", "type": "string", "description": "Person who sent the email"},
    {"name": "subject", "type": "string", "description": "Email subject or main topic"},
    {"name": "urgency", "type": "string", "description": "low, medium, or high based on tone"},
    {"name": "deadline", "type": "string", "description": "ISO date (YYYY-MM-DD) if mentioned, else null"},
    {"name": "key_requests", "type": "list[string]", "description": "Specific asks or tasks requested"},
    {"name": "requires_reply", "type": "boolean", "description": "Whether a response is requested"},
]

SAMPLE_TEXTS: Dict[str, str] = {
    "meeting_notes": """Product Launch Sync — Q2 Mobile App v3.0
Date: March 14, 2026
Attendees: Priya Nair, Daniel Kim, Ananya Sharma, Marcus Chen

Summary:
We reviewed readiness for the v3.0 mobile launch. Marketing confirmed the approved campaign budget is $45,000 for paid social and creator partnerships. Design sign-off is complete for onboarding screens.

Action Items:
- Daniel Kim will finalize the App Store preview video by March 20, 2026.
- Priya Nair needs to share the updated analytics dashboard link with leadership by 2026-03-18.
- Marcus Chen to investigate push notification latency on Android devices (no deadline set yet).
- Ananya Sharma will send the influencer brief before March 22, 2026.
""",
    "resume": """ARJUN MEHTA
Email: arjun.mehta.dev@gmail.com | Phone: +91-98765-43210
Bengaluru, India

Professional Summary
Full-stack AI engineer with 4.5 years of experience building production LLM applications, scalable REST APIs, and interactive React dashboards.

Technical Skills
Python, FastAPI, Streamlit, React, TypeScript, PostgreSQL, Docker, AWS, LangChain, Pydantic, Git, Redis

Experience
Senior Software Engineer — NovaLabs (2023–Present)
- Built document parsing pipelines reducing manual review time by 62%.
- Led migration to Pydantic v2 structured extraction services handling 120k daily requests.

Software Engineer — PixelCraft Systems (2021–2023)
- Developed customer analytics portals using React and FastAPI.

Education
B.Tech in Computer Science and Engineering, VIT Vellore (2017–2021)
""",
    "invoice": """TAX INVOICE
CloudScale Infrastructure Pvt. Ltd.
Invoice No: INV-2026-0842
Invoice Date: February 28, 2026
Billed To: UpStartInterns Studio

Line Items:
1. Managed PostgreSQL Cluster (Standard-4) | Qty: 1 | Unit Price: $240.00
2. GPU Inference Hours (L4 Node) | Qty: 18 | Unit Price: $12.50
3. Object Storage Bandwidth (TB) | Qty: 3 | Unit Price: $15.00

Subtotal: $510.00
Total Due: $510.00
Payment Terms: Net 15
""",
    "job_posting": """We're Hiring: Junior AI Product Engineer
Company: Lumina Health Tech
Location: Hybrid — Chennai / Remote (India)
Compensation: ₹10–14 LPA + equity options

About the Role:
Join our applied AI squad to build clinical summarization tools and reliable structured extraction APIs.

Requirements:
- 1–3 years of hands-on software engineering experience (strong internship portfolios welcome).
- Solid proficiency in Python, REST APIs, SQL, Prompt Engineering, Pydantic, and Git.
- Bonus: familiarity with Streamlit, Docker, and evaluation frameworks.
""",
    "product_review": """Review for: AeroPods Pro Wireless Earbuds
Rating: 4.5 / 5 stars

I've been using these daily on my commute for three weeks. The active noise cancellation is shockingly good for the price, battery easily lasts me a full workweek with the case, and the matte lavender finish looks super sleek. Call quality indoors is crystal clear too.

My only complaints are that the touch controls are a bit too sensitive when adjusting the fit, and multipoint switching between my laptop and phone occasionally takes 3–4 seconds. Still, easily the best mid-range earbuds I've owned this year!
""",
    "custom": """From: Sarah Jenkins <sarah@brightbridge.co>
Subject: Urgent: Final Figma sign-off needed for client demo

Hi team,

The client preview moved up slightly, so this is high priority. Could you please review the updated landing page mockups, confirm the pricing table numbers, and fix the mobile header spacing by 2026-03-25?

Please reply by end of day today to confirm you're on track.

Thanks,
Sarah
""",
}

SPARSE_SAMPLE_TEXT: Dict[str, str] = {
    "meeting_notes": "Quick hall chat with Sam about updating the slides later.",
    "resume": "Interested in software roles. Strong communicator and team player.",
    "invoice": "Receipt for coffee supplies from corner store. Paid in cash.",
    "job_posting": "Looking for a motivated developer to join our growing startup soon.",
    "product_review": "Bought the lamp yesterday. Haven't unboxed it yet.",
    "custom": "Just following up on our conversation from earlier.",
}
