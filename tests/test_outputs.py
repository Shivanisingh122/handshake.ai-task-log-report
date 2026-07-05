import json
from pathlib import Path

REPORT_PATH = Path("/app/report.json")


def test_criterion_1_report_exists_and_has_required_keys():
    """Success criterion 1: /app/report.json exists and is valid JSON with required keys."""
    assert REPORT_PATH.exists(), "report.json not found at /app/report.json"
    data = json.loads(REPORT_PATH.read_text())
    assert isinstance(data, dict), "report must be a JSON object"
    assert set(data.keys()) == {"total_requests", "unique_ips", "top_path"}, (
        "report must contain exactly total_requests, unique_ips, and top_path"
    )
    assert isinstance(data["total_requests"], int), "total_requests must be an integer"
    assert isinstance(data["unique_ips"], int), "unique_ips must be an integer"
    assert isinstance(data["top_path"], str), "top_path must be a string"


def test_criterion_2_total_requests():
    """Success criterion 2: total_requests equals 6."""
    data = json.loads(REPORT_PATH.read_text())
    assert data["total_requests"] == 6, "expected 6 non-empty log lines"


def test_criterion_3_unique_ips():
    """Success criterion 3: unique_ips equals 3."""
    data = json.loads(REPORT_PATH.read_text())
    assert data["unique_ips"] == 3, "expected 3 distinct client IPs"


def test_criterion_4_top_path():
    """Success criterion 4: top_path equals \"/index.html\"."""
    data = json.loads(REPORT_PATH.read_text())
    assert data["top_path"] == "/index.html", "expected /index.html as the most requested path"
