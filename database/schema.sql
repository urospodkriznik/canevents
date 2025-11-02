-- Canary Islands Events Platform Database Schema
-- Run this in your Supabase SQL Editor

-- Islands lookup table
CREATE TABLE IF NOT EXISTS islands (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name_en VARCHAR(100) NOT NULL,
  name_es VARCHAR(100) NOT NULL,
  code VARCHAR(50) UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Event types lookup table
CREATE TABLE IF NOT EXISTS event_types (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name_en VARCHAR(100) NOT NULL,
  name_es VARCHAR(100) NOT NULL,
  code VARCHAR(50) UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Events candidates table (scraped events awaiting approval)
CREATE TABLE IF NOT EXISTS events_candidates (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title VARCHAR(500) NOT NULL,
  description TEXT,
  date_start TIMESTAMPTZ NOT NULL,
  date_end TIMESTAMPTZ,
  location VARCHAR(500),
  island UUID REFERENCES islands(id),
  event_type UUID REFERENCES event_types(id),
  ticket_url TEXT,
  official_url TEXT,
  parking_info TEXT,
  venue VARCHAR(500),
  price DECIMAL(10, 2),
  lang VARCHAR(2) DEFAULT 'en' CHECK (lang IN ('en', 'es')),
  status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
  scraped_from TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Events table (approved published events)
CREATE TABLE IF NOT EXISTS events (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title VARCHAR(500) NOT NULL,
  description TEXT,
  date_start TIMESTAMPTZ NOT NULL,
  date_end TIMESTAMPTZ,
  location VARCHAR(500),
  island UUID REFERENCES islands(id),
  event_type UUID REFERENCES event_types(id),
  ticket_url TEXT,
  official_url TEXT,
  parking_info TEXT,
  venue VARCHAR(500),
  price DECIMAL(10, 2),
  lang VARCHAR(2) DEFAULT 'en' CHECK (lang IN ('en', 'es')),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_events_date_start ON events(date_start);
CREATE INDEX IF NOT EXISTS idx_events_island ON events(island);
CREATE INDEX IF NOT EXISTS idx_events_event_type ON events(event_type);
CREATE INDEX IF NOT EXISTS idx_events_lang ON events(lang);
CREATE INDEX IF NOT EXISTS idx_events_candidates_status ON events_candidates(status);
CREATE INDEX IF NOT EXISTS idx_events_candidates_date_start ON events_candidates(date_start);

-- Insert initial data: Islands
INSERT INTO islands (name_en, name_es, code) VALUES
  ('Gran Canaria', 'Gran Canaria', 'gran-canaria'),
  ('Tenerife', 'Tenerife', 'tenerife'),
  ('Lanzarote', 'Lanzarote', 'lanzarote'),
  ('Fuerteventura', 'Fuerteventura', 'fuerteventura'),
  ('La Palma', 'La Palma', 'la-palma'),
  ('La Gomera', 'La Gomera', 'la-gomera'),
  ('El Hierro', 'El Hierro', 'el-hierro')
ON CONFLICT (code) DO NOTHING;

-- Insert initial data: Event Types
INSERT INTO event_types (name_en, name_es, code) VALUES
  ('Concert', 'Concierto', 'concert'),
  ('Exhibition', 'Exposición', 'exhibition'),
  ('Festival', 'Festival', 'festival'),
  ('Club Night', 'Noche de Club', 'club-night'),
  ('Theater', 'Teatro', 'theater'),
  ('Sports', 'Deportes', 'sports'),
  ('Other', 'Otro', 'other')
ON CONFLICT (code) DO NOTHING;

-- Row Level Security (RLS) Policies

-- Enable RLS on all tables
ALTER TABLE islands ENABLE ROW LEVEL SECURITY;
ALTER TABLE event_types ENABLE ROW LEVEL SECURITY;
ALTER TABLE events ENABLE ROW LEVEL SECURITY;
ALTER TABLE events_candidates ENABLE ROW LEVEL SECURITY;

-- Islands: Public read access
CREATE POLICY "Islands are viewable by everyone" ON islands
  FOR SELECT USING (true);

-- Event types: Public read access
CREATE POLICY "Event types are viewable by everyone" ON event_types
  FOR SELECT USING (true);

-- Events: Public read access
CREATE POLICY "Events are viewable by everyone" ON events
  FOR SELECT USING (true);

-- Events candidates: Only service role can insert, admin can view/update
-- Note: For scraper, use service_role key
-- For dashboard admin, you can create a policy or use service_role key
CREATE POLICY "Events candidates are viewable by authenticated users" ON events_candidates
  FOR SELECT USING (true);

-- Allow service role to insert into events_candidates (for scraper)
-- This requires using service_role key, not anon key

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers to auto-update updated_at
CREATE TRIGGER update_events_candidates_updated_at BEFORE UPDATE ON events_candidates
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_events_updated_at BEFORE UPDATE ON events
  FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

