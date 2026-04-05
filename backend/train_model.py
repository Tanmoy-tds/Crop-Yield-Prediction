"""
Run this script to train the model and save it to model/crop_yield_model.pkl
Usage: python train_model.py
"""
import os
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import train_test_split

# --- Load data ---
# Replace with your actual dataset path
DATA_PATH = '../crop_yield_sample.csv'

df = pd.read_csv(DATA_PATH)
print(f'Loaded {len(df)} rows from {DATA_PATH}')

# --- Features and target ---
FEATURES = ['State_Name', 'District_Name', 'Crop_Year', 'Season', 'Crop', 'Area']
TARGET = 'Production'  # or 'Yield' depending on your CSV column

# Compute yield = Production / Area if no yield column
if 'Yield' not in df.columns:
    df['Yield'] = df['Production'] / df['Area']
    TARGET = 'Yield'

X = df[FEATURES]
y = df[TARGET]

# --- Preprocessing ---
categorical = ['State_Name', 'District_Name', 'Season', 'Crop']
numerical = ['Crop_Year', 'Area']

preprocessor = ColumnTransformer(transformers=[
    ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical),
    ('num', 'passthrough', numerical),
])

# --- Pipeline ---
pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('model', RandomForestRegressor(n_estimators=100, random_state=42)),
])

# --- Train ---
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
pipeline.fit(X_train, y_train)

score = pipeline.score(X_test, y_test)
print(f'Model R² score on test set: {score:.4f}')

# --- Save ---
os.makedirs('model', exist_ok=True)
joblib.dump(pipeline, 'model/crop_yield_model.pkl')
print('Model saved to model/crop_yield_model.pkl')
