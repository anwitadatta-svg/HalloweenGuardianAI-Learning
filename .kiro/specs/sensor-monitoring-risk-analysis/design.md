# Design Document

## Introduction

This design document describes the technical architecture of the Halloween Guardian AI sensor monitoring and risk analysis workflow. The system is implemented as a single-file Streamlit application (`app.py`) that simulates environmental sensors, detects anomalies, classifies risk levels, and maintains persistent incident records.

**Design Philosophy:** Single-file architecture for simplicity and learning; rule-based classification without ML dependencies; persistent storage via SQLite; Halloween-themed UI with custom CSS.

**Target Implementation:** Python 3.12.10, Streamlit 1.67.0, Pandas 3.1.1, Plotly 7.1.0

---

## Overview

### 1. Architecture Overview

#### 1.1 System Context

```
┌─────────────────────────────────────────────────────────────┐
│                    Halloween Guardian AI                     │
│                   (Streamlit Application)                    │
│                                                               │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Sensor    │→→│     Risk     │→→│    Incident      │   │
│  │  Generator  │  │ Classification│  │    Recorder      │   │
│  └─────────────┘  └──────────────┘  └──────────────────┘   │
│                                              ↓                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │            Session State (In-Memory)                 │   │
│  │  - Current readings                                  │   │
│  │  - Sensor history                                    │   │
│  │  - Incident history                                  │   │
│  └─────────────────────────────────────────────────────┘   │
│                                              ↓                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │          SQLite Database (Persistent)                │   │
│  │          guardian_incidents.db                       │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │                 UI Components                        │   │
│  │  11 sequential sections + sidebar                    │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

#### 1.2 Component Organization

The application is structured into five logical modules, all implemented in `app.py`:

1. **Database Layer** — SQLite schema, connection management, CRUD operations
2. **Risk Classification Engine** — Sensor reading generation, alert detection, risk level determination
3. **Session Management** — Streamlit session state initialization and updates
4. **UI Components** — 11 page sections + sidebar control panel
5. **Report Generation** — CSV and TXT file creation for downloads

#### 1.3 Data Flow

```
User clicks "Generate New Sensor Readings"
         ↓
generate_readings() → 4 random sensor values
         ↓
Update st.session_state.readings
         ↓
detect_alerts(readings) → List of alert strings
         ↓
classify_risk(alerts) → "HIGH" | "MEDIUM" | "LOW"
         ↓
IF alerts exist:
    Create incident record (timestamp + risk + alerts + readings)
         ↓
    save_incident() → SQLite INSERT
         ↓
    Append to st.session_state.incident_history
         ↓
Append to st.session_state.history
         ↓
Streamlit rerenders all UI sections with new data
```

---

## Architecture

### 2. Database Layer

#### 2.1 Schema Design

**Table:** `incidents`

| Column      | Type    | Constraints                | Description                                      |
|-------------|---------|----------------------------|--------------------------------------------------|
| id          | INTEGER | PRIMARY KEY AUTOINCREMENT  | Unique incident identifier                       |
| time        | TEXT    | NOT NULL                   | Timestamp in format "YYYY-MM-DD HH:MM:SS"        |
| risk        | TEXT    | NOT NULL                   | Risk level: "HIGH", "MEDIUM", or "LOW"           |
| alerts      | TEXT    | NOT NULL                   | Comma-separated alert messages                   |
| temperature | INTEGER | NOT NULL                   | Temperature reading in °C at time of incident    |
| motion      | INTEGER | NOT NULL                   | Motion reading as percentage (0-100)             |
| sound       | INTEGER | NOT NULL                   | Sound reading as percentage (0-100)              |
| humidity    | INTEGER | NOT NULL                   | Humidity reading as percentage (0-100)           |

**Rationale:**
- TEXT for timestamps instead of INTEGER (Unix epoch) for human readability in direct database inspection
- TEXT for alerts instead of normalized table to maintain simplicity in single-file architecture
- INTEGER for sensor values matches Python's `random.randint()` output type
- No foreign keys or indexes needed for this scale (expected < 10,000 rows per deployment lifecycle)

#### 2.2 Database Operations

**Function:** `init_database()`

```python
Purpose: Create the incidents table if it does not exist
Timing: Called once at module load (before Streamlit page rendering)
Connection pattern: Open → CREATE TABLE IF NOT EXISTS → Commit → Close
Error handling: None (currently); see improvement #5.1 for proposed error handling
```

**Function:** `save_incident(incident: dict)`

```python
Input: Dictionary with keys: Time, Risk, Alerts, Temperature, Motion, Sound, Humidity
Process:
  1. Open connection to guardian_incidents.db
  2. Execute parameterized INSERT statement (? placeholders)
  3. Commit transaction
  4. Close connection
Output: None (side effect: new row in database)
Error handling: None (currently); see improvement #5.1
Concurrency: SQLite default (database-level locking; safe for single-user Streamlit app)
```

**Function:** `load_incidents() → pd.DataFrame`

```python
Process:
  1. Open connection to guardian_incidents.db
  2. Execute SELECT query with column aliasing (lowercase → Title Case)
  3. Load results into Pandas DataFrame via pd.read_sql_query()
  4. Close connection
Output: DataFrame with columns: ID, Time, Risk, Alerts, Temperature, Motion, Sound, Humidity
        Ordered by id DESC (newest first)
        Returns empty DataFrame if table is empty
Error handling: None (currently); see improvement #5.1
```

#### 2.3 Connection Management

**Current Pattern:**
```python
conn = sqlite3.connect("guardian_incidents.db")
# ... operations ...
conn.commit()
conn.close()
```

**Rationale for not using context manager (`with` statement):**
- Consistency with existing codebase (documented in steering files)
- Explicit control over commit timing
- No disadvantage for simple synchronous operations in a single-user app

**File location:** Relative path `guardian_incidents.db` in the application's working directory

**Deployment considerations:**
- **Local development (Windows):** File persists across app restarts
- **Streamlit Cloud (Linux):** File is ephemeral; resets on each deployment or dyno restart

## Components and Interfaces

### 3. Risk Classification Engine

#### 3.1 Sensor Data Generation

**Function:** `generate_readings() → dict`

```python
Output: {
    "Temperature": random.randint(18, 65),  # °C
    "Motion": random.randint(0, 100),        # %
    "Sound": random.randint(0, 100),         # %
    "Humidity": random.randint(20, 90)       # %
}

Randomness: Python's random module (Mersenne Twister PRNG)
Repeatability: Not seeded; every call produces independent random values
Distribution: Uniform across each range
Validity: Output guaranteed to be integers within documented ranges
```

**Initial readings** (at application startup):
```python
{
    "Temperature": random.randint(18, 40),  # Narrower range
    "Motion": random.randint(10, 70),
    "Sound": random.randint(10, 70),
    "Humidity": random.randint(30, 80)
}
```

**Rationale for different initial ranges:** Lower likelihood of triggering alerts on first load, providing a "calm" baseline for demonstration.

#### 3.2 Alert Detection

**Function:** `detect_alerts(data: dict) → list[str]`

**Algorithm:**
```python
alerts = []

IF data["Temperature"] > 45:
    APPEND "High temperature detected" to alerts

IF data["Motion"] > 80:
    APPEND "Unusual motion detected" to alerts

IF data["Sound"] > 85:
    APPEND "Abnormal sound level detected" to alerts

IF data["Humidity"] > 75:
    APPEND "High humidity detected" to alerts

RETURN alerts
```

**Threshold Table:**

| Sensor      | Range      | Threshold | Alert Message                      | Triggered When   |
|-------------|------------|-----------|------------------------------------|------------------|
| Temperature | 18-65 °C   | > 45      | "High temperature detected"        | value > 45       |
| Motion      | 0-100 %    | > 80      | "Unusual motion detected"          | value > 80       |
| Sound       | 0-100 %    | > 85      | "Abnormal sound level detected"    | value > 85       |
| Humidity    | 20-90 %    | > 75      | "High humidity detected"           | value > 75       |

**Key properties:**
- Thresholds use strict inequality (>) not (≥), so boundary values do NOT trigger alerts
- Multiple alerts can fire simultaneously
- Alert order matches the function's conditional sequence (Temperature → Motion → Sound → Humidity)
- Empty list returned when no thresholds exceeded

#### 3.3 Risk Classification

**Function:** `classify_risk(alerts: list[str]) → str`

**Algorithm:**
```python
IF alerts is empty:
    RETURN "LOW"

alert_text = JOIN all alert strings, lowercase

IF "temperature" appears in alert_text OR "humidity" appears in alert_text:
    RETURN "HIGH"

RETURN "MEDIUM"
```

**Decision Table:**

| Alerts Present                     | Risk Level | Rationale                                                |
|------------------------------------|------------|----------------------------------------------------------|
| None (empty list)                  | LOW        | No anomalies detected                                     |
| Temperature only                   | HIGH       | Temperature breaches indicate environmental hazard        |
| Humidity only                      | HIGH       | High humidity indicates potential equipment damage risk   |
| Temperature + Humidity             | HIGH       | Multiple environmental hazards                            |
| Temperature + Motion/Sound         | HIGH       | Environmental hazard takes precedence                     |
| Humidity + Motion/Sound            | HIGH       | Environmental hazard takes precedence                     |
| Motion only                        | MEDIUM     | Activity anomaly without environmental risk               |
| Sound only                         | MEDIUM     | Noise anomaly without environmental risk                  |
| Motion + Sound                     | MEDIUM     | Multiple activity anomalies but no environmental risk     |

**Case sensitivity:** The function converts all alert text to lowercase before checking for "temperature" or "humidity", making the classification case-insensitive.

**Single Source of Truth:** This function is called in two places:
1. When recording a new incident after generating readings
2. When displaying the Guardian Intelligence Engine risk badge

No other code duplicates this logic. All risk determinations flow through `classify_risk()`.

**Improvement opportunity:** See requirements section 5.12 for parameterized risk classification proposal.

---

### 4. Session Management

#### 4.1 Session State Variables

Streamlit's `st.session_state` provides in-memory storage that persists across reruns within a single user session.

**Variable:** `st.session_state.readings`

```python
Type: dict
Structure: {"Temperature": int, "Motion": int, "Sound": int, "Humidity": int}
Purpose: Stores the current sensor readings displayed in metric cards and charts
Lifecycle: Initialized on first load, updated when "Generate New Sensor Readings" is clicked
Persistence: Lost when user closes browser or app restarts
```

**Variable:** `st.session_state.history`

```python
Type: list[dict]
Structure: [
    {"Time": "HH:MM:SS", "Temperature": int, "Motion": int, "Sound": int, "Humidity": int},
    ...
]
Purpose: Complete log of all sensor readings generated during the session
Usage: Displayed in "Sensor History" table, "Advanced Sensor Analytics" line chart, downloadable CSV
Lifecycle: Initialized as empty list, appended to on every reading generation
Growth: Unbounded (see improvement #5.9 for proposed limit)
```

**Variable:** `st.session_state.incident_history`

```python
Type: list[dict]
Structure: [
    {
        "Time": "YYYY-MM-DD HH:MM:SS",
        "Risk": "HIGH" | "MEDIUM" | "LOW",
        "Alerts": "Alert1, Alert2, ...",
        "Temperature": int,
        "Motion": int,
        "Sound": int,
        "Humidity": int
    },
    ...
]
Purpose: Session-local copy of incidents for quick access without database queries
Usage: Currently unused in UI rendering (all incident displays query the database via load_incidents())
Lifecycle: Initialized as empty list, appended to when alerts are detected
Redundancy: Duplicates data stored in SQLite; maintained for potential future session-only features
```

#### 4.2 Initialization Pattern

```python
if "readings" not in st.session_state:
    st.session_state.readings = {
        "Temperature": random.randint(18, 40),
        "Motion": random.randint(10, 70),
        "Sound": random.randint(10, 70),
        "Humidity": random.randint(30, 80)
    }

if "history" not in st.session_state:
    st.session_state.history = []

if "incident_history" not in st.session_state:
    st.session_state.incident_history = []
```

**Timing:** Executed during the main script body, after CSS injection and before sidebar rendering.

**Idempotency:** The `if "key" not in st.session_state` check ensures variables are initialized exactly once per session.

**Improvement opportunity:** See requirements section 5.2 for validation of session state integrity.

## Data Models

> Note: This section documents UI component structure and session state data models. UI components are grouped here because their data shapes are the primary runtime data models.

#### 5.1 Page Configuration

```python
st.set_page_config(
    page_title="Halloween Guardian AI",
    page_icon="🎃",
    layout="wide"
)
```

**Effect:**
- Browser tab title: "Halloween Guardian AI 🎃"
- Wide layout: content spans full viewport width instead of centered narrow column
- Must be called before any other Streamlit commands

#### 5.2 Custom Styling

**Implementation:** Single `st.markdown()` block with `unsafe_allow_html=True` immediately after `st.set_page_config()`.

**CSS Targets and Rules:**

| Selector                      | Properties                                               | Purpose                              |
|-------------------------------|----------------------------------------------------------|--------------------------------------|
| `.stApp`                      | `background: linear-gradient(135deg, #100b1d, #21112c, #101827)` | Dark purple/navy gradient background |
|                               | `color: white`                                           | Default text color                   |
| `h1, h2, h3`                  | `color: #ff8c32 !important`                              | Orange headers (Halloween theme)     |
|                               | `font-weight: 700`                                       | Bold headers                         |
| `[data-testid="stMetric"]`    | `background: linear-gradient(135deg, #291a38, #172235)`  | Metric card gradient background      |
|                               | `border: 1px solid #ff8c32`                              | Orange border                        |
|                               | `padding: 20px; border-radius: 15px`                     | Spacing and rounded corners          |
| `[data-testid="stMetricValue"]` | `color: #ffad42 !important`                            | Bright orange metric values          |
| `[data-testid="stSidebar"]`   | `background-color: #171020`                              | Dark sidebar                         |
| `.stButton > button`          | `background: linear-gradient(90deg, #ff6b00, #ff9d00)`   | Orange gradient buttons              |
|                               | `color: white; border: none; border-radius: 10px`        | White text, no border, rounded       |
|                               | `font-weight: bold; padding: 10px 20px`                  | Bold text, padding                   |
| `.stButton > button:hover`    | `background: #ff4500; border: 1px solid white`           | Darker orange hover with white border|
| `.stDownloadButton > button`  | `background-color: #29203b; color: white`                | Dark purple download buttons         |
|                               | `border: 1px solid #ff8c32; border-radius: 10px`         | Orange border, rounded               |

**Maintenance:** All styling must remain in this single block. No inline styles or additional CSS blocks are permitted (documented constraint).

**Improvement opportunity:** See requirements section 5.10 for custom CSS class names instead of `data-testid` targeting.

#### 5.3 Sidebar Component

```python
st.sidebar.title("🎃 Control Center")

if st.sidebar.button("Generate New Sensor Readings"):
    # Logic: generate_readings(), update session state, detect alerts, record incidents
```

**Button behavior:**
- On click: Streamlit reruns the entire script from top
- During rerun: `st.sidebar.button()` returns `True` only on the click that triggered the rerun
- Side effects within the `if` block execute once per click

**Workflow when button clicked:**
1. Call `generate_readings()` → new sensor values
2. Update `st.session_state.readings = new_values`
3. Append `{"Time": HH:MM:SS, ...readings}` to `st.session_state.history`
4. Call `detect_alerts(new_values)` → list of alerts
5. If alerts exist:
   - Call `classify_risk(alerts)` → risk level
   - Create incident record dict
   - Append to `st.session_state.incident_history`
   - Call `save_incident(record)` → persist to SQLite
6. Streamlit rerenders page with updated data

#### 5.4 Main Page Sections

The page renders 11 sections in fixed order. Each section is documented below.

---

**Section 1: Title and Caption**

```python
st.title("🎃 Halloween Guardian AI")
st.caption("Intelligent Event Monitoring System")
```

Renders large orange header with pumpkin emoji and gray subtitle.

---

**Section 2: Metric Cards**

```python
c1, c2, c3, c4 = st.columns(4)
c1.metric("Temperature", f'{data["Temperature"]} °C')
c2.metric("Motion", f'{data["Motion"]}%')
c3.metric("Sound", f'{data["Sound"]}%')
c4.metric("Humidity", f'{data["Humidity"]}%')
```

**Layout:** Four equal-width columns
**Data source:** `st.session_state.readings`
**Styling:** Orange-bordered cards with gradient background (via CSS)
**Format:** Integer value + unit (°C or %)

---

**Section 3: Sensor Monitoring Bar Chart**

```python
st.header("📡 Sensor Monitoring")

sensor_df = pd.DataFrame({
    "Sensor": list(data.keys()),
    "Reading": list(data.values())
})

fig = px.bar(
    sensor_df,
    x="Sensor",
    y="Reading",
    color="Sensor",
    title="Live Sensor Analytics",
    template="plotly_dark",
    text="Reading"
)

fig.update_layout(
    paper_bgcolor="#100b1d",
    plot_bgcolor="#21112c",
    font_color="white",
    showlegend=False
)

st.plotly_chart(fig, use_container_width=True)
```

**Chart type:** Vertical bar chart
**Data source:** `st.session_state.readings`
**Features:**
- Each sensor gets a distinct color (Plotly's default palette)
- Bar values displayed as text labels on bars
- Dark theme matching page gradient
- Legend hidden (redundant with x-axis labels)
- Responsive width (fills container)

**Plotly parameter note:** `use_container_width=True` is deprecated in favor of `width="stretch"` but still functional in Streamlit 1.67.0 (not migrated per steering guidance).

---

**Section 4: Security Alerts**

```python
st.header("🚨 Security Alerts")

if alerts:
    for alert in alerts:
        st.warning(alert)
else:
    st.success("No unusual activity detected.")
```

**Conditional rendering:**
- **Alerts present:** Each alert rendered as a yellow warning box
- **No alerts:** Single green success box

**Data source:** `detect_alerts(st.session_state.readings)` called at page level

---

**Section 5: Guardian AI Analysis**

```python
st.header("🤖 Guardian AI Analysis")

if alerts:
    st.write(
        "The monitoring system has detected unusual sensor "
        "readings. Review the alerts and verify the readings."
    )
else:
    st.write(
        "All current readings are within the configured "
        "monitoring limits."
    )

st.caption(
    "This is a rule-based analysis, not an external AI model."
)
```

**Purpose:** Provide narrative explanation of system status
**Disclaimer:** Clarifies that "AI" in the name refers to rule-based logic, not machine learning

---

**Section 6: Guardian Intelligence Engine**

```python
st.subheader("🧠 Guardian Intelligence Engine")

if alerts:
    risk_level = classify_risk(alerts)

    if risk_level == "HIGH":
        st.error("🔴 High Risk Detected")
    else:
        st.warning("🟠 Medium Risk Detected")

    st.write("**Incident Explanation:**")
    for alert in alerts:
        st.write("•", alert)

    st.write("**Recommended Actions:**")
    st.write("1. Verify the unusual sensor readings.")
    st.write("2. Check the monitoring area.")
    st.write("3. Review the incident history.")
    st.write("4. Contact the responsible safety personnel if a real hazard is confirmed.")

else:
    risk_level = "LOW"
    st.success("🟢 Low Risk – No unusual activity detected.")
    st.write("All current sensor readings are within the configured monitoring limits.")

st.caption(
    "Risk classification is rule-based and uses simulated sensor data. "
    "It is not a validated safety assessment."
)
```

**Risk badge rendering:**
- **HIGH:** Red error box with 🔴
- **MEDIUM:** Yellow warning box with 🟠
- **LOW:** Green success box with 🟢

**Incident explanation:** Bulleted list of alerts (only shown when alerts exist)

**Recommended actions:** Four-step numbered list (only shown when alerts exist)

**Key architectural point:** This is the second location (besides incident recording) where `classify_risk()` is called. No inline risk logic duplicates the function.

---

**Section 7: Sensor History**

```python
st.header("📊 Sensor History")

if st.session_state.history:
    history_df = pd.DataFrame(st.session_state.history)
    st.dataframe(history_df, use_container_width=True)

    csv = history_df.to_csv(index=False)
    st.download_button(
        "⬇️ Download Sensor History (CSV)",
        data=csv,
        file_name="guardian_sensor_history.csv",
        mime="text/csv"
    )
else:
    st.info("Generate new readings to create sensor history.")
```

**Data source:** `st.session_state.history`
**Columns:** Time, Temperature, Motion, Sound, Humidity
**CSV format:** Standard Pandas CSV output with header row, no index column
**Conditional rendering:** Table and download button only appear when history exists

**Improvement opportunity:** See requirements section 5.9 for pagination or row limit.

---

**Section 8: Incident Report**

```python
st.header("📄 Incident Report")

report = f"""
HALLOWEEN GUARDIAN AI
INCIDENT MONITORING REPORT

Generated: {datetime.now()}

CURRENT SENSOR READINGS
Temperature: {data['Temperature']} °C
Motion: {data['Motion']}%
Sound: {data['Sound']}%
Humidity: {data['Humidity']}%

DETECTED ALERTS
"""

if alerts:
    for alert in alerts:
        report += "\n- " + alert
else:
    report += "\nNo unusual activity detected."

report += "\n\nNote: All readings are simulated demo data."

st.download_button(
    "⬇️ Download Incident Report",
    data=report,
    file_name="guardian_incident_report.txt",
    mime="text/plain"
)

st.info("Demo mode: Sensor readings are simulated.")
```

**File format:** Plain text (.txt)
**Content:** Current timestamp, all four sensor readings, alert list (or none message), disclaimer
**Always available:** Download button rendered even when no alerts exist (report shows "No unusual activity detected")

---

**Section 9: Advanced Sensor Analytics**

```python
st.header("📈 Advanced Sensor Analytics")

if st.session_state.history:
    analytics_df = pd.DataFrame(st.session_state.history)
    
    sensor_columns = ["Temperature", "Motion", "Sound", "Humidity"]
    available_columns = [col for col in sensor_columns if col in analytics_df.columns]
    
    if available_columns:
        st.subheader("Sensor Trend Analysis")
        st.line_chart(analytics_df[available_columns])
        
        st.subheader("Recent Sensor Readings")
        st.dataframe(analytics_df.tail(10), use_container_width=True)
    else:
        st.info("Sensor columns are not available.")
else:
    st.info("Generate sensor readings to view analytics.")
```

**Chart type:** Streamlit's built-in line chart (wrapper around Matplotlib/Altair)
**Data source:** `st.session_state.history`
**Features:**
- Multi-line chart with one line per sensor
- Shows trends over session duration
- Recent readings table limited to last 10 rows
- Defensive column checking (guards against missing columns)

**Note:** The "Sensor columns are not available" branch is unreachable in current implementation (all history entries are guaranteed to have the four sensor keys), but serves as defensive programming.

---

**Section 10: Incident History Dashboard**

```python
st.header("🚨 Incident History Dashboard")

incidents = load_incidents()

if not incidents.empty:
    incident_df = pd.DataFrame(incidents)
    
    # Metric cards
    total = len(incident_df)
    high = (incident_df["Risk"] == "HIGH").sum()
    medium = (incident_df["Risk"] == "MEDIUM").sum()
    low = (incident_df["Risk"] == "LOW").sum()
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Total Incidents", total)
    m2.metric("High Risk", int(high))
    m3.metric("Medium Risk", int(medium))
    
    # Risk distribution pie chart
    st.subheader("Risk Distribution")
    
    risk_counts = (
        incident_df["Risk"]
        .value_counts()
        .reindex(["HIGH", "MEDIUM", "LOW"], fill_value=0)
        .reset_index()
    )
    risk_counts.columns = ["Risk", "Count"]
    
    fig = px.pie(
        risk_counts,
        names="Risk",
        values="Count",
        title="Incident Risk Distribution",
        hole=0.4
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Filter and table
    st.subheader("Incident Records")
    st.markdown("### 🔍 Filter Incidents")
    
    risk_filter = st.selectbox("Select Risk Level", ["ALL", "HIGH", "MEDIUM", "LOW"])
    
    if risk_filter == "ALL":
        filtered_df = incident_df.copy()
    else:
        filtered_df = incident_df[incident_df["Risk"] == risk_filter]
    
    st.dataframe(filtered_df, use_container_width=True)
    
    # CSV download
    incident_csv = filtered_df.to_csv(index=False)
    st.download_button(
        "📥 Download Incident History",
        data=incident_csv,
        file_name="guardian_incident_history.csv",
        mime="text/csv"
    )
else:
    st.info("No incidents recorded yet. Generate new sensor readings to begin.")
```

**Data source:** `load_incidents()` → queries SQLite database
**Sub-components:**

1. **Metric cards:** Total, High Risk, Medium Risk counts
2. **Pie chart:** Donut-style chart showing risk distribution
   - `.reindex()` ensures all three levels appear even if count is 0
   - Order: HIGH, MEDIUM, LOW (consistent with priority)
3. **Filter dropdown:** Allows user to focus on specific risk level
4. **Data table:** Shows filtered incidents, newest first (inherits ORDER BY id DESC from SQL)
5. **CSV download:** Exports the filtered DataFrame

**Key architectural decision:** This section queries the database directly rather than using `st.session_state.incident_history`, making it the authoritative source for all historical incidents (including those from previous sessions if the database persists).

---

### 6. Report Generation

#### 6.1 Sensor History CSV

**Trigger:** User clicks "⬇️ Download Sensor History (CSV)"
**Data source:** `st.session_state.history` → converted to Pandas DataFrame
**Format:**
```
Time,Temperature,Motion,Sound,Humidity
14:23:15,42,65,52,68
14:23:18,38,71,49,62
...
```
**Encoding:** UTF-8 (Pandas default)
**Line endings:** `\n` (Pandas default on all platforms)

#### 6.2 Incident Report TXT

**Trigger:** User clicks "⬇️ Download Incident Report"
**Data source:** `st.session_state.readings` and `detect_alerts(readings)`
**Format:**
```
HALLOWEEN GUARDIAN AI
INCIDENT MONITORING REPORT

Generated: 2025-01-28 14:23:45.123456

CURRENT SENSOR READINGS
Temperature: 52 °C
Motion: 85%
Sound: 90%
Humidity: 78%

DETECTED ALERTS

- High temperature detected
- Unusual motion detected
- Abnormal sound level detected
- High humidity detected

Note: All readings are simulated demo data.
```
**Construction:** F-string template with dynamic alert section
**Encoding:** UTF-8 (Streamlit's default for download_button with text data)

#### 6.3 Incident History CSV

**Trigger:** User clicks "📥 Download Incident History"
**Data source:** `load_incidents()` → filtered by user's risk level selection
**Format:**
```
ID,Time,Risk,Alerts,Temperature,Motion,Sound,Humidity
42,2025-01-28 14:23:45,HIGH,"High temperature detected, High humidity detected",52,65,70,78
41,2025-01-28 14:20:12,MEDIUM,Unusual motion detected,38,85,72,60
...
```
**Column order:** Matches database query projection (id, time, risk, alerts, temperature, motion, sound, humidity)
**Encoding:** UTF-8
**Escaping:** Pandas automatically quotes the Alerts column (contains commas)

## Correctness Properties

This section defines correctness properties that can be used as a basis for testing or verification.

Property 1: For all alert lists `A`, `classify_risk(A)` returns exactly one of `{"HIGH", "MEDIUM", "LOW"}` — no other values are possible. **Validates: Requirements REQ-2.3.1**

Property 2: `classify_risk([])` = "LOW". Empty alert lists always produce LOW risk. **Validates: Requirements REQ-2.3.2**

Property 3: For any alert list `A` where any alert `a ∈ A` contains "temperature" (case-insensitive), `classify_risk(A)` = "HIGH". **Validates: Requirements REQ-2.3.3**

Property 4: For any alert list `A` where any alert `a ∈ A` contains "humidity" (case-insensitive), `classify_risk(A)` = "HIGH". **Validates: Requirements REQ-2.3.4**

Property 5: For any non-empty alert list `A` where no alert contains "temperature" or "humidity", `classify_risk(A)` = "MEDIUM". **Validates: Requirements REQ-2.3.5**

Property 6: Risk level is case-insensitive: `classify_risk(["HIGH TEMPERATURE detected"])` = `classify_risk(["high temperature detected"])` = "HIGH". **Validates: Requirements REQ-2.3.3**

Property 7: For all readings `R` where `R["Temperature"] ≤ 45`, "temperature" does not appear in `detect_alerts(R)`. **Validates: Requirements REQ-2.2.2**

Property 8: For all readings `R` where `R["Temperature"] > 45`, "High temperature detected" ∈ `detect_alerts(R)`. **Validates: Requirements REQ-2.2.2**

Property 9: For all readings `R` where `R["Motion"] ≤ 80`, "motion" does not appear in `detect_alerts(R)`. **Validates: Requirements REQ-2.2.3**

Property 10: For all readings `R` where `R["Motion"] > 80`, "Unusual motion detected" ∈ `detect_alerts(R)`. **Validates: Requirements REQ-2.2.3**

Property 11: For all readings `R` where `R["Sound"] ≤ 85`, "sound" does not appear in `detect_alerts(R)`. **Validates: Requirements REQ-2.2.4**

Property 12: For all readings `R` where `R["Sound"] > 85`, "Abnormal sound level detected" ∈ `detect_alerts(R)`. **Validates: Requirements REQ-2.2.4**

Property 13: For all readings `R` where `R["Humidity"] ≤ 75`, "humidity" does not appear in `detect_alerts(R)`. **Validates: Requirements REQ-2.2.5**

Property 14: For all readings `R` where `R["Humidity"] > 75`, "High humidity detected" ∈ `detect_alerts(R)`. **Validates: Requirements REQ-2.2.5**

Property 15: For all readings `R` where all four sensors are within their thresholds, `detect_alerts(R)` = `[]`. **Validates: Requirements REQ-2.2.7**

Property 16: For all incidents `I` saved to the database, `I["Risk"]` = `classify_risk(I["Alerts"].split(", "))` — risk level is consistent with alert content. **Assumption:** This reconstruction is valid only because none of the four alert messages defined in detect_alerts() contain the separator substring comma-space. If new alerts are added that contain this substring, the split would produce incorrect fragments and this property would need revision. **Validates: Requirements REQ-2.4.2**

Property 17: For all incidents `I` saved to the database, if `I["Alerts"]` is non-empty, `I["Alerts"]` contains at least one message that `detect_alerts()` would generate for the same sensor values. **Validates: Requirements REQ-2.4.1**

Property 18: `load_incidents()` returns a DataFrame with exactly 8 columns in this order: ID, Time, Risk, Alerts, Temperature, Motion, Sound, Humidity. **Validates: Requirements REQ-2.6.6**

Property 19: For all incidents returned by `load_incidents()`, `ID[i] > ID[i+1]` (descending order by ID). **Validates: Requirements REQ-2.6.5**

Property 20: At any point after initialization, `st.session_state.readings` contains exactly 4 keys: "Temperature", "Motion", "Sound", "Humidity". **Validates: Requirements REQ-2.5.2**

Property 21: For all entries `H` in `st.session_state.history`, `H` contains exactly 5 keys: "Time", "Temperature", "Motion", "Sound", "Humidity". **Validates: Requirements REQ-2.5.3**

Property 22: For all entries `I` in `st.session_state.incident_history`, `I` contains exactly 7 keys: "Time", "Risk", "Alerts", "Temperature", "Motion", "Sound", "Humidity". **Validates: Requirements REQ-2.5.4**

Property 23: `len(st.session_state.history) ≥ len(st.session_state.incident_history)` — not every reading generates an incident, but every incident corresponds to a reading. **Validates: Requirements REQ-2.4.4**

## Error Handling

> Note: This section covers both deployment architecture context and error handling. Deployment configuration is documented here because it directly determines which error conditions are possible.

### 8. Deployment Architecture

#### 8.1 Local Development (Windows)

```
c:\Users\My Pc\Desktop\HalloweenGuardianAI-Learning\
├── app.py                      ← Streamlit application
├── guardian_incidents.db       ← SQLite database (persistent)
├── requirements.txt            ← Pinned dependencies
└── ...

Command: streamlit run app.py
Port: 8501 (default)
Database: Persists across runs
Session: Isolated per browser tab
```

#### 8.2 Streamlit Community Cloud (Linux)

```
Deployment URL: https://bn3edyldc3senqyre4yhnn.streamlit.app
Platform: Streamlit Cloud (managed Linux container)
Python version: 3.12.10 (matches local)
Database: Ephemeral (resets on dyno restart)
Session: Isolated per user (Streamlit's built-in session management)
Resource limits: Streamlit Cloud free tier (RAM/CPU constraints)
```

**Key differences from local:**
- Database file is recreated on every deployment or dyno restart
- Filesystem is read-only except for `/tmp` and application directory
- Session state persists within a single user session but not across deployments

#### 8.3 Dependency Management

**File:** `requirements.txt`

```
streamlit==1.67.0
pandas==3.1.1
plotly==7.1.0
```

**Rationale for pinned versions:**
- `streamlit==1.67.0`: Specific version tested; newer versions may change `plotly_chart()` API
- `pandas==3.1.1`: Matches local development; uses `StringDtype` by default (documented behavior)
- `plotly==7.1.0`: Compatible with Streamlit 1.67.0's Plotly integration

**Standard library dependencies (not in requirements.txt):**
- `sqlite3` (built-in)
- `random` (built-in)
- `datetime` (built-in)

**Update policy:** Do not upgrade without testing (documented in tech.md steering file).

### 9. Error Handling and Edge Cases

#### 9.1 Current Error Handling

**Database errors:** Not handled; application crashes if SQLite operations fail (see improvement #5.1).

**Missing session state keys:** Assumes initialization block executed successfully; no defensive checks (see improvement #5.2).

**Invalid sensor readings:** Not validated; assumes `generate_readings()` always produces valid integers (see improvement #5.3).

**Empty data structures:**
- `load_incidents()` with empty table: Returns empty DataFrame → `if not incidents.empty` branch handles correctly
- `st.session_state.history` empty: `if st.session_state.history` branch handles correctly
- `detect_alerts()` with no alerts: Returns `[]` → handled correctly by all consuming code

#### 9.2 Edge Cases

**Boundary threshold values:**
- Temperature = 45: Does NOT trigger alert (threshold is `> 45`)
- Motion = 80: Does NOT trigger alert (threshold is `> 80`)
- Sound = 85: Does NOT trigger alert (threshold is `> 85`)
- Humidity = 75: Does NOT trigger alert (threshold is `> 75`)

**Multiple simultaneous alerts:**
- All four sensors exceed thresholds: All four alerts generated, risk = HIGH (temperature/humidity present)
- Only motion + sound exceed: Both alerts generated, risk = MEDIUM

**Risk classification with malformed alerts:**
- Alert contains "TEMPERATURE" (uppercase): Still classifies as HIGH (case-insensitive match)
- Alert contains "temp" but not "temperature": Classifies as MEDIUM (keyword match required)

**Large datasets:**
- Session history with 1000+ entries: Line chart may render slowly; table displays all rows (see improvement #5.9)
- Database with 10,000+ incidents: Pie chart and table still render (SQLite handles efficiently)

**Concurrent access (Streamlit Cloud):**
- Multiple users: Each has isolated session state; database shared across all users
- Database locking: SQLite handles locking automatically; writes are serialized

## Testing Strategy

### 10. Testing Strategy

#### 10.1 Unit Testing (Proposed)

See requirements section 5.5 for detailed unit test coverage proposal.

**Key functions to test:**
- `classify_risk()`: All risk levels, edge cases, case sensitivity
- `detect_alerts()`: Boundary values, multiple alerts, no alerts
- `generate_readings()`: Output format, range validity (requires statistical testing or seeding)

**Test framework:** Python `unittest` or `pytest`

**Current status:** No automated tests exist; all testing is manual.

#### 10.2 Manual Testing Checklist

**Sensor generation:**
- [ ] Click "Generate New Sensor Readings" 10 times → all metrics update each time
- [ ] Check sensor history table → 10 rows with timestamps
- [ ] Check line chart → visible trends for all four sensors

**Alert detection:**
- [ ] Generate readings until Temperature > 45 → verify "High temperature detected" appears
- [ ] Generate readings until Motion > 80 → verify "Unusual motion detected" appears
- [ ] Generate readings until Sound > 85 → verify "Abnormal sound level detected" appears
- [ ] Generate readings until Humidity > 75 → verify "High humidity detected" appears
- [ ] Verify risk badge shows 🔴 HIGH when temperature or humidity alerts fire
- [ ] Verify risk badge shows 🟠 MEDIUM when only motion or sound alerts fire

**Incident recording:**
- [ ] Generate readings until alerts appear → verify incident appears in Incident History Dashboard
- [ ] Check database directly (SQLite client) → verify row inserted with correct values
- [ ] Verify metric cards show incremented counts

**Filtering:**
- [ ] Select "HIGH" in filter → verify only HIGH risk incidents shown
- [ ] Select "MEDIUM" in filter → verify only MEDIUM risk incidents shown
- [ ] Select "ALL" → verify all incidents shown

**Downloads:**
- [ ] Download Sensor History CSV → verify file contains all session readings with correct headers
- [ ] Download Incident Report TXT → verify file contains current readings and alerts
- [ ] Download Incident History CSV with "HIGH" filter → verify file contains only HIGH risk incidents

**Visual regression:**
- [ ] Verify gradient background renders correctly
- [ ] Verify orange headers and metric card styling
- [ ] Verify sidebar dark background
- [ ] Verify button hover states

---

### 11. Future Extension Points

This section identifies areas where the architecture could be extended without major refactoring.

#### 11.1 Configurable Thresholds

**Current state:** Thresholds are hard-coded in `detect_alerts()`.

**Extension path:**
1. Add a "Settings" section in sidebar with `st.number_input()` for each threshold
2. Store thresholds in `st.session_state.thresholds`
3. Pass thresholds as parameter to `detect_alerts(data, thresholds=default_thresholds)`
4. Optionally persist user thresholds in a new SQLite table `settings(key, value)`

**Compatibility:** Existing incident records remain valid; new incidents use updated thresholds.

#### 11.2 Real Sensor Integration

**Current state:** Readings are randomly generated.

**Extension path:**
1. Create a new function `read_real_sensors() → dict` that queries hardware APIs or reads from serial port
2. Add a configuration toggle: `USE_REAL_SENSORS = True/False`
3. Replace `generate_readings()` call with conditional: `read_real_sensors() if USE_REAL_SENSORS else generate_readings()`

**Compatibility:** All downstream code (alerts, risk, UI) works unchanged; only data source differs.

#### 11.3 Historical Data Export and Import

**Current state:** Database is ephemeral on cloud; no backup mechanism.

**Extension path:**
1. Add "Export All Data" button that creates a JSON or CSV dump of `load_incidents()`
2. Add "Import Data" file uploader that parses JSON/CSV and inserts rows via `save_incident()`
3. Store exports in Streamlit session storage or allow user download

**Use case:** Preserve incident data across deployments; share datasets between users.

#### 11.4 Advanced Analytics

**Current state:** Line chart and pie chart only.

**Extension path:**
1. Add statistical summaries: mean, median, std dev per sensor
2. Add correlation matrix: which sensors tend to alert together
3. Add time-series forecasting: predict next reading (requires ML library)

**Compatibility:** Extend existing "Advanced Sensor Analytics" section without altering previous sections.

#### 11.5 Multi-Page Application

**Current state:** Single-page scrolling layout.

**Extension path:**
1. Use Streamlit's `st.navigation()` or `st.sidebar.radio()` to create page tabs: "Dashboard", "History", "Settings", "About"
2. Split current sections across pages
3. Maintain shared session state across pages

**Benefit:** Reduced scroll depth; faster initial render; clearer information hierarchy.

---

**Document Version:** 1.0  
**Author:** Kiro AI (Fast Task Workflow)  
**Date:** 2025-01-28  
**Status:** Draft for Review
