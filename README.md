# DevOps portfolio

Three small labs explore a service incident from different angles. How many requests failed? Can a running service accept traffic? Can a saved copy of its configuration be restored?

| Project | Tools | Reproducible result |
| --- | --- | --- |
| [Apache log report](apache-log-report/) | Python, HTTP, Apache Common Log Format | Detect two server errors in twelve valid requests and change the alert threshold. |
| [Container health checks](docker-health-service/) | Python, Docker, HTTP | Reproduce a service that is alive but returns 503 on its readiness check. |
| [Backup and restore drill](backup-restore-drill/) | Bash, tar, sha256sum, diff | Restore a sample configuration and reject an altered archive before extraction. |

## Start with the log report

With Python 3.12 installed, open PowerShell in the repository root.

```powershell
py apache-log-report/report.py
py apache-log-report/report.py --limit 10
```

The second command deliberately returns exit code 1. Both commands read the same synthetic data. The difference is the acceptable error rate. On Linux, replace `py` with `python3`.

## Continuous integration

[Portfolio checks](.github/workflows/ci.yml) defines three independent GitHub Actions jobs. Each push or pull request runs the report tests, checks the HTTP service and builds its Docker image, and tests the restore drill. The workflow has read-only access to repository contents. It does not deploy, publish images, or require service credentials.

All data is fictional. These are educational exercises for a local machine. The directories are independent, so each can be practiced or changed separately.
