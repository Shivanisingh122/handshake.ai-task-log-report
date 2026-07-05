"""Run the task verifier locally when Docker/Harbor is unavailable."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rewrite_paths(text: str, app_dir: Path) -> str:
    app_posix = app_dir.as_posix()
    return text.replace("/app/", f"{app_posix}/")


def run_case(name: str, *, run_solution: bool, bugged: bool) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix=f"harbor-{name}-"))
    app = tmp / "app"
    tests = tmp / "tests"
    logs = tmp / "logs" / "verifier"
    solution = tmp / "solution"
    for path in (app, tests, logs, solution):
        path.mkdir(parents=True, exist_ok=True)

    shutil.copy(ROOT / "environment" / "access.log", app / "access.log")
    test_src = rewrite_paths((ROOT / "tests" / "test_outputs.py").read_text(), app)
    (tests / "test_outputs.py").write_text(test_src, encoding="utf-8")

    if run_solution:
        solve_src = rewrite_paths((ROOT / "solution" / "solve.py").read_text(), app)
        if bugged:
            solve_src = solve_src.replace(
                '"total_requests": total,',
                '"total_requests": total + 99,',
            )
        solve_script = solution / "solve.py"
        solve_script.write_text(solve_src, encoding="utf-8")
        subprocess.run([sys.executable, str(solve_script)], check=False, cwd=tmp)

    set_plus_e = False
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        str(tests / "test_outputs.py"),
        "-rA",
        "--ctrf",
        str(logs / "ctrf.json"),
    ]
    result = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
    reward = 1 if result.returncode == 0 else 0
    (logs / "reward.txt").write_text(f"{reward}\n", encoding="utf-8")

    ctrf_summary = {}
    ctrf_path = logs / "ctrf.json"
    if ctrf_path.exists():
        ctrf = json.loads(ctrf_path.read_text(encoding="utf-8"))
        summary = ctrf.get("results", {}).get("summary", {})
        ctrf_summary = {
            "tests": summary.get("tests"),
            "passed": summary.get("passed"),
            "failed": summary.get("failed"),
            "skipped": summary.get("skipped"),
        }

    return {
        "case": name,
        "reward": reward,
        "reward_txt": (logs / "reward.txt").read_text(encoding="utf-8").strip(),
        "ctrf_summary": ctrf_summary,
        "pytest_stdout": result.stdout,
        "pytest_stderr": result.stderr,
        "workdir": str(tmp),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "mode",
        choices=["oracle", "nop", "bugged"],
        help="oracle=reference solution, nop=no agent output, bugged=wrong count",
    )
    args = parser.parse_args()

    if args.mode == "oracle":
        out = run_case("oracle", run_solution=True, bugged=False)
    elif args.mode == "nop":
        out = run_case("nop", run_solution=False, bugged=False)
    else:
        out = run_case("bugged", run_solution=True, bugged=True)

    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
