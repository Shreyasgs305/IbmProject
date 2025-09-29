import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import numpy as np

# Connect to SQLite (creates hospital.db if it doesn't exist)
conn = sqlite3.connect("hospital.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS admissions (
    Date TEXT PRIMARY KEY,
    DayOfWeek INTEGER,
    FluSeason INTEGER,
    SpecialEvent INTEGER,
    Admissions INTEGER
)
""")

# Generate synthetic data for 1 year
np.random.seed(42)
days = 365
start_date = datetime(2024, 1, 1)
dates = [start_date + timedelta(days=i) for i in range(days)]
day_of_week = [d.weekday() for d in dates]  # 0=Monday, 6=Sunday
flu_season = [1 if d.month in [12, 1, 2] else 0 for d in dates]
special_event = np.random.choice([0, 1], size=days, p=[0.9, 0.1])
base = 50 + 5 * np.sin(np.linspace(0, 3*np.pi, days))
noise = np.random.randint(-5, 5, size=days)
admissions = base + 10*np.array(flu_season) + 15*np.array(special_event) + noise

df = pd.DataFrame({
    "Date": [d.strftime("%Y-%m-%d") for d in dates],
    "DayOfWeek": day_of_week,
    "FluSeason": flu_season,
    "SpecialEvent": special_event,
    "Admissions": admissions.astype(int)
})

# Insert data into DB
df.to_sql("admissions", conn, if_exists="replace", index=False)

conn.commit()
conn.close()
print("Database setup complete: hospital.db created with admissions data")
