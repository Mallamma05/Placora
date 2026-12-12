-- Optional reference migration for the additional portal modules.
-- app.py also runs a safe, conditional schema setup automatically at startup.
USE placement_portal;
-- New tables are created by modules.ensure_extra_schema().
-- Existing student/company/application records are not dropped.
