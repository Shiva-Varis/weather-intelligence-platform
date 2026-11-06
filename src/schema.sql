CREATE TABLE IF NOT EXISTS weather_tb (
    city VARCHAR(50) NOT NULL,
    time TIMESTAMPTZ NOT NULL,
    temperature_2m FLOAT8 NOT NULL, 
    precipitation FLOAT8 NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (city, time, ingested_at)
);