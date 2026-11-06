import requests
import os
from dotenv import load_dotenv
import pandas as pd
import psycopg
from datetime import datetime, timezone

load_dotenv()
conninfo = (
    f"host={os.environ['DB_HOST']} port={os.environ['DB_PORT']} "
    f"dbname={os.environ['POSTGRES_DB']} "
    f"user={os.environ['POSTGRES_USER']} "
    f"password={os.environ['POSTGRES_PASSWORD']}"
)
url = "https://api.open-meteo.com/v1/forecast"
locations = {"Lagos": {"latitude": 6.552041, "longitude": 3.292143},
     "Abuja": {"latitude": 9.064906, "longitude": 7.488306},
     "Kano": {"latitude": 12.004843, "longitude": 8.584486},
     "Port Harcourt": {"latitude": 4.844759, "longitude": 6.956031},
     "Imo": {"latitude": 5.596445, "longitude": 6.988756}
     }

for city, coords in locations.items():
    params = {
        "latitude": coords["latitude"],
        "longitude": coords["longitude"],
        "hourly": "temperature_2m,precipitation",
        "timezone": "Africa/Lagos",
        "forecast_days": 2
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        ing_time = datetime.now(timezone.utc)
        data = response.json()
    except requests.exceptions.RequestException as exc:
        print("Pull failed:", exc)    
    else:
        df = pd.DataFrame(data["hourly"])    
        df.insert(0, 'city', city)
        df["ingested_at"] = ing_time
        df['time'] = pd.to_datetime(df['time'])
        df['time'] = df['time'].dt.tz_localize('Africa/Lagos')
        rows = list(df.itertuples(index=False, name=None))
        
        with psycopg.connect(conninfo) as conn:
            with conn.cursor() as cur:
                cur.executemany(
            "INSERT INTO weather_tb (city, time, temperature_2m, precipitation, ingested_at) VALUES (%s, %s, %s, %s, %s)"
            "ON CONFLICT (city, time, ingested_at) DO NOTHING",
            rows,                                   
        )
                