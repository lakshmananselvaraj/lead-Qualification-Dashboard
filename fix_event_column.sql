-- Fix lead_events table column name from event_data to metadata
-- Run this in Supabase SQL Editor

-- Option 1: Rename the column (preserves existing data)
ALTER TABLE lead_events RENAME COLUMN event_data TO metadata;

-- Verify
SELECT column_name, data_type 
FROM information_schema.columns
WHERE table_name = 'lead_events'
ORDER BY ordinal_position;
