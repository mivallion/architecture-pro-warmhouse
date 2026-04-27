from fastapi import FastAPI, Query, Path
from fastapi.responses import JSONResponse
from datetime import datetime
import random
import logging
import sys

# Configure logging to stdout
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

app = FastAPI(title="Temperature API", version="1.0.0")

# Mapping between sensor IDs and locations
SENSOR_TO_LOCATION = {
    "1": "Living Room",
    "2": "Bedroom",
    "3": "Kitchen"
}

LOCATION_TO_SENSOR = {
    "Living Room": "1",
    "Bedroom": "2",
    "Kitchen": "3"
}

# Sensor types and descriptions for random generation
SENSOR_TYPES = ["DHT22", "DS18B20", "BME280", "AM2302", "SHT30"]
DESCRIPTIONS = [
    "Main temperature sensor",
    "Secondary monitoring point",
    "Backup sensor",
    "Precision measurement device",
    "Ambient temperature monitor"
]


def get_location_from_sensor(sensor_id: str) -> str:
    """Get location name from sensor ID."""
    return SENSOR_TO_LOCATION.get(sensor_id, "Unknown")


def get_sensor_from_location(location: str) -> str:
    """Get sensor ID from location name."""
    return LOCATION_TO_SENSOR.get(location, "0")


def generate_temperature_response(location: str, sensor_id: str) -> dict:
    """Generate a temperature response with all required fields."""
    # Random temperature between 15 and 30 degrees
    temperature = round(random.uniform(15.0, 30.0), 2)
    
    # Random unit: celsius or fahrenheit
    unit = random.choice(["celsius", "fahrenheit"])
    
    # Current timestamp in ISO format
    timestamp = datetime.utcnow().isoformat() + "Z"
    
    # Random status
    status = random.choice(["active", "idle", "calibrating", "normal"])
    
    # Random sensor type and description
    sensor_type = random.choice(SENSOR_TYPES)
    description = random.choice(DESCRIPTIONS)
    
    return {
        "value": temperature,
        "unit": unit,
        "timestamp": timestamp,
        "location": location,
        "status": status,
        "sensor_id": sensor_id,
        "sensor_type": sensor_type,
        "description": description
    }


@app.get("/temperature")
async def get_temperature(
    location: str = Query(default="", description="Room name/location"),
    sensorId: str = Query(default="", description="Sensor identifier")
):
    """
    Get random temperature for a given location or sensor ID.
    
    If no location is provided, uses default based on sensor ID.
    If no sensor ID is provided, generates one based on location.
    """
    logger.info(f"Request received - location: '{location}', sensorId: '{sensorId}'")
    
    # If no location is provided, use a default based on sensor ID
    if location == "":
        location = get_location_from_sensor(sensorId)
        logger.info(f"Location resolved from sensorId '{sensorId}': '{location}'")
    
    # If no sensor ID is provided, generate one based on location
    if sensorId == "":
        sensorId = get_sensor_from_location(location)
        logger.info(f"SensorId resolved from location '{location}': '{sensorId}'")
    
    response = generate_temperature_response(location, sensorId)
    
    logger.info(f"Returning temperature: {response['value']}°{response['unit'].upper()[0]} for location: '{location}', sensor_id: '{sensorId}'")
    
    return JSONResponse(content=response)


@app.get("/temperature/{sensor_id}")
async def get_temperature_by_id(
    sensor_id: str = Path(..., description="Sensor identifier")
):
    """
    Get random temperature information for a specific sensor ID.
    """
    logger.info(f"Request received for specific sensor_id: '{sensor_id}'")
    
    # Get location from sensor ID
    location = get_location_from_sensor(sensor_id)
    
    response = generate_temperature_response(location, sensor_id)
    
    logger.info(f"Returning temperature for sensor_id '{sensor_id}': {response['value']}°{response['unit'].upper()[0]} at '{location}'")
    
    return JSONResponse(content=response)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
