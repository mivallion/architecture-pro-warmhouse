CREATE SCHEMA IF NOT EXISTS scripts;

CREATE TABLE IF NOT EXISTS scripts.scripts (
    script_id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    name VARCHAR NOT NULL,
    content TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS scripts.scripts_execution_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    script_id VARCHAR(36) NOT NULL REFERENCES scripts.scripts(script_id),
    user_id VARCHAR(36) NOT NULL,
    house_id VARCHAR(36) NOT NULL,
    device_id VARCHAR(36),
    action VARCHAR NOT NULL,
    status VARCHAR NOT NULL,
    executed_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_scripts_house_active ON scripts.scripts(house_id, is_active);
CREATE INDEX IF NOT EXISTS idx_scripts_condition_device ON scripts.scripts ((content::jsonb->'condition'->>'device_id'));
