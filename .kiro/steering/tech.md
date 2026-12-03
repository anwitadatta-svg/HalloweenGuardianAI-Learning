---
inclusion: always
---

# Halloween Guardian AI — Technology

## Runtime environment

- **Python 3.12.10**
- **Operating system:** Windows (development), Linux (Streamlit Cloud deployment)

## Pinned dependencies (`requirements.txt`)

```text
streamlit==1.67.0
pandas==3.1.1
plotly==7.1.0
```

Do not upgrade these without testing. Streamlit 1.67 introduced a new `width=` parameter for `st.plotly_chart`; `use_container_width=True` is deprecated but still functional and has not been migrated yet.

## Standard library modules in use

These are built into Python — they are not in `requirements.txt` and must never be added there:

- `sqlite3` — database storage
- `random` — sensor value generation
- `datetime` — timestamps on readings and incidents

## Key API patterns

**Streamlit**
- Page config is set once at the top: `st.set_page_config(layout="wide")`
- Session state is used for in-memory data that must survive re-renders: `st.session_state.readings`, `st.session_state.history`, `st.session_state.incident_history`
- Custom CSS is injected once via `st.markdown("""<style>...</style>""", unsafe_allow_html=True)`
- Charts use `st.plotly_chart(fig, use_container_width=True)` — deprecated parameter, still works
- DataFrames use `st.dataframe(df, use_container_width=True)`

**Plotly**
- Import as: `import plotly.express as px` (no space between `plotly` and `.express`)
- Bar chart uses `template="plotly_dark"` with custom `paper_bgcolor` and `plot_bgcolor` overrides
- Pie chart uses `hole=0.4` for donut style
- Both charts pass `use_container_width=True` — the future replacement is `width="stretch"`

**Pandas**
- Version 3.1.1 defaults string columns to `StringDtype` instead of `object`. This is expected behaviour.
- DataFrames are built from plain Python dicts: `pd.DataFrame({"col": list(...)})`
- SQL results are loaded via `pd.read_sql_query()`

**SQLite**
- Database file: `guardian_incidents.db` (relative path, created on first run)
- Connection pattern used throughout: open → execute → commit → close (not `with` statement)
- The `.gitignore` excludes the database file from version control

## What this project does not use

- No `scikit-learn` or any ML library — classification is rule-based
- No `Flask` or other web framework — Streamlit is the only server
- No `SQLAlchemy` or ORM — raw `sqlite3` only
- No `.env` files or secrets — the app has no API keys or credentials
- No external APIs or network calls at runtime
