"""Generate a local evidence report without an API key."""
import argparse
import csv
import json
from pathlib import Path

from src.analytics import summarize, make_insights
from src.data_access import CLEANED_CSV, OPTIONS_PATH

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'reports/insights.json')
    args = parser.parse_args()
    summary = summarize(CLEANED_CSV)
    report = {'summary': summary, 'insights': make_insights(summary)}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    segments, regions, categories = set(), set(), {}
    with CLEANED_CSV.open(encoding='utf-8-sig', newline='') as file:
        for row in csv.DictReader(file):
            segments.add(row['Segment'])
            regions.add(row['Region'])
            categories.setdefault(row['Category'], set()).add(row['Sub-Category'])
    options = {'segments': sorted(segments), 'regions': sorted(regions),
               'categories': {key: sorted(values) for key, values in sorted(categories.items())}}
    OPTIONS_PATH.write_text(json.dumps(options, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(f'Saved {args.output}')


if __name__ == '__main__':
    main()
