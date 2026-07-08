-- Create auth schema
CREATE SCHEMA IF NOT EXISTS auth;

-- Create users table
CREATE TABLE IF NOT EXISTS auth.users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL
);

-- Grant permissions
GRANT USAGE ON SCHEMA auth TO catalog_manager;
GRANT USAGE ON SCHEMA auth TO sales_manager;
GRANT SELECT ON auth.users TO catalog_manager;
GRANT SELECT ON auth.users TO sales_manager;

-- Insert test users
INSERT INTO auth.users (username, password, role) 
VALUES 
    ('cat_man', crypt('catpass', gen_salt('bf')), 'catalog_manager'),
    ('sales_man', crypt('salespass', gen_salt('bf')), 'sales_manager')
ON CONFLICT (username) DO NOTHING;
