# Database Design

- SecurityEvent: one analyzed event with raw validated payload and prediction metadata.
- Incident: correlated event group and lifecycle state.
- IncidentEvent: association table with uniqueness constraint per incident/event pair.
- Investigation: stored deterministic report and evidence.
- ResponseAction: simulated action and audit record.
- ModelMetadata: training dataset, model version and metrics.

Incident has many IncidentEvent, Investigation and ResponseAction rows. SecurityEvent can be linked to incident-event associations. SQLAlchemy abstracts the database; SQLite is the local default.
