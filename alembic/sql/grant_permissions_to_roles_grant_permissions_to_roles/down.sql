-- Revoke privileges
REVOKE ALL ON SCHEMA catalog FROM catalog_manager;
REVOKE ALL ON ALL TABLES IN SCHEMA catalog FROM catalog_manager;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA catalog FROM catalog_manager;
REVOKE ALL ON SCHEMA sales FROM sales_manager;
REVOKE ALL ON ALL TABLES IN SCHEMA sales FROM sales_manager;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA sales FROM sales_manager;
REVOKE USAGE ON SCHEMA catalog FROM sales_manager;
REVOKE SELECT ON ALL TABLES IN SCHEMA catalog FROM sales_manager;
REVOKE SELECT ON ALL SEQUENCES IN SCHEMA catalog FROM sales_manager;
REVOKE catalog_manager FROM supervisor;
REVOKE sales_manager FROM supervisor;
REVOKE USAGE ON SCHEMA auth FROM catalog_manager;
REVOKE USAGE ON SCHEMA auth FROM sales_manager;
REVOKE USAGE ON SCHEMA auth FROM supervisor;
REVOKE SELECT ON auth.users FROM catalog_manager;
REVOKE SELECT ON auth.users FROM sales_manager;
REVOKE SELECT ON auth.users FROM supervisor;

-- Drop roles
DROP ROLE IF EXISTS catalog_manager;
DROP ROLE IF EXISTS sales_manager;
DROP ROLE IF EXISTS supervisor;
