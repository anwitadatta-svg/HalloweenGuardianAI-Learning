import streamlit as st
import random
import pandas as pd
import plotly.express as px
from datetime import datetime
import sqlite3

st.set_page_config(
    page_title="Halloween Guardian AI",
    page_icon="🎃",
    layout="wide"
)
# SQLite Database Setup
def init_database():
    try:
        conn = sqlite3.connect("guardian_incidents.db")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                time TEXT,
                risk TEXT,
                alerts TEXT,
                temperature INTEGER,
                motion INTEGER,
                sound INTEGER,
                humidity INTEGER
            )
        """)

        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        import sys
        print(f"Database init error: {e}", file=sys.stderr)
        return False


def save_incident(incident):
    try:
        conn = sqlite3.connect("guardian_incidents.db")

        conn.execute("""
            INSERT INTO incidents
            (time, risk, alerts, temperature, motion, sound, humidity)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            incident["Time"],
            incident["Risk"],
            incident["Alerts"],
            incident["Temperature"],
            incident["Motion"],
            incident["Sound"],
            incident["Humidity"]
        ))

        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        import sys
        print(f"Database save error: {e}", file=sys.stderr)
        st.warning("⚠️ This incident could not be saved to the database. It remains in session history.")


def load_incidents():
    try:
        conn = sqlite3.connect("guardian_incidents.db")

        df = pd.read_sql_query("""
            SELECT
                id AS ID,
                time AS Time,
                risk AS Risk,
                alerts AS Alerts,
                temperature AS Temperature,
                motion AS Motion,
                sound AS Sound,
                humidity AS Humidity
            FROM incidents
            ORDER BY id DESC
        """, conn)

        conn.close()
        return df
    except sqlite3.Error as e:
        import sys
        print(f"Database load error: {e}", file=sys.stderr)
        return pd.DataFrame()


_db_init_ok = init_database()
st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,
        #100b1d,
        #21112c,
        #101827
    );
    color: white;
}

h1, h2, h3 {
    color: #ff8c32 !important;
    font-weight: 700;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #291a38, #172235);
    border: 1px solid #ff8c32;
    padding: 20px;
    border-radius: 15px;
}

[data-testid="stMetricValue"] {
    color: #ffad42 !important;
}

[data-testid="stSidebar"] {
    background-color: #171020;
}

.stButton > button {
    background: linear-gradient(90deg, #ff6b00, #ff9d00);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: bold;
    padding: 10px 20px;
}

.stButton > button:hover {
    background: #ff4500;
    color: white;
    border: 1px solid white;
}

.stDownloadButton > button {
    background-color: #29203b;
    color: white;
    border: 1px solid #ff8c32;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)

# Initialize application data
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

if "db_available" not in st.session_state:
    st.session_state.db_available = True

def generate_readings():
    return {
        "Temperature": random.randint(18, 65),
        "Motion": random.randint(0, 100),
        "Sound": random.randint(0, 100),
        "Humidity": random.randint(20, 90)
    }

def classify_risk(alerts):
    """Single source of truth for risk level.
    HIGH  – temperature or humidity alert fired.
    MEDIUM – motion or sound alert fired (but not temperature/humidity).
    LOW   – no alerts.
    """
    if not alerts:
        return "LOW"
    alert_text = " ".join(a.lower() for a in alerts)
    if "temperature" in alert_text or "humidity" in alert_text:
        return "HIGH"
    return "MEDIUM"

def detect_alerts(data):
    alerts = []

    if data["Temperature"] > 45:
        alerts.append("High temperature detected")

    if data["Motion"] > 80:
        alerts.append("Unusual motion detected")

    if data["Sound"] > 85:
        alerts.append("Abnormal sound level detected")

    if data["Humidity"] > 75:
        alerts.append("High humidity detected")

    return alerts

# Sidebar
st.sidebar.title("🎃 Control Center")

if st.sidebar.button("Generate New Sensor Readings"):
    st.session_state.readings = generate_readings()

    st.session_state.history.append({
        "Time": datetime.now().strftime("%H:%M:%S"),
        **st.session_state.readings
    })
    # Record detected incidents
    new_alerts = detect_alerts(st.session_state.readings)

    if new_alerts:
        incident_risk = classify_risk(new_alerts)

        incident_record = {
            "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Risk": incident_risk,
            "Alerts": ", ".join(new_alerts),
            **st.session_state.readings
        }

        st.session_state.incident_history.append(incident_record)
        if st.session_state.get("db_available", True):
            save_incident(incident_record)



# Current sensor data
data = st.session_state.readings
alerts = detect_alerts(data)

st.title("🎃 Halloween Guardian AI")
st.caption("Intelligent Event Monitoring System")

if not _db_init_ok:
    st.error("⚠️ Database unavailable. Incident history will not be saved this session.")
    st.session_state.db_available = False

# Metrics
c1, c2, c3, c4 = st.columns(4)

c1.metric("Temperature", f'{data["Temperature"]} °C')
c2.metric("Motion", f'{data["Motion"]}%')
c3.metric("Sound", f'{data["Sound"]}%')
c4.metric("Humidity", f'{data["Humidity"]}%')

st.divider()

# Monitoring chart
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
st.divider()

# Security alerts
st.header("🚨 Security Alerts")

if alerts:
    for alert in alerts:
        st.warning(alert)
else:
    st.success("No unusual activity detected.")

st.divider()

# Guardian analysis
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
# Guardian Intelligence Engine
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

    st.write(
        "1. Verify the unusual sensor readings."
    )
    st.write(
        "2. Check the monitoring area."
    )
    st.write(
        "3. Review the incident history."
    )
    st.write(
        "4. Contact the responsible safety personnel "
        "if a real hazard is confirmed."
    )

else:
    risk_level = "LOW"
    st.success("🟢 Low Risk – No unusual activity detected.")

    st.write(
        "All current sensor readings are within "
        "the configured monitoring limits."
    )

st.caption(
    "Risk classification is rule-based and uses simulated "
    "sensor data. It is not a validated safety assessment."
)

st.divider()

# Reading history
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
    st.caption("The file will download to your browser's default download location.")
else:
    st.info("Generate new readings to create sensor history.")

st.divider()

# Incident report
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
st.caption("The file will download to your browser's default download location.")

st.info("Demo mode: Sensor readings are simulated.")
# Advanced Sensor Analytics
st.divider()
st.header("📈 Advanced Sensor Analytics")

if st.session_state.history:

    analytics_df = pd.DataFrame(
        st.session_state.history
    )

    sensor_columns = [
        "Temperature",
        "Motion",
        "Sound",
        "Humidity"
    ]

    available_columns = [
        col for col in sensor_columns
        if col in analytics_df.columns
    ]

    if available_columns:
        st.subheader("Sensor Trend Analysis")

        st.line_chart(
            analytics_df[available_columns]
        )

        st.subheader("Recent Sensor Readings")

        st.dataframe(
            analytics_df.tail(10),
            use_container_width=True
        )

    else:
        st.info("Sensor columns are not available.")

else:
    st.info(
        "Generate sensor readings to view analytics."
    )
    # Incident History Dashboard
st.divider()
st.header("🚨 Incident History Dashboard")

incidents = load_incidents()

if not incidents.empty:
    incident_df = pd.DataFrame(incidents)

    total = len(incident_df)
    high = (incident_df["Risk"] == "HIGH").sum()
    medium = (incident_df["Risk"] == "MEDIUM").sum()
    low = (incident_df["Risk"] == "LOW").sum()

    m1, m2, m3 = st.columns(3)

    m1.metric("Total Incidents", total)
    m2.metric("High Risk", int(high))
    m3.metric("Medium Risk", int(medium))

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
    st.subheader("Incident Records")
    # Smart Incident Filtering
    st.markdown("### 🔍 Filter Incidents")

    risk_filter = st.selectbox(
    "Select Risk Level",
    ["ALL", "HIGH", "MEDIUM", "LOW"]
    )

    if risk_filter == "ALL":
        filtered_df = incident_df.copy()
    else:
        filtered_df = incident_df[
            incident_df["Risk"] == risk_filter
    ]

    st.dataframe(
        filtered_df,
        use_container_width=True
    )

    incident_csv = filtered_df.to_csv(index=False)

    st.download_button(
        "📥 Download Incident History",
        data=incident_csv,
        file_name="guardian_incident_history.csv",
        mime="text/csv"
    )
    st.caption("The file will download to your browser's default download location.")

else:
    st.info(
        "No incidents recorded yet. Generate new sensor readings to begin."
    )
    
