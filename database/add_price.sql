-- Add price column to events and events_candidates tables
-- Run this in your Supabase SQL Editor

-- Add price column to events table
ALTER TABLE events
ADD COLUMN IF NOT EXISTS price DECIMAL(10, 2);

-- Add price column to events_candidates table
ALTER TABLE events_candidates
ADD COLUMN IF NOT EXISTS price DECIMAL(10, 2);

-- Add comment to explain the price field
COMMENT ON COLUMN events.price IS 'Event price in EUR. NULL means the event is FREE.';
COMMENT ON COLUMN events_candidates.price IS 'Event price in EUR. NULL means the event is FREE.';

