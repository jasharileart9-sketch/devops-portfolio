"""Exit successfully only when the local readiness endpoint confirms it can serve traffic."""
import http.client
import json
import sys


def check(port=8000):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        conn.request("GET", "/ready")
        response = conn.getresponse()
        payload = json.loads(response.read())
        return response.status == 200 and payload == {"status": "ready"}
    except (OSError, http.client.HTTPException, ValueError):
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    ok = check()
    print("READY" if ok else "NOT READY")
    sys.exit(0 if ok else 1)
