# VCL ESG Evidence & Resilience Dashboard
Streamlit prototype for the VCL case. Data is synthetic.
## Run
    python -m venv .venv
    .venv\Scripts\activate        (Windows)  |  source .venv/bin/activate  (Mac/Linux)
    pip install -r requirements.txt
    python data/generate_data.py   (optional: regenerates the CSV)
    streamlit run app.py
Opens at http://localhost:8501

## Customising it with AI
- Scores: edit the `ISSUES` table in `src/charts.py`.
- Scenario assumptions: edit `src/simulation.py` (e.g. `demand_m3_day`, `daily_revenue_cr`).
- AI assistant: keep `AGENTS.md` in the project root for Copilot/Cursor.
- Deploying: push to GitHub, deploy on Streamlit Community Cloud with `app.py` as main file.

Team: Group 1 — Nancy, Ritesh, Saqib, Syed Nabeel Hussain
