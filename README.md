# UBA Project (User Behaviour Analytics)

## Pipeline
auth.log -> parser -> feature windows -> model -> anomaly detection -> alerts -> dashboard

## Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## Build training data
python export_training_data.py --auth-log logs/normal_auth.log --output-csv data/training_windows.csv

## Train model
python train_model.py --training-csv data/training_windows.csv --model-out models/isolation_forest.joblib

## Run detection
python detect_live.py --model models/isolation_forest.joblib --auth-log logs/abnormal_auth.log

## Launch dashboard
streamlit run dashboard.py
