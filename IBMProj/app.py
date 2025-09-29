from flask import Flask, render_template, jsonify, request
import pandas as pd
import sqlite3
from sklearn.linear_model import LinearRegression
from datetime import timedelta
import numpy as np

app = Flask(__name__)

# Load data from SQLite
def load_data():
    conn = sqlite3.connect("hospital.db")
    df = pd.read_sql("SELECT * FROM admissions", conn)
    conn.close()
    return df

@app.route("/")
def index():
    return render_template("index.html")  # Frontend page

@app.route("/history")
def history():
    df = load_data()
    return jsonify(df.to_dict(orient="records"))

@app.route("/predict")
def predict():
    n_days = int(request.args.get("days", 14))  # default 14-day forecast
    df = load_data()
    
    # Train Linear Regression
    X = df[["DayOfWeek", "FluSeason", "SpecialEvent"]]
    y = df["Admissions"]
    model = LinearRegression()
    model.fit(X, y)
    
    # Generate future dates
    last_date = pd.to_datetime(df["Date"]).iloc[-1]
    future_dates = [last_date + timedelta(days=i) for i in range(1, n_days+1)]
    future_X = pd.DataFrame({
        "DayOfWeek": [d.weekday() for d in future_dates],
        "FluSeason": [1 if d.month in [12, 1, 2] else 0 for d in future_dates],
        "SpecialEvent": np.random.choice([0,1], size=n_days, p=[0.9,0.1])
    })

    preds = model.predict(future_X)
    
    results = [
        {"date": str(future_dates[i].date()), "admissions": int(preds[i])}
        for i in range(n_days)
    ]
    
    return jsonify({"predictions": results})

if __name__ == "__main__":
    app.run(debug=True)
