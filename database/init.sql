-- CrimeSpot PostgreSQL Schema
-- Run: psql -U postgres -f init.sql

CREATE DATABASE crimespot;

\c crimespot;

CREATE TABLE IF NOT EXISTS crime_records (
    id SERIAL PRIMARY KEY,
    incident_id VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(100) NOT NULL,
    description TEXT,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    area VARCHAR(150) NOT NULL,
    city VARCHAR(100) DEFAULT 'Metro City',
    reported_at TIMESTAMP NOT NULL,
    severity INTEGER DEFAULT 1,
    status VARCHAR(50) DEFAULT 'reported',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hotspot_predictions (
    id SERIAL PRIMARY KEY,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    area VARCHAR(150) NOT NULL,
    risk_score DOUBLE PRECISION NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    predicted_category VARCHAR(100),
    model_version VARCHAR(50) DEFAULT 'v1',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_crime_category ON crime_records(category);
CREATE INDEX idx_crime_area ON crime_records(area);
CREATE INDEX idx_crime_reported_at ON crime_records(reported_at);
CREATE INDEX idx_hotspot_risk ON hotspot_predictions(risk_level);
