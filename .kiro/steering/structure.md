---
inclusion: always
---

# Halloween Guardian AI — Structure

## Project layout

```
HalloweenGuardianAI-Learning/
├── .kiro/
│   └── steering/           ← Kiro steering files (this directory)
│       ├── product.md
│       ├── tech.md
│       └── structure.md
├── .git/
├── screenshots/            ← Empty placeholder folder (.gitkeep only)
├── __pycache__/            ← Auto-generated, excluded from Git
├── app.py                  ← Entire application (single file)
├── requirements.txt        ← Pinned dependencies
├── README.md               ← Project description and demo links
├── .gitignore              ← Excludes guardian_incidents.db
├── guardian_incidents.db   ← SQLite database (auto-created, gitignored)
└── *.png                   ← Screenshot images (8 files, stored in project root)
```

## Single-file architecture

The entire application lives in `app.py`. There are no modules, packages, subdirectories, or separate config files. This is intentional for a learning project — keep everything visible in one place.

Do not split `app.py` into multiple files unless specifically asked to refactor the architecture.

## Function organisation in `app.py`

Functions are defined in this order, before the Streamlit page code runs:

1. `init_database()` — creates the SQLite table if it does not exist
2. `save_incident(incident)` — inserts one incident row
3. `load_incidents()` — reads all rows, returns a DataFrame ordered by id DESC
4. `generate_readings()` — returns a dict of four random sensor values
5. `classify_risk(alerts)` — **single source of truth** for risk level; returns "HIGH", "MEDIUM", or "LOW"
6. `detect_alerts(data)` — checks four thresholds and returns a list of alert strings

`classify_risk()` is the authoritative risk function. It must be the only place that determines risk level. The sidebar and the Guardian Intelligence Engine both call it — never duplicate this logic inline.

## Page section order

The Streamlit page renders top to bottom in this fixed order:

1. Title and caption
2. Four metric cards (Temperature, Motion, Sound, Humidity)
3. Divider
4. Sensor Monitoring — bar chart
5. Security Alerts — warnings or green success
6. Guardian AI Analysis — written explanation
7. Guardian Intelligence Engine — risk badge and recommended actions
8. Sensor History — table and CSV download
9. Incident Report — text file download
10. Advanced Sensor Analytics — line chart and recent readings table
11. Incident History Dashboard — metrics, pie chart, filter, table, CSV download

Do not reorder these sections without being asked.

## Risk classification rules

These are the exact thresholds defined in `detect_alerts()`:

| Sensor | Threshold | Alert message |
|---|---|---|
| Temperature | > 45 °C | "High temperature detected" |
| Motion | > 80 % | "Unusual motion detected" |
| Sound | > 85 % | "Abnormal sound level detected" |
| Humidity | > 75 % | "High humidity detected" |

Risk level from `classify_risk()`:

| Condition | Risk |
|---|---|
| No alerts | LOW |
| Any alert contains "temperature" or "humidity" | HIGH |
| Any other alert (motion or sound only) | MEDIUM |

## Naming conventions

- Functions: `snake_case`
- Variables: `snake_case`
- Session state keys: lowercase single words — `readings`, `history`, `incident_history`
- Database columns: lowercase — `time`, `risk`, `alerts`, `temperature`, `motion`, `sound`, `humidity`
- DataFrame column names (from SQL): title case — `Time`, `Risk`, `Alerts`, `Temperature`, `Motion`, `Sound`, `Humidity`

## Styling rules

All custom CSS is in one `st.markdown()` block near the top of `app.py`. It targets:

- `.stApp` — dark gradient background
- `h1, h2, h3` — orange (`#ff8c32`)
- `[data-testid="stMetric"]` — bordered card style
- `[data-testid="stSidebar"]` — dark sidebar
- `.stButton > button` — orange gradient buttons
- `.stDownloadButton > button` — dark with orange border

Do not add inline styles or additional `st.markdown()` CSS blocks. Extend the existing block only.

## Screenshots

PNG screenshots are stored in the **project root**, not in the `screenshots/` folder. The `screenshots/` folder exists as a placeholder with `.gitkeep` only. The README links to images by their root-level names. This inconsistency is known — do not move images unless specifically asked.
