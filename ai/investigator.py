from ai.mitre_mapping import map_techniques

def investigate(incident, events):
    classes = sorted({e.predicted_class for e in events if e.predicted_class != "BENIGN"})
    evidence = []
    for e in events:
        evidence.append({
            "event_id": e.event_id,
            "timestamp": e.timestamp.isoformat(),
            "predicted_class": e.predicted_class,
            "confidence": e.confidence,
            "anomaly_score": e.anomaly_score,
            "risk_score": e.risk_score,
            "severity": e.severity,
        })
    techniques = []
    for label in classes:
        techniques.extend(map_techniques(label))
    recommendations = [
        "Review the affected account and verify whether the activity was authorized.",
        "Preserve relevant authentication and network logs for investigation.",
        "Review active sessions and consider revocation only after analyst verification.",
        "Require or verify multi-factor authentication where appropriate.",
        "Escalate to the incident response team if corroborating evidence is found.",
    ]
    summary = (
        f"{incident.title}. The platform correlated {len(events)} event(s) with a maximum "
        f"risk score of {incident.risk_score:.1f}/100 and severity {incident.severity}. "
        "This is an automated triage assessment, not confirmation of compromise."
    )
    return {
        "summary": summary,
        "evidence": evidence,
        "recommendations": recommendations,
        "mitre_mapping": techniques,
        "limitations": [
            "Correlation is rule-based and depends on available identifiers and timestamps.",
            "Model predictions and anomaly scores are decision-support signals, not proof of malicious activity.",
            "MITRE associations require analyst validation and supporting telemetry.",
        ],
        "mode": "deterministic",
    }
