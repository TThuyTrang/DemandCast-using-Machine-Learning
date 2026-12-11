"""Run the full suite against configured MySQL using rollback-only writes."""
import argparse
import json
import os
import sys
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WEB_ROOT))
from retailiq import create_app, db
from scripts.verify_mysql_setup import snapshot, safe_error


def read_snapshot():
    app = create_app()
    with app.app_context():
        return snapshot()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON report path.")
    args = parser.parse_args()
    report = {}
    try:
        report["before"] = read_snapshot()
        # This explicit opt-in accepts only existing InnoDB tables and places
        # ALL writes in an external transaction, including service commits.
        os.environ["RETAILIQ_TEST_USE_CONFIGURED_DB"] = "1"
        import pytest
        code = pytest.main(["-q", "--tb=short", str(WEB_ROOT / "tests")])
        report["after"] = read_snapshot()
        report["operational_data_unchanged"] = report["before"] == report["after"]
        report["pytest_exit_code"] = int(code)
        report["status"] = "PASS" if code == 0 and report["operational_data_unchanged"] else "FAIL"
    except Exception as exc:
        report["status"] = "FAIL"
        report["error"] = safe_error(exc)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in {"before", "after"}}, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
