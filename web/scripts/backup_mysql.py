"""Export the configured application's MySQL schema and data without modifying it."""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from retailiq import create_app, db
from scripts.verify_mysql_setup import safe_error


def export_backup(path):
    """Export to a new file. Requires an app context and mysqldump on PATH."""
    from flask import current_app

    binary = shutil.which("mysqldump")
    if not binary:
        raise RuntimeError("Không tìm thấy mysqldump trong PATH.")
    if not current_app.config["DATABASE_CONFIGURED"]:
        raise RuntimeError("Chưa cấu hình DATABASE_URL.")
    url = db.engine.url
    path = Path(path)
    if path.suffix.lower() != ".sql":
        raise ValueError("Đường dẫn sao lưu phải kết thúc bằng .sql.")
    path.parent.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "MYSQL_PWD": url.password or ""}
    args = [
        binary, "--no-defaults", "--no-login-paths", "--protocol=TCP",
        "--default-character-set=utf8mb4", "--single-transaction", "--skip-lock-tables",
        "--no-tablespaces", "--set-gtid-purged=OFF", "--column-statistics=0",
        "--skip-add-drop-table", "--skip-add-locks", "--skip-disable-keys", "--skip-comments",
        "--host", url.host or "127.0.0.1", "--port", str(url.port or 3306),
        "--user", url.username or "", "--", url.database,
    ]
    with path.open("xb") as output:
        try:
            result = subprocess.run(args, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                    timeout=120, check=False)
            if result.returncode:
                raise RuntimeError(f"mysqldump thất bại (mã thoát {result.returncode}).")
            sql = result.stdout
            tables = {name.decode("ascii") for name in re.findall(rb"^CREATE TABLE `([a-z_]+)` ", sql, re.M)}
            if tables != set(db.metadata.tables):
                raise RuntimeError("Bản sao SQL không khớp với 7 bảng ứng dụng.")
            if re.search(rb"(?im)^\s*(DROP |CREATE USER |ALTER USER |GRANT |USE )", sql):
                raise RuntimeError("Bản sao SQL chứa chỉ thị quản trị hoặc xóa ngoài dự kiến.")
            values = (url.password, current_app.config["SECRET_KEY"],
                      current_app.config["SQLALCHEMY_DATABASE_URI"])
            if any(v.encode() in sql for v in values if isinstance(v, str) and len(v) >= 6):
                raise RuntimeError("Phát hiện thông tin cấu hình nhạy cảm trong SQL.")
            output.write(sql)
        except BaseException:
            output.close()
            path.unlink()
            raise
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        with create_app().app_context():
            path = export_backup(args.output)
            print(f"Đã xuất {path} ({path.stat().st_size:,} byte).")
    except (RuntimeError, ValueError, FileExistsError) as exc:
        print(f"Lỗi: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Lỗi sao lưu: {safe_error(exc)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
