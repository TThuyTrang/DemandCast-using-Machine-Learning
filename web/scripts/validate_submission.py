"""Read-only source/import/model/resource audit; does not execute notebooks."""
import argparse
import ast
import html
import importlib
import importlib.metadata as metadata
import json
import platform
import re
import sys
import warnings
from pathlib import Path

WEB_ROOT = Path(__file__).resolve().parents[1]
ROOT = WEB_ROOT
PROJECT_ROOT = WEB_ROOT.parent
sys.path.insert(0, str(WEB_ROOT))

PACKAGES = {
    'flask': 'Flask', 'flask_sqlalchemy': 'Flask-SQLAlchemy', 'sqlalchemy': 'SQLAlchemy',
    'click': 'click', 'pymysql': 'PyMySQL', 'dotenv': 'python-dotenv',
    'cryptography': 'cryptography', 'waitress': 'waitress', 'werkzeug': 'Werkzeug',
    'numpy': 'numpy', 'pandas': 'pandas', 'sklearn': 'scikit-learn', 'joblib': 'joblib',
    'openpyxl': 'openpyxl', 'matplotlib': 'matplotlib', 'xgboost': 'xgboost',
    'pyarrow': 'pyarrow', 'bs4': 'beautifulsoup4', 'pytest': 'pytest',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON report path.")
    args = parser.parse_args()
    report = {'python': platform.python_version(), 'platform': platform.system(),
              'files': {}, 'external_modules': {}, 'packages': {}, 'checks': {}}
    sources = [(p, p.read_text(encoding='utf-8-sig')) for folder in ['retailiq', 'scripts', 'tests']
               for p in (ROOT / folder).rglob('*.py')]
    sources += [(ROOT / name, (ROOT / name).read_text(encoding='utf-8-sig'))
                for name in ['app.py', 'forecast_service.py']]
    for path in sorted(ROOT.glob('*.ipynb')):
        cells = json.loads(path.read_text(encoding='utf-8'))['cells']
        # Current notebooks contain ordinary Python; fail on unsupported magic rather than silently omit it.
        for index, cell in enumerate(cells):
            if cell['cell_type'] == 'code':
                sources.append((Path(str(path) + f'#cell{index}'), ''.join(cell.get('source', []))))
    externals = set()
    for path, source in sources:
        tree = ast.parse(source, filename=str(path))
        compile(tree, str(path), 'exec')  # in-memory only: no __pycache__
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                imports.add(node.module)
        report['files'][path.relative_to(ROOT).as_posix()] = sorted(imports)
        for module in imports:
            top = module.split('.')[0]
            if top in sys.stdlib_module_names or top in {'retailiq', 'scripts', 'forecast_service', 'conftest'}:
                continue
            if top not in PACKAGES:
                raise RuntimeError(f'Unmapped external import in {path.name}: {top}')
            externals.add(module)
    for module in sorted(externals):
        importlib.import_module(module)
        report['external_modules'][module] = PACKAGES[module.split('.')[0]]
    for module, package in PACKAGES.items():
        importlib.import_module(module)
        report['packages'][package] = {'version': metadata.version(package),
                                       'requires_python': metadata.metadata(package).get('Requires-Python')}
    report['checks']['all_python_and_notebook_cells_parse'] = True
    report['checks']['all_external_imports_available'] = True
    from forecast_service import load_v3_model_bundle
    model, model_meta = load_v3_model_bundle()
    assert model_meta['model_name'] == 'v3_Direct_7D_Raw'
    assert model_meta['feature_count'] == 48
    report['checks']['v3_champion_model_loaded'] = True
    from retailiq import create_app
    app = create_app({'TESTING': True})
    client = app.test_client()
    assets = set()
    for page in ['/', '/dashboard', '/products', '/forecast', '/inventory', '/alerts', '/analytics']:
        response = client.get(page)
        assert response.status_code == 200, page
        for asset in re.findall(r'(?:src|href)="(/static/[^\"]+)"', response.get_data(as_text=True)):
            assets.add(html.unescape(asset))
    for asset in sorted(assets):
        response = client.get(asset)
        assert response.status_code == 200 and response.data, asset
        if asset.split('?')[0].endswith('.js'):
            assert 'javascript' in response.content_type
    report['checks']['all_six_pages_and_linked_static_assets'] = True
    report['static_assets_checked'] = sorted(a.split('?')[0] for a in assets)
    report['checks']['product_catalog_50'] = client.get('/api/products?per_page=50').json['data']['total'] == 50
    report['status'] = 'PASS'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'status': report['status'], 'python': report['python'],
                      'parsed_sources_and_cells': len(sources), 'imported_external_modules': len(externals),
                      'static_assets': len(assets), 'checks': report['checks']}, indent=2))


if __name__ == '__main__':
    main()
