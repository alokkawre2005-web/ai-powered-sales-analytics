"""Build a public portfolio copy using independently generated synthetic data."""
import csv
import json
import random
import shutil
import tempfile
from datetime import date
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from models.sales_forest import NUMERIC_FEATURES, CATEGORICAL_FEATURES, prepare_features
from src.analytics import summarize, make_insights

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'release/public'
COPY = ['.gitignore', 'requirements.txt', 'app/main.py', 'app/index.html', 'app/insights.html',
        'app/requirements.txt', 'src/__init__.py', 'src/analytics.py', 'src/ai_insights.py',
        'src/data_access.py', 'src/report.py', 'models/__init__.py', 'models/sales_forest.py',
        'SQL/sales_analysis.sql', 'tests/test_insights.py', 'tests/test_app_insights.py',
        'tools/build_public_demo.py', 'tools/demo_site.html', 'tools/public_README.md']
GROUPS = {'Technology': ['Machines', 'Phones', 'Accessories'],
          'Furniture': ['Chairs', 'Tables', 'Storage'],
          'Office Supplies': ['Paper', 'Binders', 'Supplies']}
SEGMENTS = ['Consumer', 'Corporate', 'Home Office']
REGIONS = ['East', 'West', 'Central', 'South']


def main():
    if OUT.exists():
        raise SystemExit('Public output already exists. Review it before building another copy.')
    rng = random.Random(42)
    rows = []
    for i in range(6000):
        category = rng.choice(list(GROUPS))
        sub = rng.choice(GROUPS[category])
        quantity = rng.randint(1, 8)
        discount = rng.choice([0, 0, .05, .1, .15, .2, .3])
        day = date(rng.randint(2021, 2024), rng.randint(1, 12), rng.randint(1, 28))
        base = {'Technology': 110, 'Furniture': 75, 'Office Supplies': 24}[category]
        sales = round(max(1, base * quantity * (1-discount) * rng.lognormvariate(0, .4)), 2)
        profit = round(sales * (.24 - 1.15 * discount + rng.uniform(-.08, .08)), 2)
        rows.append({'Order ID': f'SYN-{i//2:05}', 'Order Date': day.isoformat(), 'Quantity': quantity,
                     'Discount': discount, 'Segment': rng.choice(SEGMENTS), 'Category': category,
                     'Sub-Category': sub, 'Region': rng.choice(REGIONS), 'Sales': sales, 'Profit': profit})
    frame = pd.DataFrame(rows)
    transformer = ColumnTransformer([('numeric', 'passthrough', NUMERIC_FEATURES),
        ('category', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL_FEATURES)])
    model = Pipeline([('features', transformer), ('forest', RandomForestRegressor(
        n_estimators=24, max_depth=6, min_samples_leaf=8, random_state=42, n_jobs=1))])
    model.fit(prepare_features(frame), frame['Sales'])
    with tempfile.TemporaryDirectory() as temp:
        csv_path = Path(temp) / 'synthetic.csv'
        frame.to_csv(csv_path, index=False, quoting=csv.QUOTE_MINIMAL)
        summary = summarize(csv_path)
    insights = make_insights(summary)
    options = {'segments': SEGMENTS, 'regions': REGIONS, 'categories': GROUPS}
    encoder = model.named_steps['features'].named_transformers_['category']
    trees = []
    for estimator in model.named_steps['forest'].estimators_:
        t = estimator.tree_
        trees.append({'left': t.children_left.tolist(), 'right': t.children_right.tolist(),
                      'feature': t.feature.tolist(), 'threshold': t.threshold.tolist(),
                      'value': t.value[:, 0, 0].tolist()})
    site = {'options': options, 'categories': [list(map(str, x)) for x in encoder.categories_],
            'trees': trees, 'insights': insights, 'summary': summary}
    OUT.mkdir(parents=True)
    for name in COPY:
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, dest)
    for folder in ['models', 'reports', 'docs', 'tools']:
        (OUT / folder).mkdir(exist_ok=True)
    joblib.dump(model, OUT / 'models/sales_forest.joblib')
    (OUT / 'reports/insights.json').write_text(json.dumps({'summary': summary, 'insights': insights}, indent=2), encoding='utf-8')
    (OUT / 'reports/order_options.json').write_text(json.dumps(options, indent=2), encoding='utf-8')
    (OUT / 'docs/demo.json').write_text(json.dumps(site, separators=(',', ':')), encoding='utf-8')
    shutil.copy2(ROOT / 'tools/demo_site.html', OUT / 'docs/index.html')
    shutil.copy2(ROOT / 'tools/public_README.md', OUT / 'README.md')
    (OUT / 'docs/.nojekyll').touch()
    print(f'Public synthetic demo created at {OUT}')


if __name__ == '__main__':
    main()
