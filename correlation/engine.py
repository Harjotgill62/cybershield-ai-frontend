
from datetime import timedelta, timezone
from sqlalchemy import select

from database.models import Incident, IncidentEvent, SecurityEvent


def _as_utc(value):
    """Normalize a datetime to timezone-aware UTC."""
    if value is None:
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def correlation_key(event: dict) -> str:
    return str(
        event.get("user_id")
        or event.get("account_id")
        or event.get("source_ip")
        or "unknown"
    )


def correlate_event(
    db,
    stored_event: SecurityEvent,
    original: dict,
    window_minutes=10
):
    if stored_event.severity == "LOW" and not stored_event.is_anomaly:
        return None

    key = correlation_key(original)

    event_timestamp = _as_utc(stored_event.timestamp)

    start = event_timestamp - timedelta(minutes=window_minutes)
    end = event_timestamp + timedelta(minutes=window_minutes)

    existing = db.scalar(
        select(Incident).where(
            Incident.correlation_key == key,
            Incident.status.in_(["OPEN", "INVESTIGATING"]),
            Incident.last_seen >= start,
            Incident.first_seen <= end,
        )
    )

    if existing is None:
        ref = (
            f"CS-{event_timestamp.strftime('%Y%m%d')}-"
            f"{stored_event.id:06d}"
        )

        existing = Incident(
            incident_reference=ref,
            title=f"Suspicious activity associated with {key}",
            description=(
                "Automatically correlated security evidence. "
                "Analyst validation required."
            ),
            severity=stored_event.severity,
            risk_score=stored_event.risk_score,
            status="OPEN",
            correlation_key=key,
            first_seen=event_timestamp,
            last_seen=event_timestamp,
        )

        db.add(existing)
        db.flush()

    link = db.scalar(
        select(IncidentEvent).where(
            IncidentEvent.incident_id == existing.id,
            IncidentEvent.event_id == stored_event.id,
        )
    )

    if link is None:
        db.add(
            IncidentEvent(
                incident_id=existing.id,
                event_id=stored_event.id,
            )
        )

    existing_last_seen = _as_utc(existing.last_seen)
    existing_first_seen = _as_utc(existing.first_seen)

    existing.last_seen = max(existing_last_seen, event_timestamp)
    existing.first_seen = min(existing_first_seen, event_timestamp)

    existing.risk_score = max(
        existing.risk_score,
        stored_event.risk_score
    )

    rank = {
        "LOW": 0,
        "MEDIUM": 1,
        "HIGH": 2,
        "CRITICAL": 3,
    }

    if rank.get(stored_event.severity, 0) > rank.get(existing.severity, 0):
        existing.severity = stored_event.severity

    db.flush()

    return existing
