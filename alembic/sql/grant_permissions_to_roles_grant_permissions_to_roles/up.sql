-- Create roles
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'catalog_manager') THEN
        CREATE ROLE catalog_manager WITH LOGIN PASSWORD 'catalog123';
    END IF;
    
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'sales_manager') THEN
        CREATE ROLE sales_manager WITH LOGIN PASSWORD 'sales123';
    END IF;
    
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'supervisor') THEN
        CREATE ROLE supervisor WITH LOGIN PASSWORD 'super123';
    END IF;
END
$$;

-- Grant privileges to catalog_manager
GRANT ALL PRIVILEGES ON SCHEMA catalog TO catalog_manager;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA catalog TO catalog_manager;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA catalog TO catalog_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA catalog GRANT ALL ON TABLES TO catalog_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA catalog GRANT ALL ON SEQUENCES TO catalog_manager;

-- Grant privileges to sales_manager
GRANT ALL PRIVILEGES ON SCHEMA sales TO sales_manager;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA sales TO sales_manager;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA sales TO sales_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA sales GRANT ALL ON TABLES TO sales_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA sales GRANT ALL ON SEQUENCES TO sales_manager;

-- sales_manager can read from catalog
GRANT USAGE ON SCHEMA catalog TO sales_manager;
GRANT SELECT ON ALL TABLES IN SCHEMA catalog TO sales_manager;
GRANT SELECT ON ALL SEQUENCES IN SCHEMA catalog TO sales_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA catalog GRANT SELECT ON TABLES TO sales_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA catalog GRANT SELECT ON SEQUENCES TO sales_manager;

-- supervisor has all privileges of both catalog_manager and sales_manager
GRANT catalog_manager TO supervisor;
GRANT sales_manager TO supervisor;

-- Grant read access to auth schema for all roles
GRANT USAGE ON SCHEMA auth TO catalog_manager;
GRANT USAGE ON SCHEMA auth TO sales_manager;
GRANT USAGE ON SCHEMA auth TO supervisor;
GRANT SELECT ON auth.users TO catalog_manager;
GRANT SELECT ON auth.users TO sales_manager;
GRANT SELECT ON auth.users TO supervisor;
ALTER DEFAULT PRIVILEGES IN SCHEMA auth GRANT SELECT ON TABLES TO catalog_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA auth GRANT SELECT ON TABLES TO sales_manager;
ALTER DEFAULT PRIVILEGES IN SCHEMA auth GRANT SELECT ON TABLES TO supervisor;
