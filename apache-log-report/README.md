# Apache log report

A local command-line tool reads an access log line by line, counts responses by HTTP status, and evaluates the percentage of 5xx responses. The report omits client addresses and request paths.

## Reproduce the alert

Open PowerShell in this directory. The code uses only Python's standard library and was tested with Python 3.12.

```powershell
py report.py
py report.py --limit 10
$LASTEXITCODE
py -m unittest -v
```

The default report for the synthetic [sample](sample.txt) is:

```text
Requests: 12 | Skipped rows: 1
HTTP counts: 200=7, 301=1, 304=1, 404=1, 503=2
5xx rate: 16.67% (2/12) | Limit: 20%
OK: 5xx rate within limit
```

The second run returns an alert because 16.67% exceeds 10%. A 404 counts toward the total, but only server errors count toward the numerator. An unreadable row counts toward neither. The threshold uses the unrounded percentage.

| Exit code | Meaning |
| --- | --- |
| 0 | The error rate is at or below the limit. |
| 1 | The error rate exceeds the limit. |
| 2 | The input or arguments are invalid, or no row could be parsed. |

## Change the outcome

Copy the fixture to `trial.txt` and change one `503` response to `200`. Run `py report.py trial.txt --limit 10`. The rate drops to 8.33%, so the check passes. Keep the original fixture intact for the tests.

## Scope

The parser supports the structure in [Apache Common Log Format](https://httpd.apache.org/docs/2.4/logs.html#common) and tolerates trailing combined-log fields. Custom quoted formats may require a different parser. This is an aggregate over a file, so it cannot identify the underlying cause of an error. Use synthetic examples in public repositories.
