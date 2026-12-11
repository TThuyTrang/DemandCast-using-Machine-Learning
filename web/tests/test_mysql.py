"""Opt-in real MySQL integration. No SQLite, no drop, all test writes roll back."""
import os
from uuid import uuid4
import pytest
from sqlalchemy import select, inspect
from sqlalchemy.engine import make_url
from sqlalchemy.orm import scoped_session, sessionmaker
from retailiq import create_app, db
from retailiq.models import Inventory, StockMovement
from conftest import csrf_headers


@pytest.fixture()
def mysql_app(monkeypatch):
    uri=os.getenv("RETAILIQ_TEST_DATABASE_URL")
    use_configured = not uri and os.getenv("RETAILIQ_TEST_USE_CONFIGURED_DB") == "1"
    if not uri and not use_configured:
        pytest.skip("Real MySQL test database is not configured; set RETAILIQ_TEST_DATABASE_URL ending in _test")
    if use_configured:
        # Explicit opt-in: all writes are contained in a rollback-only outer
        # transaction. Never create/alter tables in the configured database.
        app=create_app({"TESTING":True})
    else:
        url=make_url(uri)
        if url.drivername!="mysql+pymysql" or not url.database or not url.database.endswith("_test"):
            pytest.fail("Integration tests require a dedicated mysql+pymysql database ending in _test")
        app=create_app({"TESTING":True,"DATABASE_CONFIGURED":True,"SQLALCHEMY_DATABASE_URI":uri,"SECRET_KEY":"mysql-test-only"})
    with app.app_context():
        if use_configured:
            inspector=inspect(db.engine)
            assert set(db.metadata.tables).issubset(inspector.get_table_names())
            assert all(inspector.get_table_options(name).get('mysql_engine')=='InnoDB' for name in db.metadata.tables)
        else:
            db.create_all()  # only missing test tables; no DROP
        connection=db.engine.connect()
        outer=connection.begin()
        session=scoped_session(sessionmaker(bind=connection,join_transaction_mode="create_savepoint"))
        monkeypatch.setattr(db,"session",session)
        try:
            result=app.test_cli_runner().invoke(args=["seed-data"])
            assert result.exit_code==0,result.output
            yield app
        finally:
            session.remove()
            outer.rollback()
            connection.close()


def test_real_mysql_stock_ledger_and_forecast(mysql_app):
    client=mysql_app.test_client();client.get("/");headers=csrf_headers(client)
    # Test only a NULL inventory row; never overwrite an initialized balance.
    stock=db.session.scalar(select(Inventory).where(Inventory.quantity.is_(None)).limit(1))
    assert stock is not None,"Use a test database with at least one uninitialized SKU"
    sku=stock.sku
    def move(kind,quantity,token=None):
        return client.post(f"/api/inventory/{sku}/movements",json={"kind":kind,"quantity":quantity,"note":"Dữ liệu mô phỏng — isolated integration test","is_simulated":kind=='initial',"request_id":token or str(uuid4())},headers=headers)
    token=str(uuid4())
    assert move("initial",100,token).status_code==201
    assert move("initial",100,token).status_code==200  # same request is idempotent
    assert move("initial",99,token).status_code==409  # token cannot change meaning
    assert move("initial",50).status_code==409
    assert move("receipt",20).json["data"]["movement"]["balance_after"]==120
    assert move("issue",30).json["data"]["movement"]["balance_after"]==90
    before=db.session.scalar(select(db.func.count()).select_from(StockMovement))
    assert move("issue",91).status_code==409
    assert db.session.scalar(select(db.func.count()).select_from(StockMovement))==before
    assert client.get(f"/api/inventory/{sku}").json["data"]["quantity"]==90
    assert client.get(f"/api/inventory/{sku}").json["data"]["is_simulated"] is True
    assert move("adjustment",75).json["data"]["movement"]["balance_after"]==75
    settings=client.put(f"/api/inventory/{sku}/settings",json={"threshold":80,"safety_stock":50},headers=headers)
    assert settings.status_code==200
    assert client.get(f"/api/inventory/{sku}").json["data"]["status"]=="low"
    result=mysql_app.test_cli_runner().invoke(args=["seed-data"])
    assert result.exit_code==0
    assert client.get(f"/api/inventory/{sku}").json["data"]["quantity"]==75
    assert client.get(f"/api/inventory/{sku}").json["data"]["safety_stock"]==50
    response=client.post("/api/forecasts",json={"skus":[sku]},headers=headers)
    assert response.status_code==200 and response.json["data"]["persisted"] is True
    mysql_app.extensions["forecast_memory"]={}
    latest=client.get('/api/forecasts/latest?sku='+sku).json["data"]
    assert latest["persisted"] and len(latest["days"])==7
    assert latest['total']==pytest.approx(response.json['data']['results'][0]['total'],abs=1e-10)
    repl=next(p for p in client.get('/api/replenishments').json["data"]["items"] if p["sku"]==sku)
    import math
    assert repl["suggested_order"]==max(0,math.ceil(latest["total"]+50-75))
    assert move("adjustment",0).status_code==201
    assert client.get(f"/api/inventory/{sku}").json["data"]["status"]=="out"
    empty=next(p for p in client.get('/api/replenishments').json["data"]["items"] if p['sku']==sku)
    assert empty['priority']=='critical'
    assert move('receipt',empty['suggested_order']).status_code==201
    replenished=next(p for p in client.get('/api/replenishments').json["data"]["items"] if p['sku']==sku)
    assert replenished['suggested_order']==0
    ledger=client.get('/api/stock-movements?sku='+sku).json['data']['items']
    assert all(m['is_simulated'] for m in ledger)
