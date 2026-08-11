"""
train_model.py
Trains the House Price Prediction model and saves it to disk (model.pkl).
Run this ONCE before launching house_price_app.py.

Requires: house_prices.csv in the same folder.
"""

import pandas as pd
from sklearn.linear_model import LinearRegression
import pickle

print("Loading dataset...")
df = pd.read_csv("house_prices.csv")

# Clean missing values (same as the notebook)
df['Bathrooms'] = df['Bathrooms'].fillna(df['Bathrooms'].median())

X = df[['Area_sqft', 'Bedrooms', 'Bathrooms', 'Age_years', 'Location_Score']]
y = df['Price']

print("Training model...")
model = LinearRegression()
model.fit(X, y)

# Save the trained model to a file so the GUI app can load it instantly
with open("model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Done! Saved as model.pkl")
print("You can now run: python house_price_app.py")
