---========== FIWARE Environment ===========

--- Check which timeseries tables exit
SELECT * FROM md_ets_metadata

---========== WeatherStation data in TimescaleDB ===========

--Checking WeatherObserved data 
SELECT entity_id, COUNT(entity_id) AS count, 
MIN(dateobserved), MAX(dateobserved)
FROM etweatherobserved 
GROUP BY entity_id
ORDER BY entity_id

SELECT dateobserved, temperature, relativehumidity 
FROM etweatherobserved 
ORDER BY dateobserved DESC
LIMIT 10


--Checking BatteryStatus data 
SELECT entity_id, COUNT(entity_id) AS count, 
MIN(dateobserved), MAX(dateobserved)
FROM etbatterystatus
GROUP BY entity_id
ORDER BY entity_id

--Checking DeviceMeasurement data 
SELECT entity_id, COUNT(entity_id) AS count, 
MIN(dateobserved), MAX(dateobserved)
FROM etdevicemeasurement
GROUP BY entity_id
ORDER BY entity_id

