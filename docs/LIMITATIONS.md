# Limitations

1. Synthetic training data demonstrates application operation but cannot establish real-world detection performance.
2. Benchmark performance may not generalize to live networks.
3. Correlation depends on available identifiers and timestamps.
4. Anomaly detection identifies deviation, not malicious intent.
5. MITRE mappings are behavioral hypotheses requiring validation.
6. The initial local application has no authentication; public deployment requires authentication, authorization, rate limiting, secure secrets, persistent database and operational monitoring.
7. Initial explanation output is risk-factor contribution, not SHAP.
