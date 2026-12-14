import json

P = {"type": "prometheus", "uid": "prometheus"}
L = {"type": "loki", "uid": "loki"}


def panel(i, title, kind, ds, targets, x, y, w=12, h=8, unit=None):
    p = {"id": i, "title": title, "type": kind, "datasource": ds,
         "gridPos": {"x": x, "y": y, "w": w, "h": h},
         "targets": [{"refId": chr(65 + n), "datasource": ds, **t}
                     for n, t in enumerate(targets)]}
    if unit:
        p["fieldConfig"] = {"defaults": {"unit": unit}, "overrides": []}
    return p


panels = [
    panel(1, "HTTP Request Rate", "timeseries", P,
          [{"expr": "sum(rate(http_requests_total[1m])) by (path)",
            "legendFormat": "{{path}}"}], 0, 0, unit="reqps"),
    panel(2, "Latency P95 / P99", "timeseries", P, [
        {"expr": "histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))",
         "legendFormat": "p95"},
        {"expr": "histogram_quantile(0.99, sum(rate(http_request_duration_seconds_bucket[5m])) by (le))",
         "legendFormat": "p99"}], 12, 0, unit="s"),
    panel(3, "5xx Error Rate", "timeseries", P, [
        {"expr": 'sum(rate(http_requests_total{status=~"5.."}[2m])) / sum(rate(http_requests_total[2m]))',
         "legendFormat": "5xx ratio"}], 0, 8, unit="percentunit"),
    panel(4, "CPU Usage (pods)", "timeseries", P, [
        {"expr": 'sum(rate(container_cpu_usage_seconds_total{namespace="mvp",container!=""}[5m])) by (pod)',
         "legendFormat": "{{pod}}"}], 12, 8, unit="short"),
    panel(5, "Memory Usage (pods)", "timeseries", P, [
        {"expr": 'sum(container_memory_working_set_bytes{namespace="mvp",container!=""}) by (pod)',
         "legendFormat": "{{pod}}"}], 0, 16, unit="bytes"),
    panel(6, "Live Logs (Loki)", "logs", L,
          [{"expr": '{namespace="mvp"}'}], 12, 16),
]

dash = {"title": "MVP Observability", "uid": "mvp-observability",
        "schemaVersion": 39, "version": 1, "refresh": "10s",
        "time": {"from": "now-30m", "to": "now"}, "panels": panels}

with open("monitoring/grafana-dashboard.json", "w") as f:
    json.dump(dash, f, indent=2)
