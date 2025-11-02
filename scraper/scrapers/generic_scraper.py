"""
Generic scraper template for Canary Islands Events Platform

This is a template that can be copied and customized for specific event sources.
To create a new scraper:
1. Copy this file to a new file (e.g., grancanaria_events.py)
2. Replace GenericScraper with your scraper class name
3. Implement the scrape_events() method with your specific logic
4. Update get_source_name() with the actual source name
5. Add your scraper to the registry in main.py
"""
from typing import List, Dict
from scrapers.base_scraper import BaseScraper


class GenericScraper(BaseScraper):
    """
    Generic scraper template.
    
    Customize this class for specific event sources.
    """
    
    def __init__(self):
        # Set use_playwright=True if the site requires JavaScript
        super().__init__(use_playwright=False)
        
        # Add your source URLs here
        self.source_urls = [
            # "https://example.com/events",
            # "https://example.com/festivals",
        ]
    
    def get_source_name(self) -> str:
        """Return the source name for tracking."""
        return "Generic Event Source"
    
    def scrape_events(self) -> List[Dict]:
        """
        Main scraping logic.
        
        Customize this method to extract events from your source.
        
        Example implementation:
        1. Fetch the source URL(s)
        2. Parse HTML/JSON/ICS
        3. Extract event data
        4. Normalize data using normalizers.py functions
        5. Return list of event dictionaries
        """
        events = []
        
        # TODO: Implement your scraping logic here
        # Example:
        # for url in self.source_urls:
        #     html = self.fetch_url(url)
        #     if html:
        #         soup = self.parse_html(html)
        #         # Extract events from soup
        #         # events.extend(extracted_events)
        
        return events
    
    def extract_events_from_page(self, soup) -> List[Dict]:
        """
        Helper method to extract events from a parsed HTML page.
        
        Customize this method based on your source's HTML structure.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of event dictionaries
        """
        events = []
        
        # TODO: Find event elements using CSS selectors
        # Example:
        # event_elements = soup.select('.event-item')
        # for element in event_elements:
        #     event = {
        #         'title': element.select_one('.title').get_text(strip=True),
        #         'description': element.select_one('.description').get_text(strip=True),
        #         'date_start': self.parse_date(element.select_one('.date').get_text()),
        #         # ... more fields
        #     }
        #     events.append(event)
        
        return events
    
    def parse_date(self, date_string: str) -> str:
        """
        Parse date string to ISO format.
        
        Use normalizers.normalize_date() for standardization.
        
        Args:
            date_string: Date string from source
            
        Returns:
            ISO format date string (YYYY-MM-DDTHH:MM:SS)
        """
        # TODO: Implement date parsing based on your source format
        # Example:
        # from normalizers import normalize_date
        # return normalize_date(date_string)
        
        return ""

