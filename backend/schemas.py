from datetime import datetime, timezone
from pydantic import BaseModel, Field, ConfigDict

class EventInput(BaseModel):
    model_config = ConfigDict(extra="allow")
    event_id: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_ip: str | None = None
    destination_ip: str | None = None
    source_port: int = 0
    destination_port: int = 0
    protocol: str = "TCP"
    connection_duration: float = 0
    packets: float = 0
    bytes_sent: float = 0
    bytes_received: float = 0
    failed_logins: int = 0
    login_hour: int = 12
    new_device: bool = False
    unusual_location: bool = False
    request_rate: float = 0
    data_transfer_rate: float = 0
    connection_frequency: float = 0
    user_activity_score: float = 50

class ActionInput(BaseModel):
    action_name: str = Field(min_length=3, max_length=200)
    status: str = "SIMULATED"
    performed_by: str = "analyst"
