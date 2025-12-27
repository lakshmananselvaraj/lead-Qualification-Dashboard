-- Add missing active_projects column to lead_scores table
-- Run this in Supabase SQL Editor

ALTER TABLE lead_scores 
ADD COLUMN IF NOT EXISTS active_projects INTEGER;

-- Verify the column was added
SELECT column_name, data_type 
FROM information_schema.columns
WHERE table_name = 'lead_scores'
ORDER BY ordinal_position;
