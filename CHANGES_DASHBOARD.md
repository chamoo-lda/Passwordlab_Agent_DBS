# PasswordLab AI — Dashboard Enhancements Document

This document describes the design, architecture, and code changes implemented to improve and modernize the PasswordLab Streamlit dashboard (`passwordlab/dashboard.py`).

---

## 1. Overview of Changes

The dashboard was transformed from a simple, static experiment visualization tool into an **interactive, unified security learning platform**. It now features four focus areas structured into tabs:

1. **`:material/dashboard: Overview & metrics`** — High-level KPIs, historical table, bar charts by simulation mode, defensive insights.
2. **`:material/play_circle: Run simulation`** — Trigger dictionary/brute-force simulations directly from the UI with configurable hosts, attempt limits, and optional custom wordlist path.
3. **`:material/build: Wordlist generator (Bopscrk)`** — Generate smart custom wordlists from seed keywords using `bopscrk` (integrated Python package).
4. **`:material/chat: Chat assistant`** — Interactive Q&A agent over experiment statistics, brute-force math, and defensive security controls.

---

## 2. Structured Features Implemented

### Feature A: Three-Tab Navigation Layout

To keep the dashboard clean and aligned with **Streamlit Best Practices**:

- **Tab 1: `:material/dashboard: Overview & metrics`**
  - High-level KPIs: _Total Experiments_, _Total Attempts_, and _Successful Authentications_.
  - Historical experiment data explorer.
  - Distribution of attack methods shown via `st.bar_chart`.
  - Up-to-date defensive insights of security threats.
- **Tab 2: `:material/play_circle: Run simulation`**
  - Fully integrated frontend that triggers simulations without needing CLI access.
  - Allows configuring target host URLs (defaulting to the local FastAPI app on `http://127.0.0.1:8000`).
  - Automatic dynamic loading of `.txt` dictionary files found within `data/` for ease of user testing.
  - Customizable execution thresholds for maximum attempts.
  - Direct execution logging that updates the Overview metrics instantly upon run completion.
- **Tab 3: `:material/chat: Chat assistant`**
  - Direct, interactive chatbot session rendering conversation bubbles (`st.chat_message`).
  - Capable of querying SQLite database metrics dynamically to provide insights (e.g., calculations of attack success rates and statistics).
  - Educates users on brute-force search space math ($A^L$ exponential growth) and defense controls.

---

## 3. Technical Improvements & Best Practices

1. **Typing & Validation Integrity**:
   - Integrated the LangGraph compilation states with strict Pylance/typing annotations.
   - Built a custom `LabState` TypedDict to transition configuration parameters successfully during run triggers.
2. **Optimized Imports & Lint-Free Code**:
   - Cleared any unused imports (e.g. `time`, `Path`) to retain standard compliance.
   - Fixed typing issues across `Literal` and configuration overrides.
3. **Streamlit Design compliance**:
   - Replaced any deprecated arguments or blocks.
   - Applied Material Symbol icons (`:material/...:`) instead of static emojis.
   - Enabled interactive dynamic segment controllers for simulation configurations.

---

## 4. How to Run the Dashboard

To launch your newly enhanced, fully responsive dashboard, run the following in your terminal:

```bash
streamlit run passwordlab/dashboard.py
```
