# Container health checks

This small Python service separates liveness from readiness. A maintenance flag simulates a service that can respond to HTTP requests but should temporarily receive no application traffic.

| Request | Normal | Maintenance |
| --- | --- | --- |
| `GET /live` | 200 alive | 200 alive |
| `GET /ready` | 200 ready | 503 maintenance |
| `GET /missing` | 404 unknown route | 404 unknown route |

## Run without Docker

In this directory, start the server in PowerShell:

```powershell
py server.py
```

Open [liveness](http://127.0.0.1:8000/live) and [readiness](http://127.0.0.1:8000/ready) in a browser. In another PowerShell window in the same folder, run `py probe.py`. Expect `READY` and exit code 0.

Stop the first process with Ctrl+C. Run `py server.py --maintenance`, refresh both pages, and run the probe again. Expect `NOT READY` and exit code 1. Stop the process before running the container. To run four automatic tests with temporary local ports, use `py -m unittest -v`.

## Run with Docker

From this directory with Docker running:

```powershell
docker build -t local-health:demo .
docker run --rm --name health-lab -p 127.0.0.1:8000:8000 local-health:demo
```

In a second terminal run `docker exec health-lab python probe.py` and `docker ps`. Docker runs the same probe every five seconds. Stop the container with `docker stop health-lab`. Run the following to simulate maintenance:

```powershell
docker run --rm --name health-lab -p 127.0.0.1:8000:8000 local-health:demo --maintenance
```

After repeated failures, Docker reports the service as unhealthy. The process can still answer on `/live`. Stop the container and run it again without the flag to recover.

## Design choices

The image runs under a numeric non-root user and copies only the server and probe. The host port is bound to the loopback interface. The service uses the Python standard library for local practice. It does not check a real database or handle production traffic. The Docker job in [CI](../.github/workflows/ci.yml) builds the image and requests its readiness endpoint.
