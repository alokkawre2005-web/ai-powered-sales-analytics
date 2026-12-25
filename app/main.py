"""Local web app for predicting sales per order line."""

import argparse
import json
import math
import os
import sys
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import lru_cache

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from models.sales_forest import prepare_features
from src.analytics import summarize, make_insights
from src.ai_insights import explain_insights, check_connection
from src.data_access import CLEANED_CSV, REPORT_PATH, OPTIONS_PATH

PUBLIC_DEMO = bool(os.environ.get('PORT')) or os.environ.get('SALES_PUBLIC_DEMO') == '1'


@lru_cache(maxsize=1)
def load_insights():
    if not CLEANED_CSV.exists():
        return json.loads(REPORT_PATH.read_text(encoding='utf-8'))['insights']
    summary = summarize(CLEANED_CSV)
    return make_insights(summary)


def load_app_data():
    model = joblib.load(ROOT / "models/sales_forest.joblib")
    if not CLEANED_CSV.exists():
        return model, json.loads(OPTIONS_PATH.read_text(encoding='utf-8'))
    data = pd.read_csv(CLEANED_CSV,
                       usecols=["Segment", "Category", "Sub-Category", "Region"])
    options = {
        "segments": sorted(data["Segment"].dropna().unique().tolist()),
        "regions": sorted(data["Region"].dropna().unique().tolist()),
        "categories": {
            category: sorted(group["Sub-Category"].dropna().unique().tolist())
            for category, group in data.dropna(subset=["Category"]).groupby("Category")
        },
    }
    return model, options


def validate_order(payload, options):
    if not isinstance(payload, dict):
        raise ValueError("Enter a valid order.")
    try:
        quantity = float(payload["Quantity"])
        discount = float(payload["Discount"])
        order_date = date.fromisoformat(payload["Order Date"])
        segment = payload["Segment"]
        category = payload["Category"]
        subcategory = payload["Sub-Category"]
        region = payload["Region"]
    except (KeyError, TypeError, ValueError, OverflowError):
        raise ValueError("Complete all fields with valid values.") from None
    if not math.isfinite(quantity) or not quantity.is_integer() or not 1 <= quantity <= 10000:
        raise ValueError("Quantity must be a whole number from 1 to 10,000.")
    if not math.isfinite(discount) or not 0 <= discount <= 1:
        raise ValueError("Discount must be between 0 and 100 percent.")
    if segment not in options["segments"] or region not in options["regions"]:
        raise ValueError("Choose a listed segment and region.")
    if not isinstance(category, str) or category not in options["categories"]:
        raise ValueError("Choose a listed category.")
    if subcategory not in options["categories"][category]:
        raise ValueError("Choose a sub-category for the selected category.")
    return {"Order Date": order_date.isoformat(), "Quantity": int(quantity), "Discount": discount,
            "Segment": segment, "Category": category, "Sub-Category": subcategory, "Region": region}


def make_handler(model, options):
    class Handler(BaseHTTPRequestHandler):
        def send_body(self, status, body, content_type):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, value):
            self.send_body(status, json.dumps(value).encode("utf-8"), "application/json; charset=utf-8")

        def do_GET(self):
            if self.path == "/":
                self.send_body(200, (ROOT / "app/index.html").read_bytes(), "text/html; charset=utf-8")
            elif self.path == "/options":
                self.send_json(200, options)
            elif self.path == '/insights':
                self.send_body(200, (ROOT / 'app/insights.html').read_bytes(), 'text/html; charset=utf-8')
            elif self.path == '/insights/data':
                self.send_json(200, {'insights': load_insights(), 'ai_available': not PUBLIC_DEMO})
            else:
                self.send_json(404, {"error": "Page not found."})

        def do_POST(self):
            if PUBLIC_DEMO and self.path in ('/insights/check', '/insights/ai'):
                self.send_json(403, {'error': 'AI requests are disabled in the public demo.'})
                return
            if self.path == '/insights/check':
                origin = self.headers.get('Origin')
                if (origin and origin != 'http://' + self.headers.get('Host', '')) or self.headers.get_content_type() != 'application/json':
                    self.send_json(403, {'error': 'A same-origin JSON request is required.'})
                    return
                try:
                    self.send_json(200, {'message': check_connection()})
                except ValueError as exc:
                    self.send_json(400, {'error': str(exc)})
                return
            if self.path == '/insights/ai':
                # Require a same-origin JSON request and explicit opt-in before any API call.
                origin = self.headers.get('Origin')
                if (origin and origin != 'http://' + self.headers.get('Host', '')) or self.headers.get_content_type() != 'application/json':
                    self.send_json(403, {'error': 'A same-origin JSON request is required.'})
                    return
                try:
                    length = int(self.headers.get('Content-Length', '0'))
                    if not 0 < length <= 1024:
                        raise ValueError('Invalid request size.')
                    payload = json.loads(self.rfile.read(length))
                    if not isinstance(payload, dict) or payload.get('consent') is not True:
                        raise ValueError('Confirm sending aggregate insights to the AI service first.')
                    self.send_json(200, {'explanation': explain_insights(load_insights())})
                except (ValueError, UnicodeDecodeError) as exc:
                    self.send_json(400, {'error': str(exc)})
                return
            if self.path != "/predict":
                self.send_json(404, {"error": "Page not found."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    raise ValueError("Invalid request size.")
                payload = json.loads(self.rfile.read(length))
                order = validate_order(payload, options)
            except (ValueError, UnicodeDecodeError) as exc:
                self.send_json(400, {"error": str(exc)})
                return
            prediction = float(model.predict(prepare_features(pd.DataFrame([order])))[0])
            self.send_json(200, {"predicted_sales": round(prediction, 2)})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=int(os.environ.get('PORT', '8501')))
    parser.add_argument('--host', default='0.0.0.0' if PUBLIC_DEMO else '127.0.0.1')
    args = parser.parse_args()
    model, options = load_app_data()
    with ThreadingHTTPServer((args.host, args.port), make_handler(model, options)) as server:
        print(f"Open http://127.0.0.1:{args.port} in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
