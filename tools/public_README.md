# AI-Powered Sales Analytics & Decision Support System

Explore a sales analytics portfolio project with Python, SQL, machine learning, Power BI workflows and optional AI explanations.

## Public demo

The included model, findings and website use **synthetic data generated for this demo**. The original order-level dataset and original trained model are not included. The static website runs predictions in the browser using the synthetic Random Forest. It does not call an AI API.

## Run the Python app

Use Python 3.14 and install `requirements.txt` in a virtual environment. Run `python app/main.py`, then open `http://127.0.0.1:8501/`. Sales insights are at `/insights`. The optional OpenAI explanation requires your own `OPENAI_API_KEY` in the environment and may incur charges. Keep keys private. Hosted demo mode disables API calls.

## Components

- `app/` — local prediction and insights interface
- `models/` — synthetic trained model and feature preparation
- `src/` — aggregate analytics and optional AI integration
- `SQL/` — analytical query examples
- `reports/` — synthetic aggregate findings and form options
- `docs/` — static GitHub Pages demo
- `tests/` — automated checks

Run `python -m unittest discover -s tests` to check the application. The saved model requires the pinned library versions. Only load model files from trusted sources.

The synthetic data and model can be regenerated with `python -m tools.build_public_demo`. It writes a new copy under `release/public` and refuses to overwrite an existing copy.

The full local project also contains data-cleaning and model-training notebooks and a Power BI dashboard. Those files and the source dataset are kept outside this public demo. Predictions are illustrative estimates for individual order lines. Historical associations do not establish causation.
