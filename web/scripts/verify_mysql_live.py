"""Read-only cross-session checks after the explicitly simulated UI workflow."""
import argparse
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import numpy as np
import pandas as pd
from sqlalchemy import inspect, select
from retailiq import create_app, db
from retailiq.models import DailySale, Inventory, StockMovement
from retailiq.services import source_data
from forecast_service import predict_v3_live_7d
from scripts.verify_mysql_setup import snapshot, safe_error


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--expected-balance',type=int,required=True)
    parser.add_argument('--output',type=Path,help='Optional JSON report path.')
    args=parser.parse_args()
    report={'workflow_sku':'21212','test_data_label':'Dữ liệu mô phỏng','checks':{}}
    def check(name,condition):
        report['checks'][name]='PASS' if condition else 'FAIL'
        if not condition:
            raise AssertionError(name)
    try:
        app=create_app()
        client=app.test_client()
        for path in ['/','/products','/forecast','/inventory','/alerts','/analytics',
                     '/api/health','/api/dashboard','/api/products','/api/inventory',
                     '/api/inventory/21212','/api/stock-movements','/api/replenishments',
                     '/api/forecasts/latest?sku=21212','/api/model-metrics']:
            check('HTTP 200 '+path,client.get(path).status_code==200)
        check('MySQL ready',client.get('/api/health').json['data']['database']['ready'])
        inv=client.get('/api/inventory/21212').json['data']
        check('Committed balance in a new Flask session',inv['quantity']==args.expected_balance)
        check('Simulation provenance',inv['is_simulated'] is True and inv['data_label']=='Dữ liệu mô phỏng')
        latest=client.get('/api/forecasts/latest?sku=21212').json['data']
        check('Forecast loaded from MySQL without RAM cache',latest is not None and latest['persisted'] and len(latest['days'])==7)
        check('Historical forecast origin',latest['origin']=='2011-12-03')
        expected=predict_v3_live_7d(['21212'],'2011-12-03')
        check('Stored DOUBLE forecast matches original ML service',np.allclose(
            [d['quantity'] for d in latest['days']],expected.PredictedQuantity,atol=1e-10,rtol=1e-12))
        repl=client.get('/api/replenishments').json['data']['items']
        item=next(p for p in repl if p['sku']=='21212')
        check('Replenishment formula',item['suggested_order']==max(0,math.ceil(latest['total']+50-inv['quantity'])))
        check('Other 49 SKUs remain missing inventory',sum(p['quantity'] is None and p['suggested_order'] is None for p in repl)==49)
        with app.app_context():
            report['database_snapshot']=snapshot()
            rows=db.session.execute(select(DailySale.sku,DailySale.date,DailySale.quantity,DailySale.split)).all()
            frame=pd.DataFrame(rows,columns=['StockCode','Date','DailyQuantity','DataSplit'])
            frame['Date']=pd.to_datetime(frame['Date'])
            actual=frame.sort_values(['StockCode','Date']).reset_index(drop=True)
            original=source_data()[0].sort_values(['StockCode','Date']).reset_index(drop=True)
            # MySQL DATE and CSV parsing can use different datetime resolutions.
            # Compare canonical dates and exact column values, not dtype metadata.
            actual['Date']=actual['Date'].dt.strftime('%Y-%m-%d')
            original['Date']=original['Date'].dt.strftime('%Y-%m-%d')
            equal_columns={column:bool(np.array_equal(actual[column].to_numpy(),original[column].to_numpy()))
                           for column in actual.columns}
            report['sales_column_matches']=equal_columns
            check('All imported sales match processed CSV',len(actual)==len(original) and all(equal_columns.values()))
            ledger=db.session.scalars(select(StockMovement).where(StockMovement.sku=='21212').order_by(StockMovement.id)).all()
            check('Ledger deltas equal stored balance',sum(m.delta for m in ledger)==inv['quantity'])
            check('Every committed test movement is labelled',all(m.note.startswith('[SIMULATION] ') for m in ledger))
            check('Rejected overdraw did not create a movement',all(m.delta!=-91 for m in ledger))
            check('Nonnegative balances',all(m.balance_after>=0 for m in ledger))
            report['ledger']=[{'kind':m.kind,'delta':m.delta,'balance_after':m.balance_after} for m in ledger]
            report['forecast_total_7_days']=latest['total']
            report['suggested_order']=item['suggested_order']
            report['inventory_balance']=inv['quantity']
            report['forecast_column_type']=str(next(c['type'] for c in inspect(db.engine).get_columns('forecast_results') if c['name']=='quantity'))
        report['status']='PASS'
    except Exception as exc:
        report['status']='FAIL'
        report['error']=safe_error(exc)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report['status']=='PASS' else 1


if __name__=='__main__':
    raise SystemExit(main())
