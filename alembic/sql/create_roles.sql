-- SQL script to create roles for Task 4
-- Run this script from DBeaver or psql as superuser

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
