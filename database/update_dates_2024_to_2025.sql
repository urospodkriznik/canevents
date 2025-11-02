-- Update all event dates from 2024 to 2025
-- This script updates both the events and events_candidates tables

-- Update events table
UPDATE events
SET 
  date_start = date_start + INTERVAL '1 year',
  date_end = CASE 
    WHEN date_end IS NOT NULL THEN date_end + INTERVAL '1 year'
    ELSE NULL
  END,
  updated_at = NOW()
WHERE date_start >= '2024-01-01' AND date_start < '2025-01-01';

-- Update events_candidates table (if you have any)
UPDATE events_candidates
SET 
  date_start = date_start + INTERVAL '1 year',
  date_end = CASE 
    WHEN date_end IS NOT NULL THEN date_end + INTERVAL '1 year'
    ELSE NULL
  END,
  updated_at = NOW()
WHERE date_start >= '2024-01-01' AND date_start < '2025-01-01';

-- Verify the update
SELECT 
  COUNT(*) as total_events_updated,
  MIN(date_start) as earliest_date,
  MAX(date_start) as latest_date
FROM events;

