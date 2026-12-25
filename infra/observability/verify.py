"""Verify local telemetry using normal, read-only API requests."""
import json
import time
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen


def fetch(url):
    with urlopen(url, timeout=10) as response:
        return json.load(response)


def query(base, path, **params):
    return fetch(base + path + "?" + urlencode(params))


def main():
    # These requests do not create or change application records.
    for path in ("/products", "/categories", "/search?q=shirt"):
        with urlopen("http://127.0.0.1:8000" + path, timeout=10) as response:
            print(f"API {path.split('?')[0]}: HTTP {response.status}")
    try:
        with urlopen("http://127.0.0.1:8000/products/0", timeout=10):
            raise SystemExit("Expected HTTP 404 for the missing product")
    except HTTPError as exc:
        if exc.code != 404:
            raise
        print("Missing product: HTTP 404")

    last_error = "No matching telemetry yet"
    for _ in range(30):
        try:
            metrics = query("http://127.0.0.1:9090", "/api/v1/query",
                            query="boutique_http_requests_total")
            db_metrics = query("http://127.0.0.1:9090", "/api/v1/query",
                               query="boutique_db_operation_duration_seconds_count")
            logs = query("http://127.0.0.1:3100", "/loki/api/v1/query_range",
                         query='{service_name="boutique-api"}', limit=50)
            if not metrics["data"]["result"] or not db_metrics["data"]["result"]:
                raise ValueError("Prometheus metrics not yet present")
            for stream in logs["data"]["result"]:
                for _, line in stream["values"]:
                    try:
                        entry = json.loads(line)
                        if entry.get("route") != "/search":
                            continue
                        trace_id = entry["trace_id"]
                        trace = fetch("http://127.0.0.1:3200/api/traces/" + trace_id)
                        trace_text = json.dumps(trace)
                        if "mysql SELECT" not in trace_text or "search.products" not in trace_text:
                            continue
                        print("Prometheus HTTP and database metrics: present")
                        print("Loki structured request log: present")
                        print(f"Tempo trace with MySQL span matches Loki trace ID: {trace_id}")
                        return
                    except (KeyError, ValueError, OSError) as exc:
                        last_error = str(exc)
            raise ValueError(last_error)
        except (KeyError, ValueError, OSError) as exc:
            last_error = str(exc)
            time.sleep(3)
    raise SystemExit("Telemetry verification failed: " + last_error)


if __name__ == "__main__":
    main()
