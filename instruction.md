An Apache-style access log is at `/app/access.log`. Parse it and write a JSON summary to `/app/report.json`.

The report must be a JSON object with exactly these keys:
- `total_requests` (integer): number of non-empty lines in the log
- `unique_ips` (integer): count of distinct client IP addresses (the first token on each line)
- `top_path` (string): the URL path requested most often (extract from the quoted HTTP request); if tied, choose the lexicographically smallest path

Success criteria:
1. `/app/report.json` exists and is valid JSON containing `total_requests`, `unique_ips`, and `top_path`.
2. `total_requests` equals 6.
3. `unique_ips` equals 3.
4. `top_path` equals `"/index.html"`.
