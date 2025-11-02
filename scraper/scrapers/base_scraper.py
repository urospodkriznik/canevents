"""
Base scraper class for Canary Islands Events Platform
All scrapers should inherit from this class and implement the abstract methods.
"""
import logging
import time
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, Browser, Page

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    Abstract base class for event scrapers.
    
    Subclasses should implement:
    - scrape_events() - Main scraping logic
    - get_source_name() - Return the source name for tracking
    """
    
    def __init__(self, use_playwright: bool = False):
        """
        Initialize the scraper.
        
        Args:
            use_playwright: Whether to use Playwright for JS-heavy sites
        """
        self.use_playwright = use_playwright
        self.browser: Optional[Browser] = None
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def __enter__(self):
        """Context manager entry."""
        if self.use_playwright:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(headless=True)
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.browser:
            self.browser.close()
        if self.use_playwright and hasattr(self, 'playwright'):
            self.playwright.stop()
        self.session.close()
    
    def fetch_url(self, url: str, retries: int = 3, delay: float = 1.0) -> Optional[str]:
        """
        Fetch a URL with retry logic.
        
        Args:
            url: URL to fetch
            retries: Number of retry attempts
            delay: Delay between retries in seconds
            
        Returns:
            HTML content as string, or None if all retries fail
        """
        for attempt in range(retries):
            try:
                if self.use_playwright and self.browser:
                    page = self.browser.new_page()
                    page.goto(url, wait_until='networkidle')
                    content = page.content()
                    page.close()
                    return content
                else:
                    response = self.session.get(url, timeout=30)
                    response.raise_for_status()
                    return response.text
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < retries - 1:
                    time.sleep(delay * (attempt + 1))
                else:
                    logger.error(f"Failed to fetch {url} after {retries} attempts")
                    return None
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML content.
        
        Args:
            html: HTML string
            
        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html, 'lxml')
    
    @abstractmethod
    def scrape_events(self) -> List[Dict]:
        """
        Main scraping method. Must be implemented by subclasses.
        
        Returns:
            List of event dictionaries with the following keys:
            - title: str (required)
            - description: str (optional)
            - date_start: str (ISO format, required)
            - date_end: str (ISO format, optional)
            - location: str (optional)
            - island: str (optional, code from islands table)
            - event_type: str (optional, code from event_types table)
            - ticket_url: str (optional)
            - official_url: str (optional)
            - parking_info: str (optional)
            - venue: str (optional)
            - lang: str ('en' or 'es', default 'en')
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """
        Return the source name for tracking.
        
        Returns:
            Source name string (e.g., "Gran Canaria Tourism Board")
        """
        pass
    
    def run(self) -> List[Dict]:
        """
        Run the scraper and return events.
        
        Returns:
            List of event dictionaries
        """
        logger.info(f"Starting scraper: {self.get_source_name()}")
        try:
            events = self.scrape_events()
            logger.info(f"Scraped {len(events)} events from {self.get_source_name()}")
            return events
        except Exception as e:
            logger.error(f"Error in scraper {self.get_source_name()}: {e}", exc_info=True)
            return []

