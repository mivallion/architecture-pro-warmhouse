CREATE SCHEMA IF NOT EXISTS identity;

CREATE TABLE IF NOT EXISTS identity.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS identity.houses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    owner_id UUID NOT NULL REFERENCES identity.users(id),
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS identity.refresh_tokens (
    hash VARCHAR(64) PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES identity.users(id),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_houses_owner_id ON identity.houses(owner_id);
CREATE INDEX IF NOT EXISTS idx_refresh_tokens_user_id ON identity.refresh_tokens(user_id);

-- Seed default user (password: "password123")
INSERT INTO identity.users (id, email, password_hash, name)
VALUES (
    gen_random_uuid(),
    'demo@warmhouse.local',
    '$2b$12$Hta1veISIrzNOFIWh7Cdv.mevX7k/Y07v7nwPlryxO1GQltbBImp6',
    'Demo User'
) ON CONFLICT (email) DO NOTHING;
CREATE TABLE IF NOT EXISTS identity.house_modules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    house_id UUID NOT NULL REFERENCES identity.houses(id),
    module_type VARCHAR(50) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    activated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    UNIQUE(house_id, module_type)
);
