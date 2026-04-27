CREATE SCHEMA IF NOT EXISTS gates;

CREATE TABLE IF NOT EXISTS gates.gates (
    device_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_open BOOLEAN NOT NULL DEFAULT FALSE,
    is_locked BOOLEAN NOT NULL DEFAULT FALSE,
    last_command VARCHAR(50),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS gates.gates_command_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL REFERENCES gates.gates(device_id),
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    command VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_gates_user_id ON gates.gates(user_id);
CREATE INDEX IF NOT EXISTS idx_gates_house_id ON gates.gates(house_id);
CREATE INDEX IF NOT EXISTS idx_gates_cmd_log_device ON gates.gates_command_log(device_id);

-- Telemetry history table
CREATE TABLE IF NOT EXISTS gates.gates_telemetry (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(36) NOT NULL,
    is_open BOOLEAN,
    is_locked BOOLEAN,
    recorded_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_gates_telemetry_device_time ON gates.gates_telemetry(device_id, recorded_at DESC);
