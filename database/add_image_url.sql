-- Add image_url column to events and events_candidates tables
ALTER TABLE events ADD COLUMN IF NOT EXISTS image_url TEXT;
ALTER TABLE events_candidates ADD COLUMN IF NOT EXISTS image_url TEXT;

-- Add index for better performance
CREATE INDEX IF NOT EXISTS idx_events_image_url ON events(image_url) WHERE image_url IS NOT NULL;

