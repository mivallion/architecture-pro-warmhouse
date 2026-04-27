CREATE SCHEMA IF NOT EXISTS custom_devices;

CREATE TABLE IF NOT EXISTS custom_devices.custom_devices (
    device_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    protocol VARCHAR NOT NULL,
    state VARCHAR NOT NULL DEFAULT 'off',
    last_command VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS custom_devices.custom_devices_command_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL REFERENCES custom_devices.custom_devices(device_id),
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    command VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_custom_devices_user_id ON custom_devices.custom_devices(user_id);
CREATE INDEX IF NOT EXISTS idx_custom_devices_house_id ON custom_devices.custom_devices(house_id);
CREATE INDEX IF NOT EXISTS idx_custom_devices_cmd_log_device ON custom_devices.custom_devices_command_log(device_id);

-- Telemetry history table
CREATE TABLE IF NOT EXISTS custom_devices.custom_devices_telemetry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL,
    state VARCHAR,
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_custom_devices_telemetry_device_time ON custom_devices.custom_devices_telemetry(device_id, recorded_at DESC);
