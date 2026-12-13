ALLOWED_STATUSES = {"RECOMMENDED", "PENDING_APPROVAL", "SIMULATED", "COMPLETED"}

def validate_action_status(status: str) -> str:
    normalized = status.upper()
    if normalized not in ALLOWED_STATUSES:
        raise ValueError(f"Invalid action status. Choose one of: {', '.join(sorted(ALLOWED_STATUSES))}")
    return normalized
