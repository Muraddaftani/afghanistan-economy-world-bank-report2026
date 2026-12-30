# From Water to Bread | از آب تا نان

A bilingual Streamlit application for exploring the World Bank’s **Afghanistan Development Update, November 2026**. It opens in Dari and offers an English language selector. Each visitor gets a separate scenario in Python session state. The controls recalculate immediately using a fixed report edition.

## Run locally

Use Python 3.12. From the directory containing `app.py`:

```sh
python -m venv .venv
```

Activate the virtual environment with `source .venv/bin/activate` on Linux or macOS, or `.venv\Scripts\activate` in Windows Command Prompt. Then run:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The app requires no API keys. The charts, report data and hero illustration are included in the project.

## Publish on Streamlit Community Cloud

1. Extract this ZIP. Upload the **contents** of its project folder to a GitHub repository you administer. Keep `app.py`, `economy.py`, `report_notes.json` and `requirements.txt` at the repository root and keep `assets/` and `.streamlit/` in place.
2. Sign in at [Streamlit Community Cloud](https://share.streamlit.io/) and connect that GitHub account.
3. Choose **Create app**, select your repository and branch (usually `main`), and enter **app.py** as the entrypoint. Choose **Python 3.12** under Advanced settings.
4. Deploy. Enable public access in the app’s sharing settings if needed. Open the resulting `streamlit.app` URL in a signed-out window to confirm that others can use it.

[Official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) · [Sharing and access](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)

## What to explore

- **Household.** Compare the reported weekly flour purchasing power in September 2025 and September 2026 with a custom family's wages, earners, other income and farm sales.
- **Water & farming.** Vary irrigation water and yield response, keeping land and rainfed output fixed. Inspect implications for total wheat, food prices and GDP under editable assumptions.
- **GDP & population.** Compare total output with per-capita output. For FY2026, reported growth is 3%, population growth is 6.6%, and the report estimates a 3.3% fall per person. Rounded inputs imply a 3.4% fall.
- **Trade & currency.** Vary the AFN cost of a dollar, freight costs and price pass-through. Separately vary the dollar value of imports and exports to explore the trade balance.
- **Report & outlook.** Compare FY2025–28, read findings on jobs, food insecurity, the budget, aid, banking, migration and water security, and follow links to the original report.

The November edition is a snapshot. Sliders change the illustrative results without fetching new market observations. Anchor figures refer to September observations or fiscal-year estimates as labelled. For the household example, AFN 29.55/kg is an implied starting price calibrating AFN 591 to 20 kg. Farm-sale receipts are gross. Water, supply, pass-through and sector response settings are educational assumptions; they can be changed independently. Scenario CSV files include baseline inputs and outputs beside the visitor's chosen values.

[World Bank source report](https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/original/Fall-ADU-November-2026-Full-Final.pdf) · [Official Dari summary](https://thedocs.worldbank.org/en/doc/f2bc573d321cea645142da37660c6d78-0280012026/related/EXECUTIVE-SUMMARY-Dari.pdf)
