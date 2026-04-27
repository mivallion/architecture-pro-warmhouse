CREATE SCHEMA IF NOT EXISTS cameras;

CREATE TABLE IF NOT EXISTS cameras.cameras (
    device_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_recording BOOLEAN NOT NULL DEFAULT FALSE,
    stream_url VARCHAR,
    last_command VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS cameras.cameras_command_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL REFERENCES cameras.cameras(device_id),
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    command VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_cameras_user_id ON cameras.cameras(user_id);
CREATE INDEX IF NOT EXISTS idx_cameras_house_id ON cameras.cameras(house_id);
CREATE INDEX IF NOT EXISTS idx_cameras_cmd_log_device ON cameras.cameras_command_log(device_id);

-- Telemetry history table
CREATE TABLE IF NOT EXISTS cameras.cameras_telemetry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL,
    is_recording BOOLEAN,
    stream_url VARCHAR,
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_cameras_telemetry_device_time ON cameras.cameras_telemetry(device_id, recorded_at DESC);
