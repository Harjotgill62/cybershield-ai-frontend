from datetime import datetime, timezone
from types import SimpleNamespace
from correlation.engine import correlation_key

def test_correlation_key_prefers_user():
    assert correlation_key({"user_id":"analyst-7","source_ip":"10.0.0.2"}) == "analyst-7"
    assert correlation_key({"source_ip":"10.0.0.2"}) == "10.0.0.2"
