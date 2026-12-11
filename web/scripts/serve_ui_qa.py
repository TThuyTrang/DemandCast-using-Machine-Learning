"""Local browser QA using real MySQL with ALL writes rolled back on exit.

One worker serializes access to the external transaction. No production API,
model, schema or configuration is changed. Do not use this server for normal work.
"""
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from sqlalchemy import inspect
from sqlalchemy.orm import scoped_session, sessionmaker
from waitress import create_server
from retailiq import create_app, db
from scripts.verify_mysql_setup import safe_error


def main():
    try:
        app=create_app()
        app.config['TEMPLATES_AUTO_RELOAD']=True
        with app.app_context():
            inspector=inspect(db.engine)
            if not all(inspector.get_table_options(name).get('mysql_engine')=='InnoDB' for name in db.metadata.tables):
                raise RuntimeError('QA requires existing InnoDB tables')
            connection=db.engine.connect()
            outer=connection.begin()
            original_session=db.session
            session=scoped_session(sessionmaker(bind=connection,join_transaction_mode='create_savepoint'))
            db.session=session
            server=None
            try:
                server=create_server(app,host='127.0.0.1',port=5001,threads=1)
                print('RetailIQ UI QA: http://127.0.0.1:5001 — MySQL rollback-only, one worker',flush=True)
                server.run()
            except KeyboardInterrupt:
                pass
            finally:
                if server:server.close()
                session.remove()
                outer.rollback()
                connection.close()
                db.session=original_session
                print('QA transaction rolled back. No committed test changes.',flush=True)
        return 0
    except Exception as exc:
        print({'status':'FAIL','error':safe_error(exc)})
        return 1


if __name__=='__main__':
    raise SystemExit(main())
