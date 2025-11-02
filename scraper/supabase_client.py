"""
Supabase client for inserting scraped events into the database.
"""
import os
import logging
from typing import List, Dict, Optional
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class SupabaseEventClient:
    """
    Client for managing events in Supabase.
    """
    
    def __init__(self):
        """Initialize Supabase client."""
        supabase_url = os.getenv('SUPABASE_URL')
        supabase_key = os.getenv('SUPABASE_SERVICE_ROLE_KEY')
        
        if not supabase_url or not supabase_key:
            raise ValueError(
                "SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY must be set in environment variables"
            )
        
        self.supabase: Client = create_client(supabase_url, supabase_key)
        logger.info("Supabase client initialized")
    
    def get_island_id(self, island_code: str) -> Optional[str]:
        """
        Get island UUID by code.
        
        Args:
            island_code: Island code (e.g., 'gran-canaria')
            
        Returns:
            Island UUID or None
        """
        try:
            response = self.supabase.table('islands').select('id').eq('code', island_code).limit(1).execute()
            if response.data:
                return response.data[0]['id']
        except Exception as e:
            logger.error(f"Error getting island ID for {island_code}: {e}")
        return None
    
    def get_event_type_id(self, event_type_code: str) -> Optional[str]:
        """
        Get event type UUID by code.
        
        Args:
            event_type_code: Event type code (e.g., 'concert')
            
        Returns:
            Event type UUID or None
        """
        try:
            response = self.supabase.table('event_types').select('id').eq('code', event_type_code).limit(1).execute()
            if response.data:
                return response.data[0]['id']
        except Exception as e:
            logger.error(f"Error getting event type ID for {event_type_code}: {e}")
        return None
    
    def insert_events(self, events: List[Dict], source_name: str) -> int:
        """
        Insert events into events_candidates table.
        
        Args:
            events: List of event dictionaries
            source_name: Source name for tracking
            
        Returns:
            Number of events successfully inserted
        """
        if not events:
            logger.info("No events to insert")
            return 0
        
        # Prepare events for insertion
        events_to_insert = []
        for event in events:
            event_data = {
                'title': event.get('title'),
                'description': event.get('description'),
                'date_start': event.get('date_start'),
                'date_end': event.get('date_end'),
                'location': event.get('location'),
                'island': self.get_island_id(event.get('island')) if event.get('island') else None,
                'event_type': self.get_event_type_id(event.get('event_type')) if event.get('event_type') else None,
                'ticket_url': event.get('ticket_url'),
                'official_url': event.get('official_url'),
                'parking_info': event.get('parking_info'),
                'venue': event.get('venue'),
                'lang': event.get('lang', 'en'),
                'status': 'pending',
                'scraped_from': source_name,
            }
            
            # Remove None values for optional fields
            event_data = {k: v for k, v in event_data.items() if v is not None}
            events_to_insert.append(event_data)
        
        if not events_to_insert:
            logger.warning("No valid events to insert after processing")
            return 0
        
        try:
            # Insert events in batches
            batch_size = 100
            inserted_count = 0
            
            for i in range(0, len(events_to_insert), batch_size):
                batch = events_to_insert[i:i + batch_size]
                response = self.supabase.table('events_candidates').insert(batch).execute()
                
                if response.data:
                    inserted_count += len(response.data)
                    logger.info(f"Inserted batch of {len(response.data)} events")
                else:
                    logger.warning(f"Batch insert returned no data")
            
            logger.info(f"Successfully inserted {inserted_count} events from {source_name}")
            return inserted_count
            
        except Exception as e:
            logger.error(f"Error inserting events: {e}", exc_info=True)
            return 0
    
    def check_duplicate(self, title: str, date_start: str) -> bool:
        """
        Check if an event already exists (basic duplicate detection).
        
        Args:
            title: Event title
            date_start: Event start date
            
        Returns:
            True if duplicate exists, False otherwise
        """
        try:
            response = self.supabase.table('events_candidates').select('id').eq('title', title).eq('date_start', date_start).limit(1).execute()
            if response.data:
                return True
            
            # Also check in approved events
            response = self.supabase.table('events').select('id').eq('title', title).eq('date_start', date_start).limit(1).execute()
            return bool(response.data)
        except Exception as e:
            logger.error(f"Error checking duplicate: {e}")
            return False

