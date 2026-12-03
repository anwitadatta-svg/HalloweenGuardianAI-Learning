---
inclusion: always
---

# Halloween Guardian AI — Product

## What this project is

Halloween Guardian AI is a simulated environmental safety monitoring dashboard built with Streamlit. It demonstrates how a real-time sensor monitoring system could work: collecting readings, detecting threshold breaches, classifying risk levels, and maintaining a persistent incident history.

The project is a **learning prototype** built for a hackathon submission. All sensor data is randomly generated — no physical hardware is connected. This is disclosed to users via captions throughout the UI.

## Target audience

- Hackathon judges evaluating the concept and implementation
- Developers and learners studying Streamlit dashboard patterns
- The project owner, who is learning Python and Kiro

## Core features

- Four simulated sensors: Temperature (°C), Motion (%), Sound (%), Humidity (%)
- Automated alert detection when sensor readings cross fixed thresholds
- Unified risk classification (HIGH / MEDIUM / LOW) via a single `classify_risk()` function
- Halloween-themed dark UI with custom CSS (orange on dark purple/navy)
- Persistent incident history stored in SQLite (`guardian_incidents.db`)
- Risk distribution pie chart and filterable incident table
- Sensor history line chart showing trends across a session
- Three downloadable reports: sensor history CSV, incident history CSV, incident report TXT

## What this project is not

- Not a real sensor system — readings are `random.randint()` values
- Not an AI or ML system — risk classification is a rule-based `if/elif/else` chain
- Not a validated safety tool — the disclaimer is shown to users on every relevant section

## Deployment

Deployed on Streamlit Community Cloud. The SQLite database is ephemeral on the cloud — it resets on every app restart. Session state (`st.session_state`) is also lost on restart. This is a known and accepted limitation for a demo prototype.

Live URL: https://bn3edyldc3senqyre4yhnn.streamlit.app
