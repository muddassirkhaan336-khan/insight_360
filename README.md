# Insight360 (Big Five edition)
Streamlit app trained on the IPIP Big-Five dataset (597,204 clean responses).

Run:   pip install -r requirements.txt   then   streamlit run app.py
Retrain (optional): python train_model.py data-final.csv   (about 1 minute; rewrites insight360_norms.json and insight360_model.joblib)

Files: app.py (UI) · engine.py (scoring, careers, archetypes) · train_model.py · questions.json (50 IPIP items) · .streamlit/config.toml (dark theme)
Variables keep the dataset codes (EXT1..OPN10) and original 1-5 values; countries are shown by full name.
Tabs: Personality Assessment · World Compare · AI Lab (ML) · Data Explorer
