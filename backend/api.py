import csv, io, json, uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Query
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from database.connection import get_db
from database.models import SecurityEvent, Incident, IncidentEvent, Investigation, ResponseAction, ModelMetadata
from backend.schemas import EventInput, ActionInput
from ml.predict import predict_event, ModelUnavailableError
from ml.risk_scoring import calculate_risk
from ml.explainability import explain_event
from ml.global_explainability import calculate_global_shap_importance
from correlation.engine import correlate_event
from ai.investigator import investigate
from response.simulator import validate_action_status

router = APIRouter(prefix="/api/v1")

def serialize_event(e):
    return {
        "id": e.id, "event_id": e.event_id, "timestamp": e.timestamp.isoformat(),
        "source_ip": e.source_ip, "destination_ip": e.destination_ip,
        "predicted_class": e.predicted_class, "confidence": e.confidence,
        "anomaly_score": e.anomaly_score, "is_anomaly": e.is_anomaly,
        "risk_score": e.risk_score, "severity": e.severity,
        "model_version": e.model_version, "event_data": json.loads(e.event_data),
    }

def analyze_and_store(db: Session, event: dict):
    event_id = event.get("event_id") or f"EVT-{uuid.uuid4().hex[:12].upper()}"
    timestamp_value = event.get("timestamp")
    if isinstance(timestamp_value, str):
        event["timestamp"] = datetime.fromisoformat(timestamp_value.replace("Z", "+00:00"))
    if db.scalar(select(SecurityEvent).where(SecurityEvent.event_id == event_id)):
        raise HTTPException(409, f"Event ID already exists: {event_id}")
    try:
        prediction = predict_event(event)
    except ModelUnavailableError as exc:
        raise HTTPException(503, str(exc))
    risk = calculate_risk(event, prediction)
    stored = SecurityEvent(
        event_id=event_id,
        timestamp=event["timestamp"],
        source_ip=event.get("source_ip"),
        destination_ip=event.get("destination_ip"),
        event_data=json.dumps(event, default=str),
        predicted_class=prediction["predicted_class"],
        confidence=prediction["confidence"],
        anomaly_score=prediction["anomaly_score"],
        is_anomaly=prediction["is_anomaly"],
        risk_score=risk["risk_score"],
        severity=risk["severity"],
        model_version=prediction["model_version"],
    )
    db.add(stored)
    db.flush()
    incident = correlate_event(db, stored, event)
    db.commit()
    db.refresh(stored)
    return {
        "event": serialize_event(stored),
        "prediction": prediction,
        "risk": risk,
        "explanation": explain_event(event, prediction, risk),
        "incident_reference": incident.incident_reference if incident else None,
    }


@router.post("/demo/{scenario}")
def run_demo_scenario(scenario: str, db: Session = Depends(get_db)):
    profiles = {
        "normal": {
            "source_ip": "192.0.2.10", "destination_ip": "192.0.2.20",
            "failed_logins": 0, "new_device": False, "unusual_location": False,
            "request_rate": 8, "bytes_sent": 1200, "connection_frequency": 3,
            "destination_port": 443, "protocol": "TCP",
        },
        "brute_force": {
            "source_ip": "198.51.100.44", "destination_ip": "192.0.2.20",
            "failed_logins": 18, "new_device": True, "unusual_location": True,
            "request_rate": 65, "bytes_sent": 1500, "connection_frequency": 45,
            "destination_port": 22, "protocol": "TCP",
        },
        "port_scan": {
            "source_ip": "198.51.100.55", "destination_ip": "192.0.2.20",
            "failed_logins": 0, "new_device": False, "unusual_location": True,
            "request_rate": 180, "bytes_sent": 900, "connection_frequency": 100,
            "destination_port": 445, "protocol": "TCP",
        },
        "dos": {
            "source_ip": "198.51.100.66", "destination_ip": "192.0.2.20",
            "failed_logins": 0, "new_device": False, "unusual_location": False,
            "request_rate": 600, "bytes_sent": 25000, "connection_frequency": 500,
            "destination_port": 80, "protocol": "TCP",
        },
        "suspicious_login": {
            "source_ip": "198.51.100.77", "destination_ip": "192.0.2.20",
            "failed_logins": 7, "new_device": True, "unusual_location": True,
            "request_rate": 30, "bytes_sent": 2500, "connection_frequency": 22,
            "destination_port": 443, "protocol": "TCP",
        },
        "data_exfiltration": {
            "source_ip": "198.51.100.88", "destination_ip": "203.0.113.90",
            "failed_logins": 0, "new_device": True, "unusual_location": True,
            "request_rate": 45, "bytes_sent": 260000, "connection_frequency": 40,
            "destination_port": 443, "protocol": "TCP",
        },
    }
    if scenario not in profiles:
        raise HTTPException(404, "Unknown scenario. Choose one of: " + ", ".join(profiles))
    event = {
        **profiles[scenario],
        "event_id": f"DEMO-{scenario.upper()}-{uuid.uuid4().hex[:8]}",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "connection_duration": 12,
        "packets": 180,
        "bytes_received": 9000,
        "login_hour": 2 if scenario == "suspicious_login" else 12,
        "data_transfer_rate": 3500 if scenario == "data_exfiltration" else 150,
        "user_activity_score": 20 if scenario != "normal" else 75,
        "user_id": f"demo-user-{scenario}",
        "simulated": True,
    }
    return analyze_and_store(db, event)

@router.get("/events")
def list_events(limit: int = Query(100, ge=1, le=500), db: Session = Depends(get_db)):
    rows = db.scalars(select(SecurityEvent).order_by(SecurityEvent.timestamp.desc()).limit(limit)).all()
    return {"items": [serialize_event(e) for e in rows], "count": len(rows)}

@router.post("/events")
def create_event(payload: EventInput, db: Session = Depends(get_db)):
    return analyze_and_store(db, payload.model_dump(mode="json"))

@router.post("/analyze")
def analyze_event(payload: EventInput, db: Session = Depends(get_db)):
    return analyze_and_store(db, payload.model_dump(mode="json"))

@router.post("/events/upload")
async def upload_events(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(400, "Upload a CSV file.")
    raw = await file.read(20 * 1024 * 1024 + 1)
    if len(raw) > 20 * 1024 * 1024:
        raise HTTPException(413, "CSV exceeds the 20 MB upload limit.")
    try:
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ValueError("CSV is empty or has no header.")
        required = {"source_ip", "destination_ip"}
        missing = required - set(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")
        rows = list(reader)
        if not rows:
            raise ValueError("CSV contains no data rows.")
        if len(rows) > 10000:
            raise ValueError("Maximum 10,000 rows per upload.")
    except (UnicodeDecodeError, csv.Error, ValueError) as exc:
        raise HTTPException(400, f"Invalid CSV: {exc}")
    results, errors = [], []
    for index, row in enumerate(rows, start=2):
        try:
            payload = EventInput(**row)
            results.append(analyze_and_store(db, payload.model_dump(mode="json")))
        except HTTPException as exc:
            db.rollback()
            errors.append({"row": index, "error": exc.detail})
        except Exception as exc:
            db.rollback()
            errors.append({"row": index, "error": str(exc)})
    return {"processed": len(results), "failed": len(errors), "results": results, "errors": errors}

@router.get("/incidents")
def list_incidents(db: Session = Depends(get_db)):
    rows = db.scalars(select(Incident).order_by(Incident.created_at.desc())).all()
    return {"items": [{
        "id": i.id, "incident_reference": i.incident_reference, "title": i.title,
        "severity": i.severity, "risk_score": i.risk_score, "status": i.status,
        "first_seen": i.first_seen.isoformat(), "last_seen": i.last_seen.isoformat(),
        "event_count": len(i.event_links),
    } for i in rows]}
@router.get("/analytics/shap-importance")
def global_shap_importance(
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    stored_events = db.scalars(
        select(SecurityEvent)
        .order_by(SecurityEvent.timestamp.desc())
        .limit(limit)
    ).all()

    events = []
    skipped = 0

    for stored_event in stored_events:
        try:
            event = json.loads(stored_event.event_data or "{}")

            if not isinstance(event, dict) or not event:
                skipped += 1
                continue

            events.append(event)

        except (json.JSONDecodeError, TypeError):
            skipped += 1

    try:
        result = calculate_global_shap_importance(events)
        result["events_skipped"] = skipped
        result["events_requested"] = limit
        return result

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Global SHAP analysis failed: {str(exc)}"
        )

@router.get("/incidents/{incident_id}")
def incident_detail(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found.")
    events = [serialize_event(link.event) for link in incident.event_links]
    return {
        "id": incident.id, "incident_reference": incident.incident_reference,
        "title": incident.title, "description": incident.description,
        "severity": incident.severity, "risk_score": incident.risk_score,
        "status": incident.status, "first_seen": incident.first_seen.isoformat(),
        "last_seen": incident.last_seen.isoformat(), "events": events,
    }

@router.get("/incidents/{incident_id}/timeline")
def incident_timeline(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found.")
    return {"incident_reference": incident.incident_reference,
            "events": [serialize_event(x.event) for x in sorted(incident.event_links, key=lambda x: x.event.timestamp)]}

@router.post("/incidents/{incident_id}/investigate")
def investigate_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found.")
    events = [x.event for x in incident.event_links]
    report = investigate(incident, events)
    record = Investigation(
        incident_id=incident.id, summary=report["summary"],
        evidence=json.dumps(report["evidence"]), recommendations=json.dumps(report["recommendations"]),
        mitre_mapping=json.dumps(report["mitre_mapping"]),
    )
    db.add(record)
    incident.status = "INVESTIGATING"
    db.commit()
    return report

@router.get("/analytics/overview")
def overview(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(SecurityEvent.id))) or 0
    incidents = db.scalar(select(func.count(Incident.id))) or 0
    critical = db.scalar(select(func.count(Incident.id)).where(Incident.severity == "CRITICAL")) or 0
    anomalies = db.scalar(select(func.count(SecurityEvent.id)).where(SecurityEvent.is_anomaly.is_(True))) or 0
    high = db.scalar(select(func.count(SecurityEvent.id)).where(SecurityEvent.severity.in_(["HIGH", "CRITICAL"]))) or 0
    return {"total_events": total, "active_incidents": incidents, "critical_incidents": critical,
            "anomalies_detected": anomalies, "high_risk_events": high}

@router.get("/analytics/threat-distribution")
def threat_distribution(db: Session = Depends(get_db)):
    rows = db.execute(select(SecurityEvent.predicted_class, func.count(SecurityEvent.id)).group_by(SecurityEvent.predicted_class)).all()
    return {"items": [{"label": label, "count": count} for label, count in rows]}

@router.get("/models")
def models(db: Session = Depends(get_db)):
    path = __import__("pathlib").Path("models/model_metadata.json")
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"available": False, "message": "Train the model with python scripts/train_models.py"}

@router.get("/mitre")
def mitre():
    from ai.mitre_mapping import MITRE
    return {"items": [{"class": k, "techniques": v} for k, v in MITRE.items()]}

@router.get("/response-actions")
def response_actions(db: Session = Depends(get_db)):
    rows = db.scalars(select(ResponseAction).order_by(ResponseAction.created_at.desc())).all()
    return {"items": [{"id": a.id, "incident_id": a.incident_id, "action_name": a.action_name,
                       "status": a.status, "performed_by": a.performed_by, "created_at": a.created_at.isoformat()} for a in rows]}

@router.post("/response-actions/simulate")
def simulate_response(payload: ActionInput, incident_id: int, db: Session = Depends(get_db)):
    incident = db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found.")
    try:
        status = validate_action_status(payload.status)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    action = ResponseAction(incident_id=incident_id, action_name=payload.action_name,
                            status=status, performed_by=payload.performed_by)
    db.add(action)
    db.commit()
    db.refresh(action)
    return {"id": action.id, "incident_id": incident_id, "action_name": action.action_name,
            "status": action.status, "performed_by": action.performed_by,
            "notice": "Recorded in CyberShield AI only. No external system was changed."}
