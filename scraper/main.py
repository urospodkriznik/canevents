"""
Main entry point for the Canary Islands Events scraper service.

Usage:
    python main.py                    # Run all scrapers
    python main.py --scraper generic  # Run specific scraper
    python main.py --dry-run          # Don't insert into database
"""
import argparse
import logging
import sys
from typing import List, Type
from scrapers.base_scraper import BaseScraper
from scrapers.generic_scraper import GenericScraper
from supabase_client import SupabaseEventClient

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Registry of all scrapers
SCRAPER_REGISTRY: List[Type[BaseScraper]] = [
    GenericScraper,
    # Add more scrapers here as you create them
    # GranCanariaEventsScraper,
    # TenerifeFestivalsScraper,
]


def get_scraper_by_name(name: str) -> Type[BaseScraper] | None:
    """Get scraper class by name."""
    name_lower = name.lower()
    for scraper_class in SCRAPER_REGISTRY:
        if scraper_class.__name__.lower() == name_lower or scraper_class.__name__.lower().replace('scraper', '') == name_lower:
            return scraper_class
    return None


def run_scraper(scraper_class: Type[BaseScraper], dry_run: bool = False) -> int:
    """
    Run a scraper and insert events into database.
    
    Args:
        scraper_class: Scraper class to run
        dry_run: If True, don't insert into database
        
    Returns:
        Number of events inserted
    """
    inserted_count = 0
    
    try:
        with scraper_class() as scraper:
            events = scraper.run()
            
            if not events:
                logger.info(f"No events scraped from {scraper.get_source_name()}")
                return 0
            
            if dry_run:
                logger.info(f"DRY RUN: Would insert {len(events)} events from {scraper.get_source_name()}")
                for event in events:
                    logger.debug(f"  - {event.get('title')} ({event.get('date_start')})")
                return 0
            
            # Insert into database
            client = SupabaseEventClient()
            inserted_count = client.insert_events(events, scraper.get_source_name())
            
    except Exception as e:
        logger.error(f"Error running scraper {scraper_class.__name__}: {e}", exc_info=True)
        return 0
    
    return inserted_count


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Canary Islands Events Scraper')
    parser.add_argument(
        '--scraper',
        type=str,
        help='Run specific scraper by name (e.g., "generic")'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Run without inserting into database'
    )
    
    args = parser.parse_args()
    
    logger.info("Starting Canary Islands Events Scraper")
    
    if args.scraper:
        # Run specific scraper
        scraper_class = get_scraper_by_name(args.scraper)
        if not scraper_class:
            logger.error(f"Scraper '{args.scraper}' not found")
            logger.info(f"Available scrapers: {[s.__name__ for s in SCRAPER_REGISTRY]}")
            sys.exit(1)
        
        logger.info(f"Running scraper: {scraper_class.__name__}")
        inserted_count = run_scraper(scraper_class, dry_run=args.dry_run)
        logger.info(f"Inserted {inserted_count} events")
    else:
        # Run all scrapers
        total_inserted = 0
        for scraper_class in SCRAPER_REGISTRY:
            logger.info(f"Running scraper: {scraper_class.__name__}")
            inserted_count = run_scraper(scraper_class, dry_run=args.dry_run)
            total_inserted += inserted_count
        
        logger.info(f"Total events inserted: {total_inserted}")


if __name__ == '__main__':
    main()

