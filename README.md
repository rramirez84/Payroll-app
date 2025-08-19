# Payroll App (Web + CLI)

## Web App (Streamlit)
- `app.py` runs on Streamlit (local or Streamlit Cloud).

### Local
```
pip install -r requirements.txt
streamlit run app.py
```

### Streamlit Cloud
- Main file path: `app.py`

## CLI App (Interactive)
```
python payroll_cli.py
```
- Prompts for employees one-by-one
- Calculates OT (1.5x), FIT, Social Security, Medicare, Net Pay
- Optionally saves `payroll.csv`
