# log-report

Terminal-Bench 2 (Harbor) task: parse an Apache-style access log into `/app/report.json`.

## Verify locally (no Docker)

If Docker Desktop is unavailable (e.g. virtualization disabled), run the same pytest verifier the task uses:

```bash
python scripts/local_harbor_verify.py oracle   # expect reward 1
python scripts/local_harbor_verify.py nop      # expect reward 0
python scripts/local_harbor_verify.py bugged   # expect reward 0
```

With Harbor + Docker:

```bash
harbor run -p . -a oracle
harbor run -p . --agent nop
```
