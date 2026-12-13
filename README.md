# CyberShield AI

**An Intelligent Cybersecurity Threat Detection, Investigation and Response Platform Using Machine Learning and Explainable AI**

CyberShield AI is a defensive cybersecurity analytics platform designed to detect suspicious network activity, identify anomalies, calculate security risk, correlate events into incidents, support investigations and record simulated defensive responses.

## Key Features

- **Machine Learning Classification:** Random Forest-based classification of security events.
- **Anomaly Detection:** Isolation Forest-based identification of unusual activity.
- **Explainable AI:** SHAP TreeExplainer feature contributions for model predictions.
- **Risk Assessment:** Weighted risk scoring with LOW, MEDIUM, HIGH and CRITICAL severity levels.
- **Incident Correlation:** Rule-based correlation of related security events.
- **Investigation Reports:** Evidence-based incident summaries, MITRE ATT&CK associations and recommendations.
- **Threat Mapping:** MITRE ATT&CK technique associations.
- **Response Center:** Simulated defensive actions with database audit logging.
- **Interactive Dashboard:** React-based security operations dashboard.
- **Demo Center:** Six controlled cybersecurity demonstration scenarios.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript, Vite |
| Machine Learning | Scikit-learn, Random Forest |
| Anomaly Detection | Isolation Forest |
| Explainability | SHAP |
| Database | SQLite, SQLAlchemy |
| Visualization | Recharts |
| Testing | Pytest |
| API Documentation | FastAPI Swagger UI |

## Architecture

1. Security events enter through the API, CSV upload or demonstration scenarios.
2. The preprocessing pipeline converts event information into model features.
3. The trained classifier predicts the event category.
4. Isolation Forest evaluates anomalous behavior.
5. The risk engine calculates a risk score and severity.
6. The correlation engine associates related events with incidents.
7. SHAP provides feature-level model explanations.
8. The investigation module generates evidence-based reports.
9. Simulated defensive actions are stored in the audit database.
10. The React dashboard displays the results.

## Demonstration Scenarios

- NORMAL
- BRUTE_FORCE
- PORT_SCAN
- DOS
- SUSPICIOUS_LOGIN
- DATA_EXFILTRATION

These scenarios are controlled demonstrations and are not real network attacks.

## MITRE ATT&CK Associations

| Event Category | Technique |
|---|---|
| BRUTE_FORCE | T1110 – Brute Force |
| PORT_SCAN | T1046 – Network Service Discovery |
| DOS | T1498 – Network Denial of Service |
| DATA_EXFILTRATION | T1041 – Exfiltration Over C2 Channel |
| SUSPICIOUS_LOGIN | T1078 – Valid Accounts |

Associations are potential mappings and require analyst validation and supporting telemetry.

## Requirements

- Windows 10/11
- Python 3.11
- Node.js 20 or newer
- VS Code

## Installation and Setup

### 1. Clone the repository

```powershell
git clone YOUR_GITHUB_REPOSITORY_URL
cd CyberShield-AI
```

Replace the placeholder with your actual repository URL.

### 2. Set up the backend

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

### 3. Train the machine learning models

```powershell
python -m scripts.train_models
```

### 4. Start the backend

```powershell
python -m uvicorn backend.main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

Health endpoint: http://127.0.0.1:8000/health

### 5. Set up the frontend

Open a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## Testing

Run backend tests from the repository root:

```powershell
python -m pytest -v
```

Build the frontend:

```powershell
cd frontend
npm run build
```

## Model Training and Dataset Disclosure

The included model training generator uses **synthetic demonstration data**.

The reported training metrics demonstrate model behavior on this generated dataset. They must not be interpreted as real-world cybersecurity detection performance.

For further academic validation, prepare a licensed public benchmark such as CICIDS2017 or UNSW-NB15. Map its original columns to the CyberShield feature schema and document preprocessing, class distribution, train/test separation and evaluation methodology.

The `label` column is the training target and must never be included as an inference feature.

## Event CSV Schema

Required columns:

- `source_ip`
- `destination_ip`

Optional supported columns:

`event_id, timestamp, source_port, destination_port, protocol, connection_duration, packets, bytes_sent, bytes_received, failed_logins, login_hour, new_device, unusual_location, request_rate, data_transfer_rate, connection_frequency, user_activity_score`

Use ISO 8601 timestamps. Boolean fields should use `true`/`false` or `1`/`0`.

## Project Limitations

- Synthetic training data is intended for functional demonstration, not real-world validation.
- Anomaly scores indicate unusual behavior, not proof of malicious activity.
- Event correlation is rule-based.
- MITRE ATT&CK associations require analyst validation.
- Defensive response actions are simulations and do not modify external systems.
- Authentication and production-grade access controls must be added before public exposure.
- SQLite is intended for local development. A persistent PostgreSQL database is recommended for multi-user deployment.

## Future Enhancements

- Validation using public cybersecurity benchmark datasets.
- Authentication and role-based access control.
- PostgreSQL deployment.
- Improved investigation report visualization.
- Production monitoring and alert integrations.
- Model performance monitoring and retraining workflows.

## Academic Project

**Project:** CyberShield AI  
**Domain:** Artificial Intelligence, Machine Learning and Cybersecurity  
**Purpose:** Defensive security analytics, threat detection, investigation and response support.
