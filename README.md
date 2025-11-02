# Canary Islands Events Platform

A modern, bilingual (EN/ES) events platform for the Canary Islands built with Nuxt 3, Vuetify, and Supabase.

## Features

- 📅 Calendar and List views for events
- 🏝️ Filter by island, event type, and date range
- 🌍 Bilingual support (English/Spanish)
- 📱 Responsive Material Design 3 UI
- 🤖 Python scraper service for event extraction
- ✅ Admin approval workflow via Supabase dashboard

## Tech Stack

- **Frontend**: Nuxt 3 + Vuetify 3 + TypeScript
- **Database**: Supabase (PostgreSQL)
- **Scraper**: Python + Playwright/BeautifulSoup
- **Deployment**: Vercel/Netlify (frontend) + Supabase (database) + Railway/Render (scraper)

## Project Structure

```
canaryevents/
├── frontend/              # Nuxt 3 + Vuetify app
├── scraper/               # Python scraper service
├── database/              # SQL schema files
└── README.md
```

## Setup Instructions

### 1. Supabase Setup

1. **Create Supabase Account**
   - Go to [supabase.com](https://supabase.com)
   - Sign up for a free account
   - Create a new project

2. **Get Your Credentials**
   - In your Supabase project dashboard, go to Settings → API
   - Copy your Project URL
   - Copy your `anon/public` key (for frontend)
   - Copy your `service_role` key (for scraper - keep this secret!)

3. **Run Database Schema**
   - In Supabase dashboard, go to SQL Editor
   - Open `database/schema.sql` from this repository
   - Copy and paste the entire SQL script
   - Click "Run" to execute
   - This creates all tables, indexes, and RLS policies

### 2. Frontend Setup

1. **Navigate to frontend directory**:
```bash
cd frontend
```

2. **Install dependencies**:
```bash
npm install
```

3. **Configure environment variables**:
Create a `.env` file in the `frontend` directory:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
```

4. **Run development server**:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### 3. Scraper Setup

1. **Navigate to scraper directory**:
```bash
cd scraper
```

2. **Create virtual environment (recommended)**:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Install Playwright browsers** (if using Playwright scrapers):
```bash
playwright install chromium
```

5. **Configure environment variables**:
Create a `.env` file in the `scraper` directory:
```env
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
```

6. **Test the scraper**:
```bash
python main.py --dry-run
```

## Database Schema

### Tables

- **islands**: Lookup table for Canary Islands
- **event_types**: Lookup table for event categories
- **events_candidates**: Scraped events awaiting approval
- **events**: Approved published events

### Key Fields

- `title`: Event title (required)
- `description`: Event description
- `date_start`: Start date/time (required, ISO format)
- `date_end`: End date/time (ISO format)
- `location`: Location string
- `island`: Reference to islands table
- `event_type`: Reference to event_types table
- `ticket_url`: URL to buy tickets
- `official_url`: Official event URL
- `parking_info`: Parking information
- `venue`: Venue name
- `lang`: Language code ('en' or 'es')

## Admin Workflow (Supabase Dashboard)

### Approving Events

1. **Access Supabase Dashboard**
   - Go to your Supabase project dashboard
   - Navigate to Table Editor → `events_candidates`

2. **Review Pending Events**
   - Filter by `status = 'pending'` to see new scraped events
   - Review event details (title, date, location, etc.)

3. **Approve an Event**
   - Click on the event row
   - Review all fields
   - Copy the entire row data
   - Navigate to Table Editor → `events`
   - Click "Insert" → "Insert row"
   - Paste the data (excluding `status` and `scraped_from` fields)
   - Click "Save"
   - Go back to `events_candidates` table
   - Update the event's `status` to `'approved'`

4. **Reject an Event**
   - Simply update the `status` field to `'rejected'` in `events_candidates` table

### Manual Event Entry

1. Go to Table Editor → `events`
2. Click "Insert" → "Insert row"
3. Fill in the required fields:
   - `title` (required)
   - `date_start` (required, ISO format: YYYY-MM-DDTHH:MM:SS)
   - Select `island` and `event_type` from dropdowns
   - Add optional fields as needed
4. Click "Save"

## Creating Custom Scrapers

1. **Copy the generic template**:
```bash
cp scraper/scrapers/generic_scraper.py scraper/scrapers/my_scraper.py
```

2. **Customize the scraper**:
   - Update class name
   - Implement `scrape_events()` method
   - Add source URLs
   - Use normalizers for data standardization

3. **Register in main.py**:
```python
from scrapers.my_scraper import MyScraper

SCRAPER_REGISTRY = [
    GenericScraper,
    MyScraper,
]
```

See `scraper/README.md` for detailed instructions.

## Deployment

### Frontend (Vercel/Netlify)

1. **Vercel**:
   - Push code to GitHub
   - Import project in Vercel
   - Add environment variables in Vercel dashboard
   - Deploy

2. **Netlify**:
   - Push code to GitHub
   - Connect repository in Netlify
   - Build command: `cd frontend && npm install && npm run build`
   - Publish directory: `frontend/.output/public`
   - Add environment variables in Netlify dashboard

### Database

Supabase database is already hosted. Ensure RLS policies are configured correctly for production.

### Scraper (Railway/Render)

1. **Railway**:
   - Create new project
   - Connect GitHub repository
   - Set working directory to `scraper`
   - Add environment variables
   - Deploy

2. **Render**:
   - Create new Web Service
   - Connect repository
   - Root directory: `scraper`
   - Build command: `pip install -r requirements.txt`
   - Start command: `python main.py`
   - Add environment variables

3. **Schedule with Cron**:
   - Set up cron job to run `python main.py` periodically
   - Or use Railway's cron jobs / Render's scheduled tasks

## Environment Variables

### Frontend (.env)
```
SUPABASE_URL=your_supabase_project_url
SUPABASE_ANON_KEY=your_supabase_anon_key
```

### Scraper (.env)
```
SUPABASE_URL=your_supabase_project_url
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
```

⚠️ **Important**: Never commit `.env` files to version control!

## Development

### Frontend Development

```bash
cd frontend
npm run dev      # Development server
npm run build    # Build for production
npm run preview  # Preview production build
```

### Scraper Development

```bash
cd scraper
python main.py                    # Run all scrapers
python main.py --scraper generic  # Run specific scraper
python main.py --dry-run          # Test without database insert
```

## Troubleshooting

### Frontend Issues

- **Supabase connection errors**: Check environment variables are set correctly
- **Calendar not showing**: Ensure events have valid `date_start` in ISO format
- **i18n not working**: Check locale files exist in `locales/` directory

### Scraper Issues

- **Import errors**: Ensure virtual environment is activated and dependencies installed
- **Supabase insert fails**: Verify `SUPABASE_SERVICE_ROLE_KEY` is set (not anon key)
- **Playwright errors**: Run `playwright install chromium`

### Database Issues

- **RLS policy errors**: Check Row Level Security policies in Supabase dashboard
- **Foreign key errors**: Ensure islands and event_types tables have initial data

## Contributing

1. Create custom scrapers by extending `BaseScraper`
2. Use normalizers for data standardization
3. Test scrapers with `--dry-run` flag
4. Follow the existing code structure and patterns

## License

MIT License - feel free to use this project for your own events platform!

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Supabase dashboard for database issues
3. Check scraper logs for scraping errors

