"""Structura — AI Structured Output Extractor (UpStartInterns Task 02)."""

from __future__ import annotations

import copy
from datetime import datetime
from typing import Any, Dict, List

import streamlit as st
import streamlit.components.v1 as components

from extractor import (
    DEFAULT_GEMINI_MODEL,
    DEFAULT_GROQ_MODEL,
    ExtractionResult,
    extract_structured_data,
    get_available_providers,
    resolve_provider,
)
from samples import DEFAULT_CUSTOM_FIELDS, SAMPLE_TEXTS, SPARSE_SAMPLE_TEXT
from schemas import (
    CUSTOM_TYPE_LABELS,
    TEMPLATES,
    build_custom_model,
    get_schema_json,
    sanitize_field_name,
)
from styles import THEME_CSS, build_json_viewer_html, shimmer_skeleton_html

# ---------------------------------------------------------------------------
# Page Setup & Theme Injection
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Structura — AI Structured Output Extractor",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(THEME_CSS, unsafe_allow_html=True)
st.markdown(
    """
    <div class="structura-blobs" aria-hidden="true">
      <div class="structura-blob blob-1"></div>
      <div class="structura-blob blob-2"></div>
      <div class="structura-blob blob-3"></div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------------------


def _init_state() -> None:
    defaults: Dict[str, Any] = {
        "selected_template": "meeting_notes",
        "input_text": SAMPLE_TEXTS["meeting_notes"],
        "custom_fields": copy.deepcopy(DEFAULT_CUSTOM_FIELDS),
        "result": None,
        "provider_pref": "auto",
        "gemini_model": DEFAULT_GEMINI_MODEL,
        "groq_model": DEFAULT_GROQ_MODEL,
        "session_gemini_key": "",
        "session_groq_key": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


_init_state()


def _select_template(template_key: str) -> None:
    if st.session_state.selected_template != template_key:
        st.session_state.selected_template = template_key
        st.session_state.input_text = SAMPLE_TEXTS.get(template_key, "")
        st.session_state.result = None


def _get_active_model():
    tpl_key = st.session_state.selected_template
    if tpl_key == "custom":
        return build_custom_model(st.session_state.custom_fields)
    return TEMPLATES[tpl_key].model


# ---------------------------------------------------------------------------
# Provider Status & Top Hero Header
# ---------------------------------------------------------------------------

g_key_override = st.session_state.session_gemini_key.strip() or None
q_key_override = st.session_state.session_groq_key.strip() or None
avail = get_available_providers(g_key_override, q_key_override)
active_provider, _ = resolve_provider(
    st.session_state.provider_pref, g_key_override, q_key_override
)

gemini_dot = "dot-green" if avail["gemini"] else "dot-gray"
groq_dot = "dot-green" if avail["groq"] else "dot-gray"
active_label = (
    f"Active: {active_provider.title()}" if active_provider else "API Key Required"
)

st.markdown(
    f"""
    <div class="hero-glass">
      <div class="brand-row">
        <div class="brand-mark">✦</div>
        <div>
          <h1 class="hero-title">Structura</h1>
          <p class="hero-subtitle">AI Structured Output Extractor · Unstructured text → Validated, clean JSON</p>
        </div>
      </div>
      <div class="status-pills">
        <span class="pill"><span class="pill-dot {gemini_dot}"></span>Gemini</span>
        <span class="pill"><span class="pill-dot {groq_dot}"></span>Groq</span>
        <span class="pill"><span class="pill-dot dot-purple"></span>{active_label}</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Subtle collapsible settings bar for provider / model / optional runtime keys
with st.expander("⚙️ AI Provider & Model Settings", expanded=not active_provider):
    sc1, sc2, sc3, sc4 = st.columns([1.1, 1.3, 1.3, 1.3])
    with sc1:
        st.selectbox(
            "Provider",
            options=["auto", "gemini", "groq"],
            format_func=lambda x: {"auto": "Auto (Gemini → Groq)", "gemini": "Google Gemini", "groq": "Groq"}[x],
            key="provider_pref",
        )
    with sc2:
        st.text_input("Gemini Model", key="gemini_model", placeholder=DEFAULT_GEMINI_MODEL)
    with sc3:
        st.text_input("Groq Model", key="groq_model", placeholder=DEFAULT_GROQ_MODEL)
    with sc4:
        st.caption(
            "Keys load automatically from `.env` (`GEMINI_API_KEY` / `GROQ_API_KEY`). "
            "You can also paste a temporary session key below (never saved to disk)."
        )
    if not avail["gemini"] or not avail["groq"]:
        kc1, kc2 = st.columns(2)
        with kc1:
            if not avail["gemini"]:
                st.text_input("Session GEMINI_API_KEY (optional)", type="password", key="session_gemini_key")
        with kc2:
            if not avail["groq"]:
                st.text_input("Session GROQ_API_KEY (optional)", type="password", key="session_groq_key")


# ---------------------------------------------------------------------------
# 3-Column Bento Grid Layout
# ---------------------------------------------------------------------------

col_left, col_mid, col_right = st.columns([1.05, 1.55, 1.45], gap="medium")

# ============================= LEFT PANEL ==================================
with col_left:
    with st.container(border=True):
        st.markdown('<div class="panel-kicker">Step 01 · Choose Schema</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-heading">Templates</div>', unsafe_allow_html=True)

        for key, spec in TEMPLATES.items():
            is_active = st.session_state.selected_template == key
            prefix = "✦ " if is_active else ""
            btn_label = f"{prefix}{spec.icon}  {spec.label}"
            if st.button(
                btn_label,
                key=f"tpl_{key}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                _select_template(key)
                st.rerun()
            if is_active:
                st.markdown(
                    f"""
                    <div class="active-template-card">
                      <div style="font-size:0.78rem; color:#5d5873; margin-bottom:0.35rem;">{spec.tagline}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
        st.markdown('<div class="panel-kicker">Quick Samples</div>', unsafe_allow_html=True)

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Load Sample", key="load_rich_sample", use_container_width=True):
                st.session_state.input_text = SAMPLE_TEXTS[st.session_state.selected_template]
                st.session_state.result = None
                st.rerun()
        with b2:
            if st.button("Sparse Test", key="load_sparse_sample", use_container_width=True):
                st.session_state.input_text = SPARSE_SAMPLE_TEXT[st.session_state.selected_template]
                st.session_state.result = None
                st.rerun()

# ============================= CENTRE PANEL ================================
with col_mid:
    with st.container(border=True):
        active_spec = TEMPLATES[st.session_state.selected_template]
        st.markdown('<div class="panel-kicker">Step 02 · Unstructured Input</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="panel-heading">{active_spec.icon} {active_spec.label}</div>',
            unsafe_allow_html=True,
        )

        # Render field chips for built-in or custom schema
        if st.session_state.selected_template == "custom":
            chip_list = [
                f"{sanitize_field_name(f['name'])}"
                + ("[]" if f.get("type") == "list[string]" else "")
                for f in st.session_state.custom_fields
                if sanitize_field_name(f.get("name", ""))
            ]
        else:
            chip_list = active_spec.fields_preview

        chips_html = "".join(f'<span class="field-chip">{c}</span>' for c in chip_list)
        st.markdown(f"<div style='margin-bottom:0.65rem;'>{chips_html}</div>", unsafe_allow_html=True)

        # Custom schema interactive field builder
        if st.session_state.selected_template == "custom":
            with st.expander("🧩 Edit Custom Schema Fields", expanded=True):
                to_remove: int | None = None
                for idx, field_def in enumerate(st.session_state.custom_fields):
                    fc1, fc2, fc3, fc4 = st.columns([1.2, 1.0, 1.6, 0.35])
                    with fc1:
                        field_def["name"] = st.text_input(
                            "Field",
                            value=field_def["name"],
                            key=f"cf_name_{idx}",
                            label_visibility="collapsed",
                            placeholder="field_name",
                        )
                    with fc2:
                        type_keys = list(CUSTOM_TYPE_LABELS.keys())
                        cur_idx = type_keys.index(field_def["type"]) if field_def["type"] in type_keys else 0
                        field_def["type"] = st.selectbox(
                            "Type",
                            options=type_keys,
                            index=cur_idx,
                            format_func=lambda t: CUSTOM_TYPE_LABELS[t],
                            key=f"cf_type_{idx}",
                            label_visibility="collapsed",
                        )
                    with fc3:
                        field_def["description"] = st.text_input(
                            "Description",
                            value=field_def.get("description", ""),
                            key=f"cf_desc_{idx}",
                            label_visibility="collapsed",
                            placeholder="Optional hint...",
                        )
                    with fc4:
                        if st.button("✕", key=f"cf_del_{idx}", help="Remove field"):
                            to_remove = idx

                if to_remove is not None and len(st.session_state.custom_fields) > 1:
                    st.session_state.custom_fields.pop(to_remove)
                    st.rerun()

                if st.button("+ Add Field", key="cf_add", use_container_width=False):
                    st.session_state.custom_fields.append(
                        {"name": f"field_{len(st.session_state.custom_fields) + 1}", "type": "string", "description": ""}
                    )
                    st.rerun()

        # Input text area
        text_value = st.text_area(
            "Paste meeting notes, resume, invoice, job post, review, or email",
            key="input_text",
            height=300,
            placeholder="Paste any unstructured text here...",
        )

        char_count = len(text_value or "")
        word_count = len((text_value or "").split())
        st.markdown(
            f"""
            <div class="text-meta">
              <span>Missing values are returned as <code>null</code> — never hallucinated.</span>
              <span>{word_count} words · {char_count} chars</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        act_col1, act_col2 = st.columns([2.2, 0.9])
        with act_col1:
            extract_clicked = st.button(
                "✦ Extract Structured JSON",
                type="primary",
                use_container_width=True,
            )
        with act_col2:
            if st.button("Clear", use_container_width=True):
                st.session_state.input_text = ""
                st.session_state.result = None
                st.rerun()

# ============================= RIGHT PANEL =================================
with col_right:
    with st.container(border=True):
        st.markdown('<div class="panel-kicker">Step 03 · Validated Output</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-heading">JSON Output</div>', unsafe_allow_html=True)

        output_placeholder = st.empty()

        if extract_clicked:
            try:
                active_model_cls = _get_active_model()
            except ValueError as schema_err:
                st.session_state.result = ExtractionResult(status="error", error=str(schema_err))
            else:
                with output_placeholder.container():
                    st.markdown(shimmer_skeleton_html(), unsafe_allow_html=True)
                    st.caption("Structura is extracting & validating against your Pydantic schema...")

                chosen_provider, _ = resolve_provider(
                    st.session_state.provider_pref, g_key_override, q_key_override
                )
                chosen_model = (
                    st.session_state.gemini_model.strip() or DEFAULT_GEMINI_MODEL
                    if chosen_provider == "gemini"
                    else st.session_state.groq_model.strip() or DEFAULT_GROQ_MODEL
                )
                res = extract_structured_data(
                    text=st.session_state.input_text,
                    model_cls=active_model_cls,
                    provider=st.session_state.provider_pref,
                    model=chosen_model,
                    gemini_key=g_key_override,
                    groq_key=q_key_override,
                    max_retries=1,
                )
                st.session_state.result = res
                output_placeholder.empty()

        res: ExtractionResult | None = st.session_state.result

        if res is None:
            st.markdown(
                """
                <div class="empty-output">
                  <div class="empty-icon">🪄</div>
                  <div class="empty-title">Ready to extract</div>
                  <div class="empty-desc">
                    Pick a template on the left, review or paste text in the centre, and hit
                    <strong>Extract Structured JSON</strong>.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        elif res.status == "error":
            st.markdown(
                """
                <div class="badge-wrap">
                  <span class="val-badge val-error">✕ Extraction Failed</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.error(res.error or "Unknown extraction error.")
            if res.repairs:
                with st.expander("Repair & Retry Log"):
                    for note in res.repairs:
                        st.markdown(f"- {note}")
            if res.raw_output:
                with st.expander("Raw Model Response"):
                    st.code(res.raw_output, language="text")
        else:
            # Valid (green + CSS confetti check) or Fixed (amber)
            if res.status == "valid":
                badge_html = (
                    '<span class="val-badge val-valid">'
                    '<span class="check-pop">✓</span> Valid JSON</span>'
                )
            else:
                badge_html = (
                    '<span class="val-badge val-fixed">'
                    '⚡ Fixed &amp; Validated</span>'
                )

            provider_tag = f"{res.provider.title()} · {res.model}" if res.provider else "Validated"
            st.markdown(
                f"""
                <div class="badge-wrap">
                  {badge_html}
                  <span class="pill" style="font-size:0.72rem; padding:0.28rem 0.72rem;">{provider_tag}</span>
                </div>
                <div class="metric-grid">
                  <div class="metric-chip">
                    <div class="metric-val">{res.populated_count}/{res.field_count}</div>
                    <div class="metric-lbl">Filled</div>
                  </div>
                  <div class="metric-chip">
                    <div class="metric-val">{res.null_count}</div>
                    <div class="metric-lbl">Null / Empty</div>
                  </div>
                  <div class="metric-chip">
                    <div class="metric-val">{res.attempts}</div>
                    <div class="metric-lbl">Attempt(s)</div>
                  </div>
                  <div class="metric-chip">
                    <div class="metric-val">{res.elapsed_ms} ms</div>
                    <div class="metric-lbl">Latency</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Syntax-highlighted JSON viewer with built-in Copy button
            line_count = res.json_str.count("\n") + 1
            viewer_height = min(460, max(240, line_count * 20 + 68))
            components.html(
                build_json_viewer_html(res.json_str, height_px=viewer_height),
                height=viewer_height + 6,
                scrolling=False,
            )

            # Download .json button
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"structura_{st.session_state.selected_template}_{timestamp}.json"
            st.download_button(
                label="⬇ Download .json",
                data=res.json_str,
                file_name=filename,
                mime="application/json",
                use_container_width=True,
            )

            # Repair log (if JSON was fixed/retried)
            if res.repairs:
                with st.expander("🛠️ Repair & Retry Details", expanded=(res.status == "fixed")):
                    for note in res.repairs:
                        st.markdown(f"- {note}")

            # Target schema reference
            with st.expander("📐 Active Pydantic JSON Schema"):
                try:
                    st.code(get_schema_json(_get_active_model()), language="json")
                except ValueError as err:
                    st.caption(str(err))
