from ml.schema import FEATURES, event_to_features
from ml.demo_data import generate_training_frame

def test_demo_data_schema():
    frame = generate_training_frame(n_per_class=8)
    assert set(FEATURES).issubset(frame.columns)
    assert "label" in frame.columns
    assert frame.label.nunique() >= 2

def test_event_mapping():
    result = event_to_features({"protocol":"TCP","failed_logins":4,"new_device":True})
    assert result["protocol_code"] == 1
    assert result["failed_logins"] == 4
    assert len(result) == len(FEATURES)
