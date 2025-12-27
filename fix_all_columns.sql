-- Add ALL missing columns to lead_scores table
-- Run this in Supabase SQL Editor: https://supabase.com/dashboard/project/sadzkabinszilkxupkat/sql

-- Add role column
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS role TEXT;

-- Add company_type column  
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS company_type TEXT;

-- Add project_size column
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS project_size TEXT;

-- Add active_projects column
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS active_projects INTEGER;

-- Add timeline column
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS timeline TEXT;

-- Add raw_message column (for storing original message)
ALTER TABLE lead_scores ADD COLUMN IF NOT EXISTS raw_message TEXT;

-- Verify all columns
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'lead_scores'
ORDER BY ordinal_position;
