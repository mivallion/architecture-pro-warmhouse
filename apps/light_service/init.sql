CREATE SCHEMA IF NOT EXISTS light;

CREATE TABLE IF NOT EXISTS light.lights (
    device_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_on BOOLEAN NOT NULL DEFAULT FALSE,
    brightness INTEGER NOT NULL DEFAULT 0 CHECK (brightness >= 0 AND brightness <= 100),
    last_command VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS light.lights_command_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL REFERENCES light.lights(device_id),
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    command VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_lights_user_id ON light.lights(user_id);
CREATE INDEX IF NOT EXISTS idx_lights_house_id ON light.lights(house_id);
CREATE INDEX IF NOT EXISTS idx_lights_cmd_log_device ON light.lights_command_log(device_id);

-- Telemetry history table
CREATE TABLE IF NOT EXISTS light.lights_telemetry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL,
    is_on BOOLEAN,
    brightness INT,
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_lights_telemetry_device_time ON light.lights_telemetry(device_id, recorded_at DESC);
