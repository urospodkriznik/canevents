# Canary Islands Events Scraper

Python scraper service for extracting events from various sources and inserting them into Supabase.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers (if using Playwright):
```bash
playwright install chromium
```

3. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Supabase credentials
```

Required environment variables:
- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_SERVICE_ROLE_KEY`: Your Supabase service role key (not anon key)

## Creating a New Scraper

1. Copy `scrapers/generic_scraper.py` to a new file (e.g., `scrapers/grancanaria_events.py`)

2. Update the class name and implement the scraping logic:
```python
from scrapers.base_scraper import BaseScraper
from normalizers import normalize_date, normalize_text, detect_island, categorize_event_type

class GranCanariaEventsScraper(BaseScraper):
    def __init__(self):
        super().__init__(use_playwright=False)  # Set True if JS required
        self.source_urls = ["https://example.com/events"]
    
    def get_source_name(self) -> str:
        return "Gran Canaria Tourism Board"
    
    def scrape_events(self) -> List[Dict]:
        events = []
        for url in self.source_urls:
            html = self.fetch_url(url)
            if html:
                soup = self.parse_html(html)
                # Extract events...
        return events
```

3. Register your scraper in `main.py`:
```python
from scrapers.grancanaria_events import GranCanariaEventsScraper

SCRAPER_REGISTRY = [
    GenericScraper,
    GranCanariaEventsScraper,
]
```

## Usage

Run all scrapers:
```bash
python main.py
```

Run a specific scraper:
```bash
python main.py --scraper generic
```

Dry run (don't insert into database):
```bash
python main.py --dry-run
```

## Data Normalization

Use functions from `normalizers.py` to standardize data:
- `normalize_date()`: Convert dates to ISO format
- `normalize_text()`: Clean HTML and whitespace
- `detect_island()`: Detect island from location/title
- `categorize_event_type()`: Categorize event type
- `normalize_location()`: Clean location strings

## Event Data Format

Events should be dictionaries with the following keys:
- `title` (required): Event title
- `description` (optional): Event description
- `date_start` (required): Start date in ISO format
- `date_end` (optional): End date in ISO format
- `location` (optional): Location string
- `island` (optional): Island code (e.g., 'gran-canaria')
- `event_type` (optional): Event type code (e.g., 'concert')
- `ticket_url` (optional): URL to buy tickets
- `official_url` (optional): Official event URL
- `parking_info` (optional): Parking information
- `venue` (optional): Venue name
- `lang` (optional): Language code ('en' or 'es', default 'en')

