"""Seven InnoDB tables. No automatic DDL or destructive startup migration."""
from datetime import datetime, timezone
from . import db

MYSQL_OPTIONS = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4",
                 "mysql_collate": "utf8mb4_unicode_ci"}


def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Product(db.Model):
    __tablename__ = "products"
    sku = db.Column(db.String(32), primary_key=True)
    name = db.Column(db.String(255), nullable=True)
    __table_args__ = dict(MYSQL_OPTIONS)


class DailySale(db.Model):
    __tablename__ = "daily_sales"
    sku = db.Column(db.String(32), db.ForeignKey("products.sku"), primary_key=True)
    date = db.Column(db.Date, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    split = db.Column(db.String(16), nullable=False)
    __table_args__ = (db.CheckConstraint("quantity >= 0"), db.Index("ix_sales_date", "date"),
                      dict(MYSQL_OPTIONS))


class Inventory(db.Model):
    __tablename__ = "inventory"
    sku = db.Column(db.String(32), db.ForeignKey("products.sku"), primary_key=True)
    # NULL means not entered by a user. It is never silently interpreted as zero.
    quantity = db.Column(db.Integer, nullable=True)
    updated_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    __table_args__ = (db.CheckConstraint("quantity IS NULL OR quantity >= 0"),
                      dict(MYSQL_OPTIONS))


class InventorySetting(db.Model):
    __tablename__ = "inventory_settings"
    sku = db.Column(db.String(32), db.ForeignKey("products.sku"), primary_key=True)
    threshold = db.Column(db.Integer, nullable=False, default=0)
    safety_stock = db.Column(db.Integer, nullable=False, default=0)
    __table_args__ = (db.CheckConstraint("threshold >= 0 AND safety_stock >= 0"),
                      dict(MYSQL_OPTIONS))


class StockMovement(db.Model):
    __tablename__ = "stock_movements"
    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(32), db.ForeignKey("products.sku"), nullable=False, index=True)
    kind = db.Column(db.String(16), nullable=False)
    delta = db.Column(db.Integer, nullable=False)
    balance_after = db.Column(db.Integer, nullable=False)
    note = db.Column(db.String(500), nullable=False)
    request_id = db.Column(db.String(36), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow, index=True)
    __table_args__ = (db.CheckConstraint("balance_after >= 0"), dict(MYSQL_OPTIONS))


class ForecastRun(db.Model):
    __tablename__ = "forecast_runs"
    id = db.Column(db.Integer, primary_key=True)
    origin = db.Column(db.Date, nullable=False, index=True)
    model_name = db.Column(db.String(80), nullable=False)
    source_hash = db.Column(db.String(64), nullable=False, index=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utcnow)
    __table_args__ = dict(MYSQL_OPTIONS)


class ForecastResult(db.Model):
    __tablename__ = "forecast_results"
    id = db.Column(db.Integer, primary_key=True)
    run_id = db.Column(db.Integer, db.ForeignKey("forecast_runs.id"), nullable=False, index=True)
    sku = db.Column(db.String(32), db.ForeignKey("products.sku"), nullable=False, index=True)
    date = db.Column(db.Date, nullable=False)
    horizon = db.Column(db.Integer, nullable=False)
    # MySQL FLOAT is only single precision; preserve model output using DOUBLE.
    quantity = db.Column(db.Double, nullable=False)
    __table_args__ = (db.UniqueConstraint("run_id", "sku", "date"),
                      db.CheckConstraint("quantity >= 0 AND horizon >= 1 AND horizon <= 7"),
                      dict(MYSQL_OPTIONS))
