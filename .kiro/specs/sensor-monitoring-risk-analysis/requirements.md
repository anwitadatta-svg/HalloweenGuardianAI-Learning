# Requirements Document

## Introduction

### 1. Overview

This specification documents the **existing** sensor monitoring and risk analysis workflow implemented in the Halloween Guardian AI project. The system simulates four environmental sensors, detects threshold breaches, classifies risk levels using rule-based logic, and maintains a persistent incident history. All sensor data is randomly generated for demonstration purposes.

**Purpose:** Create comprehensive documentation to improve reliability, maintainability, and future development while preserving all existing functionality.

**Scope:** This specification covers the complete workflow from sensor data generation through risk classification, alerting, visualization, historical tracking, and report generation as currently implemented in `app.py`.

---

## Requirements

### 2. Functional Requirements

### 2.1 Sensor Data Generation

**REQ-2.1.1** The system SHALL generate simulated readings for four sensors: Temperature (°C), Motion (%), Sound (%), and Humidity (%).

**REQ-2.1.2** Temperature readings SHALL be randomly generated integers between 18 and 65 (inclusive).

**REQ-2.1.3** Motion readings SHALL be randomly generated integers between 0 and 100 (inclusive).

**REQ-2.1.4** Sound readings SHALL be randomly generated integers between 0 and 100 (inclusive).

**REQ-2.1.5** Humidity readings SHALL be randomly generated integers between 20 and 90 (inclusive).

**REQ-2.1.6** The system SHALL generate new sensor readings when the user clicks the "Generate New Sensor Readings" button in the sidebar.

**REQ-2.1.7** Initial sensor readings SHALL be generated when the application first loads, using Temperature: 18-40, Motion: 10-70, Sound: 10-70, Humidity: 30-80.

### 2.2 Alert Detection

**REQ-2.2.1** The system SHALL detect alerts when sensor readings exceed predefined thresholds.

**REQ-2.2.2** A "High temperature detected" alert SHALL be triggered when Temperature > 45°C.

**REQ-2.2.3** An "Unusual motion detected" alert SHALL be triggered when Motion > 80%.

**REQ-2.2.4** An "Abnormal sound level detected" alert SHALL be triggered when Sound > 85%.

**REQ-2.2.5** A "High humidity detected" alert SHALL be triggered when Humidity > 75%.

**REQ-2.2.6** The system SHALL support multiple simultaneous alerts when multiple thresholds are exceeded.

**REQ-2.2.7** The system SHALL return an empty list when no thresholds are exceeded.

### 2.3 Risk Classification

**REQ-2.3.1** The system SHALL classify risk levels as one of three values: "HIGH", "MEDIUM", or "LOW".

**REQ-2.3.2** Risk level SHALL be "LOW" when no alerts are detected.

**REQ-2.3.3** Risk level SHALL be "HIGH" when any alert message contains the word "temperature" (case-insensitive).

**REQ-2.3.4** Risk level SHALL be "HIGH" when any alert message contains the word "humidity" (case-insensitive).

**REQ-2.3.5** Risk level SHALL be "MEDIUM" when alerts are detected but none contain "temperature" or "humidity" (i.e., only motion or sound alerts).

**REQ-2.3.6** The `classify_risk()` function SHALL be the single source of truth for risk determination; no inline risk logic SHALL duplicate this classification.

### 2.4 Incident Recording

**REQ-2.4.1** The system SHALL record an incident in both session state and persistent storage whenever alerts are detected after generating new sensor readings.

**REQ-2.4.2** Each incident record SHALL contain: timestamp (YYYY-MM-DD HH:MM:SS), risk level, comma-separated alert messages, temperature value, motion value, sound value, and humidity value.

**REQ-2.4.3** Incident timestamps SHALL use the system's local datetime at the moment of recording. **Known limitation:** datetime.now() produces a timezone-unaware timestamp. On cloud deployments where server timezone differs from local development, timestamps may appear inconsistent. See improvement 5.6 for the proposed UTC migration.

**REQ-2.4.4** The system SHALL NOT record an incident when no alerts are detected.

**REQ-2.4.5** Incidents SHALL persist across application sessions via SQLite storage (note: ephemeral on Streamlit Cloud deployment).

### 2.5 Session State Management

**REQ-2.5.1** The system SHALL initialize three session state variables on first load: `readings`, `history`, and `incident_history`.

**REQ-2.5.2** `st.session_state.readings` SHALL store the current sensor values as a dictionary with keys: "Temperature", "Motion", "Sound", "Humidity".

**REQ-2.5.3** `st.session_state.history` SHALL store a list of all sensor reading snapshots generated during the current session, each with a timestamp (HH:MM:SS format).

**REQ-2.5.4** `st.session_state.incident_history` SHALL store a list of all incident records generated during the current session.

**REQ-2.5.5** Session state SHALL be lost when the Streamlit application restarts (by design).

### 2.6 Data Persistence

**REQ-2.6.1** The system SHALL use SQLite database file `guardian_incidents.db` for persistent storage.

**REQ-2.6.2** The system SHALL create an `incidents` table if it does not exist on application startup.

**REQ-2.6.3** The `incidents` table SHALL have columns: `id` (INTEGER PRIMARY KEY AUTOINCREMENT), `time` (TEXT), `risk` (TEXT), `alerts` (TEXT), `temperature` (INTEGER), `motion` (INTEGER), `sound` (INTEGER), `humidity` (INTEGER).

**REQ-2.6.4** The system SHALL use direct connection pattern (open → execute → commit → close) rather than context managers for all database operations.

**REQ-2.6.5** When loading incidents, the system SHALL return a DataFrame ordered by `id DESC` (newest first).

**REQ-2.6.6** Column names in the returned DataFrame SHALL use title case: "ID", "Time", "Risk", "Alerts", "Temperature", "Motion", "Sound", "Humidity".

### 2.7 User Interface Components

#### 2.7.1 Page Configuration
**REQ-2.7.1.1** The system SHALL set page title to "Halloween Guardian AI" with 🎃 icon.

**REQ-2.7.1.2** The system SHALL use wide layout mode.

#### 2.7.2 Sidebar
**REQ-2.7.2.1** The sidebar SHALL display title "🎃 Control Center".

**REQ-2.7.2.2** The sidebar SHALL contain a button labeled "Generate New Sensor Readings".

#### 2.7.3 Main Page Structure
The system SHALL render page sections in this exact order:

**REQ-2.7.3.1** Title "🎃 Halloween Guardian AI" and caption "Intelligent Event Monitoring System"

**REQ-2.7.3.2** Four metric cards displaying current Temperature, Motion, Sound, and Humidity values

**REQ-2.7.3.3** Divider

**REQ-2.7.3.4** "📡 Sensor Monitoring" section with bar chart

**REQ-2.7.3.5** Divider

**REQ-2.7.3.6** "🚨 Security Alerts" section displaying warnings or green success message

**REQ-2.7.3.7** Divider

**REQ-2.7.3.8** "🤖 Guardian AI Analysis" section with text explanation and disclaimer caption

**REQ-2.7.3.9** "🧠 Guardian Intelligence Engine" subsection with risk badge and recommended actions

**REQ-2.7.3.10** Divider

**REQ-2.7.3.11** "📊 Sensor History" section with table and CSV download

**REQ-2.7.3.12** Divider

**REQ-2.7.3.13** "📄 Incident Report" section with text file download and demo mode notice

**REQ-2.7.3.14** Divider

**REQ-2.7.3.15** "📈 Advanced Sensor Analytics" section with line chart and recent readings table

**REQ-2.7.3.16** Divider

**REQ-2.7.3.17** "🚨 Incident History Dashboard" section with metrics, pie chart, filter, table, and CSV download

### 2.8 Visualization Requirements

#### 2.8.1 Sensor Monitoring Bar Chart
**REQ-2.8.1.1** The system SHALL display a Plotly bar chart titled "Live Sensor Analytics" showing current readings for all four sensors.

**REQ-2.8.1.2** Each bar SHALL be colored distinctly by sensor type.

**REQ-2.8.1.3** The chart SHALL use `plotly_dark` template with custom `paper_bgcolor="#100b1d"` and `plot_bgcolor="#21112c"`.

**REQ-2.8.1.4** Bar values SHALL be displayed as text on each bar.

**REQ-2.8.1.5** The chart SHALL hide the legend.

**REQ-2.8.1.6** The chart SHALL use `use_container_width=True`.

#### 2.8.2 Advanced Sensor Analytics
**REQ-2.8.2.1** The system SHALL display a line chart showing sensor trends across the session.

**REQ-2.8.2.2** The line chart SHALL plot Temperature, Motion, Sound, and Humidity over time.

**REQ-2.8.2.3** The system SHALL display a table showing the 10 most recent sensor readings.

**REQ-2.8.2.4** If no history exists, the system SHALL display "Generate sensor readings to view analytics."

#### 2.8.3 Risk Distribution Pie Chart
**REQ-2.8.3.1** The system SHALL display a Plotly pie chart titled "Incident Risk Distribution".

**REQ-2.8.3.2** The chart SHALL show counts for each risk level: HIGH, MEDIUM, LOW.

**REQ-2.8.3.3** The chart SHALL use donut style with `hole=0.4`.

**REQ-2.8.3.4** Risk levels SHALL be ordered as: HIGH, MEDIUM, LOW.

**REQ-2.8.3.5** Zero-count risk levels SHALL be included in the chart with value 0.

### 2.9 Security Alerts Display

**REQ-2.9.1** When alerts are present, the system SHALL display each alert as a warning message.

**REQ-2.9.2** When no alerts are present, the system SHALL display a green success message: "No unusual activity detected."

### 2.10 Guardian Intelligence Engine

**REQ-2.10.1** When alerts are present and risk is HIGH, the system SHALL display "🔴 High Risk Detected" as an error message.

**REQ-2.10.2** When alerts are present and risk is MEDIUM, the system SHALL display "🟠 Medium Risk Detected" as a warning message.

**REQ-2.10.3** When no alerts are present (risk is LOW), the system SHALL display "🟢 Low Risk – No unusual activity detected." as a success message.

**REQ-2.10.4** When alerts are present, the system SHALL display an "Incident Explanation" section listing each alert as a bulleted item.

**REQ-2.10.5** When alerts are present, the system SHALL display "Recommended Actions" with four numbered steps: verify readings, check area, review history, contact personnel if hazard confirmed.

**REQ-2.10.6** When no alerts are present (risk is LOW), the system SHALL display "All current sensor readings are within the configured monitoring limits."

**REQ-2.10.7** The system SHALL display a disclaimer caption: "Risk classification is rule-based and uses simulated sensor data. It is not a validated safety assessment."

### 2.11 Report Generation

#### 2.11.1 Sensor History CSV
**REQ-2.11.1.1** The system SHALL provide a "⬇️ Download Sensor History (CSV)" button when sensor history exists.

**REQ-2.11.1.2** The CSV file SHALL be named `guardian_sensor_history.csv`.

**REQ-2.11.1.3** The CSV SHALL contain all session readings with columns: Time, Temperature, Motion, Sound, Humidity.

**REQ-2.11.1.4** When no history exists, the system SHALL display "Generate new readings to create sensor history."

#### 2.11.2 Incident Report TXT
**REQ-2.11.2.1** The system SHALL provide a "⬇️ Download Incident Report" button.

**REQ-2.11.2.2** The report file SHALL be named `guardian_incident_report.txt`.

**REQ-2.11.2.3** The report SHALL include: header "HALLOWEEN GUARDIAN AI INCIDENT MONITORING REPORT", generation timestamp, current sensor readings section, detected alerts section.

**REQ-2.11.2.4** When alerts exist, each SHALL be listed as a bulleted item with "- " prefix.

**REQ-2.11.2.5** When no alerts exist, the report SHALL state "No unusual activity detected."

**REQ-2.11.2.6** The report SHALL end with "Note: All readings are simulated demo data."

**REQ-2.11.2.7** An info message SHALL be displayed: "Demo mode: Sensor readings are simulated."

#### 2.11.3 Incident History CSV
**REQ-2.11.3.1** The system SHALL provide a "📥 Download Incident History" button when incidents exist.

**REQ-2.11.3.2** The CSV file SHALL be named `guardian_incident_history.csv`.

**REQ-2.11.3.3** The CSV SHALL contain the filtered incident records based on current risk filter selection.

**REQ-2.11.3.4** The CSV SHALL include columns: ID, Time, Risk, Alerts, Temperature, Motion, Sound, Humidity.

### 2.12 Incident History Dashboard

**REQ-2.12.1** The system SHALL display three metric cards: "Total Incidents", "High Risk", "Medium Risk".

**REQ-2.12.2** The system SHALL provide a dropdown filter labeled "Select Risk Level" with options: ALL, HIGH, MEDIUM, LOW.

**REQ-2.12.3** When "ALL" is selected, the system SHALL display all incident records.

**REQ-2.12.4** When a specific risk level is selected, the system SHALL display only incidents matching that risk level.

**REQ-2.12.5** The filtered incident table SHALL use `use_container_width=True`.

**REQ-2.12.6** When no incidents exist, the system SHALL display "No incidents recorded yet. Generate new sensor readings to begin."

### 2.13 Styling Requirements

**REQ-2.13.1** The system SHALL inject all custom CSS in a single `st.markdown()` block near the top of the application.

**REQ-2.13.2** The `.stApp` background SHALL use a linear gradient: `135deg, #100b1d, #21112c, #101827`.

**REQ-2.13.3** All headers (h1, h2, h3) SHALL use color `#ff8c32` with font-weight 700.

**REQ-2.13.4** Metric cards SHALL have a gradient background `135deg, #291a38, #172235` with 1px solid `#ff8c32` border and 15px border-radius.

**REQ-2.13.5** Metric values SHALL use color `#ffad42`.

**REQ-2.13.6** The sidebar SHALL use background color `#171020`.

**REQ-2.13.7** Standard buttons SHALL use gradient background `90deg, #ff6b00, #ff9d00` with white text, no border, 10px border-radius, bold font, and 10px/20px padding.

**REQ-2.13.8** Hover state for standard buttons SHALL use background `#ff4500` with 1px solid white border.

**REQ-2.13.9** Download buttons SHALL use background `#29203b` with 1px solid `#ff8c32` border and 10px border-radius.

---

## 3. Non-Functional Requirements

### 3.1 Performance

**REQ-3.1.1** Sensor reading generation SHALL complete within 100ms on typical hardware.

**REQ-3.1.2** Database operations (read/write) SHALL complete within 500ms on typical hardware.

**REQ-3.1.3** Page rendering SHALL complete within 2 seconds after user interaction.

### 3.2 Reliability

**REQ-3.2.1** The system SHALL handle missing database file by creating it on startup.

**REQ-3.2.2** The system SHALL handle empty incident history without errors.

**REQ-3.2.3** The system SHALL handle empty sensor history without errors.

### 3.3 Maintainability

**REQ-3.3.1** All functions SHALL follow `snake_case` naming convention.

**REQ-3.3.2** All variables SHALL follow `snake_case` naming convention.

**REQ-3.3.3** Session state keys SHALL use lowercase single words.

**REQ-3.3.4** Database columns SHALL use lowercase names.

**REQ-3.3.5** DataFrame column names SHALL use title case.

### 3.4 Deployment

**REQ-3.4.1** The system SHALL run on Python 3.12.10.

**REQ-3.4.2** The system SHALL use pinned dependencies: `streamlit==1.67.0`, `pandas==3.1.1`, `plotly==7.1.0`.

**REQ-3.4.3** The system SHALL use standard library modules `sqlite3`, `random`, and `datetime` without adding them to requirements.txt.

**REQ-3.4.4** The system SHALL be deployable on Streamlit Community Cloud.

**REQ-3.4.5** The system SHALL accept ephemeral database storage on cloud deployment (resets on restart).

---

## 4. Constraints

**CONS-4.1** The entire application MUST remain in a single file (`app.py`). No splitting into modules is permitted.

**CONS-4.2** All custom CSS MUST be in one `st.markdown()` block. No inline styles or additional CSS blocks are permitted.

**CONS-4.3** The system MUST NOT use any machine learning libraries or external AI APIs.

**CONS-4.4** The system MUST NOT use Flask, SQLAlchemy, or any ORM.

**CONS-4.5** The system MUST NOT require environment variables, API keys, or external credentials.

**CONS-4.6** Risk classification MUST remain rule-based using the `classify_risk()` function.

**CONS-4.7** Alert thresholds MUST remain fixed at: Temperature > 45, Motion > 80, Sound > 85, Humidity > 75.

**CONS-4.8** Page section order MUST NOT be changed without explicit user request.

**CONS-4.9** Function order in `app.py` MUST follow: `init_database()`, `save_incident()`, `load_incidents()`, `generate_readings()`, `classify_risk()`, `detect_alerts()`.

---

## 5. Identified Improvements

This section documents potential improvements to increase reliability, maintainability, and robustness without altering existing behaviour or user-facing functionality. These are not currently implemented but are recommended for future development.

### 5.1 Database Connection Error Handling

**What:** Add try-except blocks around all SQLite connection operations in `init_database()`, `save_incident()`, and `load_incidents()` to catch and handle `sqlite3.Error` exceptions.

**Why:** Currently, if the database file is locked, corrupted, or the filesystem is read-only (possible on some cloud platforms), the application crashes with an unhandled exception. This is especially relevant for Streamlit Cloud deployments where filesystem permissions may vary.

**How:**
1. Wrap the connection and execution statements in a try-except block.
2. Catch `sqlite3.Error` as the base exception class.
3. On error in `init_database()`: log the error to stderr and display `st.error()` message; allow the app to continue but disable incident persistence features.
4. On error in `save_incident()`: log the error to stderr and display `st.warning()` message indicating the incident was not saved to persistent storage but remains in session state.
5. On error in `load_incidents()`: return an empty DataFrame and display `st.info()` message indicating no historical data could be loaded.
6. Add a session state flag `db_available` set to True on successful init, False on failure, to conditionally enable/disable persistence-dependent UI elements.

### 5.2 Session State Initialization Validation

**What:** Validate that session state variables are properly initialized before each access, particularly in edge cases where Streamlit's internal state management might reset unexpectedly.

**Why:** Streamlit's session state can be cleared during certain types of errors or when users navigate away and return. Currently, the code assumes `st.session_state.readings`, `st.session_state.history`, and `st.session_state.incident_history` exist after the initial `if "readings" not in st.session_state` block. If Streamlit's internal error recovery clears state mid-session, subsequent references will raise `KeyError`.

**How:**
1. Create a helper function `ensure_session_state()` that checks for all three keys and initializes them if missing.
2. Call this function at the top of the main rendering logic, immediately after the CSS injection.
3. Optionally, add defensive `st.session_state.get("readings", default_value)` checks before critical operations that depend on these values.

### 5.3 Sensor Reading Range Validation

**What:** Add validation to ensure generated sensor readings fall within documented ranges and that readings passed to alert detection are non-negative integers.

**Why:** While `random.randint()` guarantees integer output, there's no explicit guard against future code changes or external data sources. The alert detection logic assumes integer inputs; if floats or negative values were introduced, comparisons might behave unexpectedly. Additionally, explicitly validating ranges makes the code self-documenting and easier to debug.

**How:**
1. Add a validation function `validate_reading(value, min_val, max_val, sensor_name)` that checks: (a) value is an integer, (b) min_val ≤ value ≤ max_val.
2. Call this validator in `generate_readings()` for each sensor before returning the dictionary.
3. If validation fails, log an error and return the midpoint of the valid range as a safe fallback.
4. Add similar validation in `detect_alerts()` to ensure inputs are integers before threshold comparisons.

### 5.4 Alert Message Consistency Constants

**What:** Define alert messages and threshold values as module-level constants at the top of `app.py`, then reference these constants in `detect_alerts()` and any documentation strings.

**Why:** Currently, alert messages are hardcoded strings scattered across the `detect_alerts()` function. If the wording needs to change (e.g., for localization or clarity), each message must be updated manually. Similarly, threshold values are magic numbers. Centralizing these as constants improves maintainability and reduces the risk of inconsistencies.

**How:**
1. Define constants immediately after imports and before `st.set_page_config()`:
   ```python
   # Sensor thresholds
   TEMP_THRESHOLD = 45
   MOTION_THRESHOLD = 80
   SOUND_THRESHOLD = 85
   HUMIDITY_THRESHOLD = 75
   
   # Alert messages
   ALERT_HIGH_TEMP = "High temperature detected"
   ALERT_UNUSUAL_MOTION = "Unusual motion detected"
   ALERT_ABNORMAL_SOUND = "Abnormal sound level detected"
   ALERT_HIGH_HUMIDITY = "High humidity detected"
   ```
2. Update `detect_alerts()` to reference these constants instead of literals.
3. Update any inline documentation or comments to reference the constant names.

### 5.5 Risk Classification Unit Test Coverage

**What:** Create a separate test file `test_risk_classification.py` with comprehensive unit tests for `classify_risk()` and `detect_alerts()` using Python's `unittest` or `pytest` framework.

**Why:** The `classify_risk()` function is the single source of truth for risk determination. It is critical that this logic remains correct across future changes. Currently, there are no automated tests, so changes to the function require manual verification. Unit tests would catch regressions immediately and serve as executable documentation of expected behaviour.

**How:**
1. Create `test_risk_classification.py` in the project root (alongside `app.py`).
2. Write test cases covering:
   - **Boundary cases:** exactly at threshold (e.g., Temperature = 45 should NOT alert, 46 should alert)
   - **No alerts → LOW risk**
   - **Temperature alert only → HIGH risk**
   - **Humidity alert only → HIGH risk**
   - **Motion alert only → MEDIUM risk**
   - **Sound alert only → MEDIUM risk**
   - **Mixed alerts (temperature + motion) → HIGH risk**
   - **Mixed alerts (motion + sound) → MEDIUM risk**
   - **Case-insensitive matching** (e.g., "TEMPERATURE" in uppercase still triggers HIGH)
3. Add a GitHub Actions workflow (`.github/workflows/test.yml`) or similar CI configuration to run tests on every commit.
4. Document how to run tests locally in `README.md`.

### 5.6 Incident Timestamp Precision and Timezone Awareness

**What:** Use timezone-aware datetime objects (e.g., UTC) for incident timestamps, and store ISO 8601 formatted strings with timezone information in the database.

**Why:** Currently, `datetime.now()` returns a naive datetime object without timezone information. When deployed on Streamlit Cloud (Linux) but developed on Windows, the system timezone may differ, leading to confusing or incorrect timestamps. Additionally, ISO 8601 format is more portable and unambiguous than the current format.

**How:**
1. Import `timezone` from `datetime`: `from datetime import datetime, timezone`.
2. Replace all `datetime.now()` calls with `datetime.now(timezone.utc)`.
3. Format timestamps using ISO 8601: `datetime.now(timezone.utc).isoformat()` for database storage and `strftime("%Y-%m-%d %H:%M:%S %Z")` for display.
4. Update the incident report generation to format timestamps consistently with timezone abbreviation.
5. Update the database schema documentation (not the actual schema, to avoid breaking existing data) to note that new timestamps should include timezone information.

### 5.7 Incident Deduplication Logic

**What:** Add logic to prevent recording duplicate consecutive incidents with identical sensor values and alerts.

**Why:** If a user rapidly clicks "Generate New Sensor Readings" and happens to generate identical readings multiple times, duplicate incidents are recorded. This clutters the incident history with redundant data and skews risk distribution statistics. While the random generator makes exact duplicates unlikely, they are not impossible.

**How:**
1. Before calling `save_incident()`, check if `st.session_state.incident_history` is non-empty.
2. Compare the new incident's `Alerts`, `Temperature`, `Motion`, `Sound`, and `Humidity` fields against the most recent incident (index -1).
3. If all five fields match, skip saving and optionally display `st.info("Identical incident not recorded again.")` for transparency.
4. If any field differs, proceed with normal save logic.
5. Document this behaviour in a docstring or inline comment.

**Cross-session limitation:** This deduplication check only inspects the current session's st.session_state.incident_history. It cannot detect duplicates from previous sessions that exist only in SQLite. As a result, identical incidents may still be recorded across separate sessions.

### 5.8 Download Button State Feedback

**What:** Add visual feedback or success messages after a user clicks any download button, confirming the file was prepared and sent to the browser.

**Why:** Streamlit's `st.download_button()` does not provide built-in feedback when clicked. Users may be unsure whether the download succeeded, especially on slow connections or with large CSV files. This is particularly relevant for the incident history CSV, which could grow large over time.

**How:**
1. Streamlit's download button does not support direct callback hooks, but we can use a workaround: add a checkbox or separate button that becomes visible after the first interaction, or display a persistent `st.success()` message immediately below each download button.
2. Alternatively, use `st.info()` immediately above each download button with text like "Click the button below to download the report."
3. For a more advanced solution, use JavaScript injection via `st.markdown()` with `unsafe_allow_html=True` to detect download button clicks and display a toast notification. This is more complex and may conflict with Streamlit's built-in behavior.
4. Simplest approach: Add a caption below each download button: "The file will download to your browser's default location when you click the button above."

### 5.9 Sensor History Pagination or Limit

**What:** Limit the number of rows displayed in the "Advanced Sensor Analytics" recent readings table, and optionally paginate the full history table in the "Sensor History" section.

**Why:** The current implementation displays the last 10 rows in Advanced Sensor Analytics, which is reasonable, but the main "Sensor History" section displays the entire `st.session_state.history` list with no limit. If a user generates hundreds of readings in a single session, the table becomes unwieldy and slows down rendering. Session state memory usage also grows unbounded.

**How:**
1. Add a module-level constant `MAX_HISTORY_DISPLAY = 100` near the top of `app.py`.
2. In the "Sensor History" section, slice the history DataFrame to the most recent `MAX_HISTORY_DISPLAY` rows: `history_df.tail(MAX_HISTORY_DISPLAY)`.
3. Display a caption if the history exceeds the limit: `st.caption(f"Showing {MAX_HISTORY_DISPLAY} most recent readings. Download CSV for full history.")`.
4. Optionally, add a session state limit: when appending to `st.session_state.history`, check length and remove oldest entries if it exceeds `MAX_HISTORY_MEMORY = 500` to prevent memory exhaustion.

### 5.10 Modular CSS Class Names

**What:** Assign custom CSS classes to key UI components using Streamlit's `st.markdown()` with `unsafe_allow_html=True`, then target those classes in the CSS block instead of relying on `data-testid` attributes.

**Why:** Streamlit's `data-testid` attributes are internal implementation details and may change across Streamlit versions, breaking custom styles. By defining custom classes, the styling becomes more stable and maintainable. Additionally, custom classes are more semantic and self-documenting.

**How:**
1. Wrap key sections in `<div class="custom-class-name">` using `st.markdown(f'<div class="sensor-metrics">', unsafe_allow_html=True)` and close with `st.markdown('</div>', unsafe_allow_html=True)`.
2. Update the CSS block to target `.sensor-metrics`, `.risk-badge`, `.incident-table`, etc., instead of `[data-testid="..."]`.
3. Document the custom classes in an inline comment at the top of the CSS block.
4. Test across Streamlit versions (1.67.0 and at least one newer version) to ensure compatibility.
5. Note: This approach is more verbose but significantly more maintainable in the long term.

### 5.11 Explicit Incident Count Summary

**What:** Add a text summary immediately below the "Incident History Dashboard" header stating the total number of incidents and breakdown by risk level in plain language.

**Why:** While the metric cards display counts, users benefit from a natural-language summary that provides context. This is especially useful for accessibility (screen readers) and for users who prefer prose over metrics.

**How:**
1. After computing `total`, `high`, `medium`, and `low` counts, construct a summary string.
2. Example: `f"A total of {total} incidents have been recorded: {high} high-risk, {medium} medium-risk, and {low} low-risk."`
3. Display this using `st.write()` immediately after the header and before the metric columns.
4. If `total == 0`, display "No incidents have been recorded yet." instead.

### 5.12 Parameterized Risk Classification Function

**What:** Modify `classify_risk()` to accept an optional dictionary parameter `thresholds` that maps alert keywords to risk levels, defaulting to the current hard-coded logic if not provided.

**Why:** This makes the risk classification logic more flexible and testable. Future requirements might introduce configurable risk rules (e.g., via a config file or admin panel). By parameterizing the function now, we prepare for that future without changing its current behaviour. It also makes unit testing easier by allowing tests to inject custom thresholds.

**How:**
1. Update the function signature: `def classify_risk(alerts, thresholds=None):`.
2. Define a default threshold mapping inside the function:
   ```python
   if thresholds is None:
       thresholds = {
           "HIGH": ["temperature", "humidity"],
           "MEDIUM": ["motion", "sound"]
       }
   ```
3. Refactor the classification logic to iterate over the threshold dictionary instead of using hard-coded if-statements.
4. All existing calls to `classify_risk()` remain unchanged (use default thresholds).
5. Document the new parameter in a docstring with an example.

---

## 6. Acceptance Criteria

**AC-6.1** When the user clicks "Generate New Sensor Readings", new values appear in all four metric cards within 2 seconds.

**AC-6.2** When Temperature exceeds 45°C, the "High temperature detected" alert appears in the Security Alerts section and the risk badge shows "🔴 High Risk Detected".

**AC-6.3** When Humidity exceeds 75%, the "High humidity detected" alert appears and the risk badge shows "🔴 High Risk Detected".

**AC-6.4** When Motion exceeds 80% but Temperature and Humidity are within limits, the "Unusual motion detected" alert appears and the risk badge shows "🟠 Medium Risk Detected".

**AC-6.5** When Sound exceeds 85% but Temperature and Humidity are within limits, the "Abnormal sound level detected" alert appears and the risk badge shows "🟠 Medium Risk Detected".

**AC-6.6** When no thresholds are exceeded, the Security Alerts section shows "No unusual activity detected" and the risk badge shows "🟢 Low Risk".

**AC-6.7** When an incident is recorded, it appears in both the Incident History Dashboard table and is saved to `guardian_incidents.db`.

**AC-6.8** When the user selects "HIGH" in the incident filter dropdown, only HIGH risk incidents are displayed in the table and included in the downloaded CSV.

**AC-6.9** When the user downloads the Sensor History CSV, it contains all readings generated during the current session with correct column headers and timestamp format.

**AC-6.10** When the user downloads the Incident Report TXT, it contains the current sensor readings, detected alerts (or "No unusual activity detected"), and the demo disclaimer.

**AC-6.11** The Risk Distribution pie chart displays counts for HIGH, MEDIUM, and LOW risk levels in that order, with zero-count levels shown as 0.

**AC-6.12** All page sections render in the documented order from top to bottom without layout shifts or missing content.

**AC-6.13** The application starts successfully on a fresh Streamlit deployment with no pre-existing database file.

**AC-6.14** Custom CSS is applied correctly with orange headers, gradient backgrounds, and styled metric cards matching the Halloween theme.

**AC-6.15** Session state persists across user interactions within a single session but is lost when the application restarts.

---

## 7. Out of Scope

The following are explicitly **not** part of this specification:

- Real sensor hardware integration
- Machine learning or predictive analytics
- User authentication or multi-user support
- Configurable alert thresholds via UI
- Real-time data streaming (WebSocket, MQTT, etc.)
- Email or SMS notifications
- Historical data retention beyond the SQLite database
- Multi-language support or internationalization
- Mobile-specific UI optimizations
- API endpoints for external system integration
- Automated testing infrastructure (covered as improvement #5.5 but not currently implemented)

---

## 8. Glossary

| Term | Definition |
|------|------------|
| **Alert** | A notification triggered when a sensor reading exceeds its predefined threshold |
| **Incident** | A recorded event consisting of sensor readings and triggered alerts at a specific timestamp |
| **Risk Level** | A classification (HIGH, MEDIUM, or LOW) determined by the presence and type of alerts |
| **Session State** | Streamlit's in-memory storage that persists data across user interactions within a single application session |
| **Sensor Reading** | A simulated measurement value for Temperature, Motion, Sound, or Humidity |
| **Threshold** | A fixed numeric boundary that, when exceeded, triggers an alert |
| **Guardian Intelligence Engine** | The UI section that displays the risk badge and recommended actions |

---

## 9. References

- Project Repository: `c:\Users\My Pc\Desktop\HalloweenGuardianAI-Learning\`
- Main Application File: `app.py`
- Dependencies: `requirements.txt`
- Steering Files: `.kiro/steering/product.md`, `.kiro/steering/tech.md`, `.kiro/steering/structure.md`
- Live Deployment: https://bn3edyldc3senqyre4yhnn.streamlit.app
- Demo Video: https://youtu.be/cVnARCWvxmo?si=tMwrb5z2HyxU-2kn

---

**Document Version:** 1.0  
**Author:** Kiro AI (Fast Task Workflow)  
**Date:** 2025-01-28  
**Status:** Draft for Review
