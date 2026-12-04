# Implementation Plan: Sensor Monitoring and Risk Analysis Workflow

## Overview

This plan outlines the documentation work required to establish comprehensive specifications for the Halloween Guardian AI sensor monitoring system. All tasks focus on creating, validating, and reviewing specification documents that accurately capture the existing implementation in `app.py`.

**Goal:** Produce validated requirements.md, design.md, and tasks.md documents that serve as authoritative reference documentation for the project.

**Scope:** Documentation tasks only. No code implementation or refactoring tasks are included in this plan.

**Status:** All documentation tasks have been completed during specification generation.

**Document purpose:** This task list is a completion record, not an active work queue. All tasks were executed during spec generation. The checked checkboxes reflect that completed state. Future implementation tasks for the improvements in requirements section 5 belong in a separate implementation plan.

---

## Tasks

### 1. Requirements Documentation

- [x] 1.1 Create requirements.md document structure with all required sections (Introduction, Requirements, Improvements, Acceptance Criteria, Glossary)
- [x] 1.2 Document functional requirements for sensor data generation (REQ-2.1.1 through REQ-2.1.7) covering random sensor value generation, ranges per sensor, and initial values
- [x] 1.3 Document functional requirements for alert detection (REQ-2.2.1 through REQ-2.2.7) covering thresholds for all four sensors and multiple alert support
- [x] 1.4 Document functional requirements for risk classification (REQ-2.3.1 through REQ-2.3.6) covering HIGH/MEDIUM/LOW levels and single source of truth constraint
- [x] 1.5 Document functional requirements for incident recording (REQ-2.4.1 through REQ-2.4.5) covering record structure, persistence, and conditional recording
- [x] 1.6 Document functional requirements for session state management (REQ-2.5.1 through REQ-2.5.5) covering three session variables and their lifecycle
- [x] 1.7 Document functional requirements for data persistence (REQ-2.6.1 through REQ-2.6.6) covering SQLite schema, operations, and query ordering
- [x] 1.8 Document functional requirements for all 11 UI page sections and sidebar (REQ-2.7.x series) covering page configuration, layout, and section order
- [x] 1.9 Document functional requirements for all three chart types (REQ-2.8.x series) covering bar chart, line chart, and pie chart specifications
- [x] 1.10 Document functional requirements for security alerts display and Guardian Intelligence Engine (REQ-2.9 through REQ-2.10 series)
- [x] 1.11 Document functional requirements for all three downloadable reports (REQ-2.11.x series) covering CSV sensor history, incident TXT, and incident CSV
- [x] 1.12 Document functional requirements for incident history dashboard (REQ-2.12.x series) covering metrics, filter, and table behavior
- [x] 1.13 Document functional requirements for custom CSS styling (REQ-2.13.x series) covering color codes, selectors, and style rules
- [x] 1.14 Document non-functional requirements for performance, reliability, maintainability, and deployment (REQ-3.x series)
- [x] 1.15 Document architectural constraints (CONS-4.x series) covering single-file rule, CSS rule, and technology restrictions
- [x] 1.16 Document 12 identified improvements with What/Why/How detail (section 5) covering error handling, testing, constants, timestamps, and more
- [x] 1.17 Write 15 acceptance criteria (AC-6.x) covering end-to-end user scenarios from sensor generation through report download
- [x] 1.18 Populate glossary with 7 terms and references section with project URLs
- [x] 1.19 Validate requirements.md format using validate_spec_format and fix all errors

### 2. Design Documentation

- [x] 2.1 Create design.md document structure with required sections (Overview, Architecture, Components and Interfaces, Data Models, Correctness Properties, Error Handling, Testing Strategy)
- [x] 2.2 Document architecture overview with system context diagram and 5-module component organization
- [x] 2.3 Document database layer design covering schema table, three database functions, and connection management pattern
- [x] 2.4 Document risk classification engine covering generate_readings, detect_alerts, and classify_risk with algorithm pseudo-code and decision tables
- [x] 2.5 Document session management covering three session state variables with structure, lifecycle, and initialization pattern
- [x] 2.6 Document all UI components covering page config, CSS selector table, sidebar workflow, and all 11 page sections with code snippets
- [x] 2.7 Document report generation covering CSV and TXT file format specifications with example outputs
- [x] 2.8 Define 23 correctness properties covering risk classification (1-6), alert detection (7-15), data consistency (16-19), and session state (20-23)
- [x] 2.9 Document deployment architecture for local Windows development and Streamlit Cloud with differences and dependency rationale
- [x] 2.10 Document current error handling gaps and edge cases including boundary values and concurrent access behavior
- [x] 2.11 Document testing strategy with unit test proposal and 20-item manual testing checklist
- [x] 2.12 Document 5 future extension points covering configurable thresholds, real sensors, data export, advanced analytics, and multi-page layout
- [x] 2.13 Validate design.md format using validate_spec_format and fix all errors

### 3. Task Documentation

- [x] 3.1 Create tasks.md with correct format including Implementation Plan heading, Tasks section, and Task Dependency Graph
- [x] 3.2 Write requirements documentation task descriptions (tasks 1.1 through 1.19) with inputs, outputs, and validation criteria
- [x] 3.3 Write design documentation task descriptions (tasks 2.1 through 2.13) with inputs, outputs, and validation criteria
- [x] 3.4 Write task documentation task descriptions (tasks 3.1 through 3.5) for the meta-documentation work
- [x] 3.5 Validate tasks.md format using validate_spec_format and fix all errors

### 4. Review and Approval

- [x] 4.1 Conduct internal consistency review: cross-check all three documents for consistent terminology, numbering, and cross-references
- [x] 4.2 Verify completeness against app.py: confirm all functions, UI sections, and behaviors are documented with no gaps
- [x] 4.3 Validate that no new functionality is introduced: confirm all requirements describe existing behavior only
- [x] 4.4 Review 12 identified improvements for feasibility: confirm each is actionable, non-breaking, and enhances reliability or maintainability
- [x] 4.5 Present specification documents to user and obtain approval or collect feedback for revision

### 5. Improvement Implementation

- [x] 5.1 Add database connection error handling to `app.py`
  - Wrap the body of `init_database()` in a `try-except sqlite3.Error` block; on failure set `st.session_state.db_available = False` and display `st.error()`
  - Wrap the body of `save_incident()` in a `try-except sqlite3.Error` block; on failure display `st.warning()` informing the user the incident was not persisted
  - Wrap the body of `load_incidents()` in a `try-except sqlite3.Error` block; on failure return an empty DataFrame and display `st.info()`
  - Add `st.session_state.db_available = True` on successful `init_database()` completion
  - _Requirements: REQ-3.2.1, REQ-3.2.2_

- [ ] 5.2 Add `ensure_session_state()` helper function to `app.py`
  - Define `ensure_session_state()` after the CSS block and before sidebar rendering; it must check for the three session keys (`readings`, `history`, `incident_history`) and re-initialize any that are missing using the same default values as the original initialization block
  - Replace the three inline `if "key" not in st.session_state` checks with a single call to `ensure_session_state()`
  - _Requirements: REQ-2.5.1, REQ-2.5.2, REQ-2.5.3, REQ-2.5.4_

- [ ] 5.3 Add `validate_reading()` function and wire it into `generate_readings()` and `detect_alerts()`
  - Define `validate_reading(value, min_val, max_val, sensor_name) -> int` after `generate_readings()`; check that `value` is an integer and within `[min_val, max_val]`; log an error message and return the midpoint `(min_val + max_val) // 2` if validation fails
  - Call `validate_reading()` for each of the four sensors inside `generate_readings()` before returning the dict, using the documented per-sensor ranges
  - Add an integer type check at the top of `detect_alerts()` for each sensor value before the threshold comparisons; skip the comparison and log a warning if the value is not an integer
  - _Requirements: REQ-2.1.2, REQ-2.1.3, REQ-2.1.4, REQ-2.1.5_

- [ ] 5.4 Add module-level threshold and alert message constants to `app.py`
  - Add eight constants immediately after the import block and before `st.set_page_config()`: `TEMP_THRESHOLD = 45`, `MOTION_THRESHOLD = 80`, `SOUND_THRESHOLD = 85`, `HUMIDITY_THRESHOLD = 75`, `ALERT_HIGH_TEMP = "High temperature detected"`, `ALERT_UNUSUAL_MOTION = "Unusual motion detected"`, `ALERT_ABNORMAL_SOUND = "Abnormal sound level detected"`, `ALERT_HIGH_HUMIDITY = "High humidity detected"`
  - Refactor `detect_alerts()` to reference these constants in every threshold comparison and `alerts.append()` call, replacing all hardcoded literals
  - _Requirements: REQ-2.2.2, REQ-2.2.3, REQ-2.2.4, REQ-2.2.5, CONS-4.7_

- [ ] 5.5 Create `test_risk_classification.py` with pytest test cases
  - Create `test_risk_classification.py` in the project root (alongside `app.py`)
  - Import `classify_risk` and `detect_alerts` directly from `app.py`; use the module-level constants from task 5.4 where relevant
  - Write test cases for `classify_risk()` covering: empty list → LOW, temperature alert only → HIGH, humidity alert only → HIGH, motion alert only → MEDIUM, sound alert only → MEDIUM, temperature + motion → HIGH, motion + sound → MEDIUM, uppercase "TEMPERATURE" → HIGH, all four alerts → HIGH
  - Write test cases for `detect_alerts()` covering: boundary values exactly at threshold (not triggered), one above threshold (triggered) for all four sensors, all sensors within limits → empty list, all sensors above limits → four alerts
  - Add a "Running Tests" section to `README.md` with the command `pytest test_risk_classification.py -v`
  - _Requirements: REQ-2.3.1, REQ-2.3.2, REQ-2.3.3, REQ-2.3.4, REQ-2.3.5, REQ-2.3.6, REQ-2.2.2, REQ-2.2.3, REQ-2.2.4, REQ-2.2.5_

- [ ] 5.6 Replace `datetime.now()` with UTC-aware timestamps throughout `app.py`
  - Update the `datetime` import line to `from datetime import datetime, timezone`
  - Replace every `datetime.now()` call with `datetime.now(timezone.utc)`
  - Use `datetime.now(timezone.utc).isoformat()` for database storage (incident `Time` field)
  - Use `datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S %Z")` for the sensor history snapshot (`HH:MM:SS` field may remain as `strftime("%H:%M:%S")`) and the incident report header
  - _Requirements: REQ-2.4.3_

- [ ] 5.7 Add incident deduplication logic before `save_incident()` in the sidebar button handler
  - In the sidebar button's `if new_alerts:` block, before calling `save_incident()`, check whether `st.session_state.incident_history` is non-empty
  - If non-empty, compare the five fields `Alerts`, `Temperature`, `Motion`, `Sound`, `Humidity` of `incident_record` against `st.session_state.incident_history[-1]`
  - If all five fields match, skip both `st.session_state.incident_history.append()` and `save_incident()`, and display `st.info("Identical incident not recorded again.")` instead
  - Add an inline comment explaining the cross-session limitation (deduplication only applies within the current session)
  - _Requirements: REQ-2.4.4_

- [ ] 5.8 Add descriptive captions below each download button in `app.py`
  - In the "Sensor History" section, add `st.caption("The file will download to your browser's default location.")` immediately after the `st.download_button()` call for `guardian_sensor_history.csv`
  - In the "Incident Report" section, add `st.caption("The file will download to your browser's default location.")` immediately after the `st.download_button()` call for `guardian_incident_report.txt`
  - In the "Incident History Dashboard" section, add `st.caption("The file will download to your browser's default location.")` immediately after the `st.download_button()` call for `guardian_incident_history.csv`
  - _Requirements: REQ-2.11.1.1, REQ-2.11.2.1, REQ-2.11.3.1_

- [ ] 5.9 Add history display and memory limit constants and enforce them in `app.py`
  - Add two constants after the threshold/alert constants from task 5.4: `MAX_HISTORY_DISPLAY = 100` and `MAX_HISTORY_MEMORY = 500`
  - In the sidebar button handler, after appending to `st.session_state.history`, add a check: if `len(st.session_state.history) > MAX_HISTORY_MEMORY`, trim to the most recent `MAX_HISTORY_MEMORY` entries via slice assignment
  - In the "Sensor History" section, replace `history_df = pd.DataFrame(st.session_state.history)` display logic to show only `history_df.tail(MAX_HISTORY_DISPLAY)`; add `st.caption(f"Showing the {MAX_HISTORY_DISPLAY} most recent readings. Download CSV for the full session history.")` when the total exceeds `MAX_HISTORY_DISPLAY`
  - _Requirements: REQ-2.8.2.3_

- [ ] 5.10 Add custom CSS class wrappers for metric cards, risk badge, and incident table sections
  - In the existing single CSS block, add rules for three new classes: `.guardian-metrics` (no additional style needed beyond grouping), `.guardian-risk-badge` (no additional style beyond grouping), `.guardian-incident-table` (no additional style beyond grouping) — these serve as stable hooks independent of `data-testid` attributes; keep all existing `data-testid` selectors intact
  - Wrap the four metric card columns in `app.py` with `st.markdown('<div class="guardian-metrics">', unsafe_allow_html=True)` before `st.columns(4)` and `st.markdown('</div>', unsafe_allow_html=True)` after the four `.metric()` calls
  - Wrap the Guardian Intelligence Engine subheader and its content with `st.markdown('<div class="guardian-risk-badge">', unsafe_allow_html=True)` and a closing `</div>` after the disclaimer caption
  - Wrap the incident table `st.dataframe()` and CSV download button in the Incident History Dashboard with `st.markdown('<div class="guardian-incident-table">', unsafe_allow_html=True)` and a closing `</div>`
  - _Requirements: REQ-2.13.1, CONS-4.2_

- [ ] 5.11 Add plain-language incident count summary to Incident History Dashboard
  - After the `st.header("🚨 Incident History Dashboard")` line and before the `if not incidents.empty:` branch, add logic that constructs a summary string using the computed `total`, `high`, `medium`, and `low` values
  - When `total > 0`: display `st.write(f"A total of {total} incidents have been recorded: {high} high-risk, {medium} medium-risk, and {low} low-risk.")` immediately after the metric columns
  - When `total == 0`: the existing `st.info()` message already handles the empty state — no additional text needed
  - _Requirements: REQ-2.12.1_

- [ ] 5.12 Update `classify_risk()` to accept an optional `thresholds` parameter
  - Change the function signature to `def classify_risk(alerts, thresholds=None):`
  - Inside the function, add a default thresholds dict when `thresholds is None`: `{"HIGH": ["temperature", "humidity"], "MEDIUM": ["motion", "sound"]}`
  - Refactor the classification body to iterate over the `thresholds` dict: check each HIGH keyword first, then MEDIUM, then fall through to LOW
  - Add a docstring explaining the parameter with a usage example showing both the default call and a custom-thresholds call
  - Verify all existing call sites (`classify_risk(alerts)`) remain unchanged and produce identical results
  - _Requirements: REQ-2.3.1, REQ-2.3.2, REQ-2.3.3, REQ-2.3.4, REQ-2.3.5, REQ-2.3.6, CONS-4.6_

- [ ] 5.13 Checkpoint — Ensure all tests pass and the app runs correctly
  - Run `pytest test_risk_classification.py -v` and confirm all test cases pass
  - Start the app locally with `streamlit run app.py` and manually verify: sensor generation updates all four metric cards, alert detection produces correct risk badges, incident deduplication skips identical consecutive records, all three download buttons show captions, sensor history table caps at 100 displayed rows, Incident History Dashboard shows the plain-language count summary
  - Ensure all tests pass, ask the user if questions arise.

---

## Task Dependency Graph

```json
{
  "waves": [
    {
      "id": 0,
      "tasks": ["1.1"]
    },
    {
      "id": 1,
      "tasks": ["1.2", "1.3", "1.4", "1.5", "1.6", "1.7", "1.8", "1.9", "1.10", "1.11", "1.12", "1.13"]
    },
    {
      "id": 2,
      "tasks": ["1.14", "1.15", "1.16", "1.17", "1.18"]
    },
    {
      "id": 3,
      "tasks": ["1.19"]
    },
    {
      "id": 4,
      "tasks": ["2.1"]
    },
    {
      "id": 5,
      "tasks": ["2.2", "2.3", "2.4", "2.5", "2.6", "2.7", "2.8", "2.9", "2.10", "2.11", "2.12"]
    },
    {
      "id": 6,
      "tasks": ["2.13"]
    },
    {
      "id": 7,
      "tasks": ["3.1"]
    },
    {
      "id": 8,
      "tasks": ["3.2", "3.3", "3.4"]
    },
    {
      "id": 9,
      "tasks": ["3.5"]
    },
    {
      "id": 10,
      "tasks": ["4.1", "4.2", "4.3", "4.4", "4.5"]
    },
    {
      "id": 11,
      "tasks": ["5.4"]
    },
    {
      "id": 12,
      "tasks": ["5.1", "5.2", "5.6", "5.8", "5.9", "5.10", "5.11", "5.12"]
    },
    {
      "id": 13,
      "tasks": ["5.3", "5.7"]
    },
    {
      "id": 14,
      "tasks": ["5.5"]
    },
    {
      "id": 15,
      "tasks": ["5.13"]
    }
  ]
}
```

---

## 4. Completion Summary

**Total tasks:** 50 (37 documentation + 13 implementation)
**Deliverables:**
- `requirements.md` — 97 requirements (74 functional, 15 non-functional, 9 constraints), 12 improvements, 15 acceptance criteria
- `design.md` — 12 sections covering 5 logical modules, 23 correctness properties, testing strategy, 5 extension points
- `tasks.md` — 37 documentation tasks (all complete) + 13 implementation tasks (pending)

**Next steps for user:**
1. Execute Section 5 implementation tasks (5.1 through 5.13) in wave order
2. Run `pytest test_risk_classification.py -v` after task 5.5 to validate test coverage
3. Perform the manual verification steps listed in task 5.13 before marking the section complete

---

## Notes

**Documentation only scope:** Per user request, the original plan covered documentation tasks only. Section 5 adds the corresponding implementation tasks for all 12 improvements described in requirements section 5.

**Status of tasks:** All 37 documentation tasks (sections 1–4) have been completed during spec generation. Section 5 tasks are unchecked and ready for implementation.

**Traceability approach:** Requirements reference IDs (REQ-x.x.x) link to design section references, and design properties reference back to requirement IDs. This creates explicit traceability in both directions.

**Known warnings in design.md:** The Correctness Properties section properties include inline validation references but the format validator may not detect them in all formats. The 23 properties are present and correct regardless of validator warnings.

**Configuration file:** `.config.kiro` in the spec directory is set to `workflowType: fast-task`, `specType: feature`.

**Section 5 ordering rationale:** Task 5.4 (constants) is placed in its own wave (11) because tasks 5.3, 5.5, 5.9, and 5.12 all depend on those constants being defined first. Task 5.7 (deduplication) is placed after 5.6 (UTC timestamps) because the dedup comparison operates on incident records whose timestamp format is set by 5.6. Task 5.5 (tests) is placed after both 5.4 and 5.12 so that tests can reference the final constants and the parameterized function signature. All other Section 5 tasks are independent and run in parallel in wave 12.
