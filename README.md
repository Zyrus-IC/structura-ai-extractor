# Structura — AI Structured Output Extractor

A sleek, light-glassmorphism **Streamlit** application built for **UpStartInterns Task 02**.  
Paste any unstructured text (meeting notes, resume, invoice, job posting, product review, or email), choose a template or define your own schema, and extract clean, **Pydantic-validated JSON** with automatic repair and retry.

---

## Screenshots

| Bento Dashboard & Validated JSON Output | Download & Active Pydantic JSON Schema |
| :---: | :---: |
| ![Structura Dashboard](docs/screenshot-dashboard.jpg) | ![Structura Active Pydantic JSON Schema](docs/screenshot-schema.jpg) |

---

## Features

- **6 Built-in Schema Templates**
  - **Meeting Notes** → `date`, `topic`, `attendees[]`, `budget`, `action_items[{owner, task, due_date}]`
  - **Resume** → `name`, `email`, `phone`, `skills[]`, `experience_years`, `education`
  - **Invoice** → `vendor`, `invoice_number`, `date`, `items[{name, qty, price}]`, `total`
  - **Job Posting** → `title`, `company`, `location`, `salary`, `skills[]`, `experience`
  - **Product Review** → `product`, `rating`, `pros[]`, `cons[]`, `sentiment`
  - **Custom Schema** → Interactive builder supporting `string`, `number`, `integer`, `boolean`, and `list[string]`
- **Anti-Hallucination Extraction**: Prompting + Pydantic v2 models enforce `null` (or `[]`) for missing fields instead of inventing values, ISO `YYYY-MM-DD` dates, and clean numeric fields.
- **Self-Healing JSON Pipeline**:
  1. Direct JSON parse & Pydantic validation → **Valid JSON** (green badge + CSS confetti-check animation).
  2. Deterministic local repair (code-fence stripping, smart quote normalization, prose extraction, comment removal, trailing commas, unclosed braces/brackets) → **Fixed & Validated** (amber badge).
  3. Automatic LLM repair retry with the exact syntax/schema error message if local repair isn't enough.
- **Dual Provider Support**: Works with **Google Gemini** (`google-genai`) and/or **Groq** (`groq`), with automatic fallback and in-app provider/model settings.
- **Developer-Friendly Output**: Pastel syntax-highlighted JSON viewer, one-click **Copy JSON** button, **Download `.json`** button, extraction metrics (`Filled`, `Null/Empty`, `Attempt(s)`, `Latency`), and expandable repair/schema logs.
- **Trendy Pastel Glassmorphism UI**: Soft peach/lavender/mint mesh background, floating ambient blobs, frosted `24px` bento cards, animated gradient title, hover lift micro-interactions, loading shimmer, and custom scrollbar.

---

## Architecture

```mermaid
flowchart LR
    A["Unstructured Text\n(Paste or Quick Sample)"] --> B["Template / Custom\nPydantic Schema"]
    B --> C["Prompt Builder\n(Strict Anti-Hallucination Rules)"]
    C --> D["LLM Provider\n(Gemini / Groq)"]
    D --> E{"JSON Parse &\nPydantic Validate"}
    E -- "Clean" --> F["Status: Valid JSON\n(Green Badge)"]
    E -- "Fixable Syntax" --> G["Deterministic Local Repair\n(Fences, Commas, Quotes)"]
    G -- "Passes" --> H["Status: Fixed & Validated\n(Amber Badge)"]
    G -- "Still Invalid" --> I["LLM Repair Retry\n(With Validation Error)"]
    I -- "Passes" --> H
    I -- "Fails" --> J["Error State + Raw Log"]
    F --> K["Syntax-Highlighted Viewer\nCopy + Download .json"]
    H --> K
```

---

## Project Structure

```text
structured output/
├── app.py                # Streamlit UI (3-column bento glassmorphism layout)
├── extractor.py          # Gemini/Groq client, JSON repair, retry & Pydantic validation
├── schemas.py            # Built-in Pydantic v2 models + dynamic custom schema builder
├── samples.py            # Rich and sparse test samples for all 6 templates
├── styles.py             # Pastel glassmorphism CSS + syntax-highlighted JSON component
├── tests/
│   └── test_extractor.py # Unit tests for schemas, repair, retry & anti-hallucination
├── .env.example          # Environment variable template
├── .gitignore            # Protects .env and build artifacts
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

---

## Quick Start

### 1. Clone & install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API key(s)

Copy `.env.example` to `.env`:

```bash
# Windows (PowerShell)
Copy-Item .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and add **at least one** API key:

- **Google Gemini** (recommended): Create a key at <https://aistudio.google.com/app/apikey>
  ```env
  GEMINI_API_KEY=your_actual_gemini_key
  ```
- **Groq** (fast Llama fallback): Create a key at <https://console.groq.com/keys>
  ```env
  GROQ_API_KEY=your_actual_groq_key
  ```

> You can also enter a temporary session-only API key inside the **AI Provider & Model Settings** drawer in the app (never saved to disk).

### 3. Run the app

```bash
streamlit run app.py
```

---

## Testing

Run the automated unit tests (no API key required — uses mocked LLM responses):

```bash
python -m unittest discover -s tests -v
```

Tests verify:
- Meeting Notes schema validation (ISO dates, numeric budget, `null` for missing due date).
- Resume `skills[]` extraction & comma-string coercion.
- All remaining templates (`Invoice`, `JobPosting`, `ProductReview`) and dynamic `Custom Schema`.
- Local JSON repair (markdown fences, surrounding prose, smart quotes, trailing commas, unclosed braces).
- Automatic retry when an LLM first returns invalid JSON and then returns valid JSON.
- Anti-hallucination behavior for sparse/missing fields (`null` instead of invented values).

---

## Tech Stack

- **Python 3.10+**
- **Streamlit** — Interactive web UI
- **Pydantic v2** — Strict schema definition & runtime validation
- **Google GenAI SDK (`google-genai`)** — Gemini structured JSON extraction
- **Groq SDK (`groq`)** — Fast Llama JSON-mode fallback
- **python-dotenv** — Secure `.env` key loading
