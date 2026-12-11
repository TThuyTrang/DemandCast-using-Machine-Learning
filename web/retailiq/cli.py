import click
from sqlalchemy.dialects.mysql import insert
from . import db
from .models import Product, DailySale, Inventory, InventorySetting
from .services import source_data


def insert_missing(model, rows):
    """MySQL no-op on duplicate PK. Never resets stock, settings or history."""
    if not rows:
        return
    primary = next(iter(model.__table__.primary_key.columns)).name
    statement = insert(model).values(rows)
    db.session.execute(statement.on_duplicate_key_update(**{primary: getattr(statement.inserted, primary)}))


def register_cli(app):
    @app.cli.command("init-db")
    def init_db():
        """Create missing tables only, never drop existing tables."""
        if not app.config["DATABASE_CONFIGURED"]:
            raise click.ClickException("Cấu hình DATABASE_URL trong .env trước.")
        db.create_all()
        click.echo("MySQL tables ready. Existing tables and data preserved.")

    @app.cli.command("seed-data")
    def seed_data():
        """Idempotent source import; inventory remains NULL until manually entered."""
        if not app.config["DATABASE_CONFIGURED"]:
            raise click.ClickException("Cấu hình DATABASE_URL trong .env trước.")
        daily, products, _ = source_data()
        try:
            insert_missing(Product, [{"sku": p["sku"], "name": p["name"]} for p in products])
            insert_missing(Inventory, [{"sku": p["sku"], "quantity": None} for p in products])
            insert_missing(InventorySetting, [
                {"sku": p["sku"], "threshold": int(p.get("rop_ml", 0)), "safety_stock": int(p.get("safety_stock_ml", 0))}
                for p in products
            ])
            rows = [{"sku": r.StockCode, "date": r.Date.date(), "quantity": int(r.DailyQuantity), "split": r.DataSplit}
                    for r in daily.itertuples(index=False)]
            for offset in range(0, len(rows), 1000):
                insert_missing(DailySale, rows[offset:offset+1000])
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        app.extensions.pop("db_health", None)
        click.echo(f"Seed complete: {len(products)} products; {len(rows)} daily sales. No stock fabricated or reset.")
