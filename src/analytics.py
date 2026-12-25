"""Compute auditable sales insights from cleaned order-line data."""
import csv
from collections import defaultdict
from pathlib import Path


def summarize(csv_path):
    groups = {key: defaultdict(lambda: [0.0, 0.0, 0]) for key in
              ('category', 'region', 'segment', 'month', 'discount_band')}
    sales = profit = 0.0
    rows = 0
    orders = set()
    with Path(csv_path).open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            s, p = float(row['Sales']), float(row['Profit'])
            discount = float(row['Discount'])
            keys = {'category': row['Category'], 'region': row['Region'],
                    'segment': row['Segment'], 'month': row['Order Date'][:7],
                    'discount_band': '20% or more' if discount >= .2 else 'Below 20%'}
            sales += s
            profit += p
            rows += 1
            orders.add(row['Order ID'])
            for key, label in keys.items():
                bucket = groups[key][label]
                bucket[0] += s
                bucket[1] += p
                bucket[2] += 1
    def metrics(values):
        s, p, n = values
        return {'sales': round(s, 2), 'profit': round(p, 2), 'rows': n,
                'margin_pct': round(100 * p / s, 2) if s else None}
    return {'total': {**metrics((sales, profit, rows)), 'orders': len(orders)},
            **{key: {label: metrics(values) for label, values in sorted(group.items())}
               for key, group in groups.items()}}


def make_insights(summary):
    """Return observations and cautious recommendations with supporting figures."""
    result = []
    def add(title, evidence, action):
        result.append({'title': title, 'evidence': evidence, 'action': action})
    categories = summary['category']
    if categories:
        best = max(categories, key=lambda k: categories[k]['sales'])
        v = categories[best]
        add('Leading category', f"{best} generated {v['sales']:,.2f} in sales.",
            'Review demand and stock availability before increasing investment.')
    regions = summary['region']
    if regions:
        worst = min(regions, key=lambda k: regions[k]['profit'])
        v = regions[worst]
        add('Lowest regional profit', f"{worst} recorded {v['profit']:,.2f} profit on {v['sales']:,.2f} sales.",
            'Inspect product mix and costs in this region to identify opportunities.')
    bands = summary['discount_band']
    if all(k in bands and bands[k]['margin_pct'] is not None for k in ('20% or more', 'Below 20%')):
        high, low = bands['20% or more'], bands['Below 20%']
        add('Discount and margin', f"Margin is {high['margin_pct']:.2f}% for discounts of 20% or more and {low['margin_pct']:.2f}% below 20%.",
            'Review high-discount orders by product and region before changing discount policy. The comparison does not establish causation.')
    months = summary['month']
    if months:
        peak = max(months, key=lambda k: months[k]['sales'])
        add('Peak sales month', f"{peak} had {months[peak]['sales']:,.2f} in sales.",
            'Check whether the peak reflects recurring seasonal demand or a one-off event.')
    return result
