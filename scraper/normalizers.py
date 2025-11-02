"""
Data normalization utilities for event scrapers.

These functions standardize data formats before inserting into the database.
"""
import re
from datetime import datetime
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def normalize_date(date_string: str, format_hints: Optional[List[str]] = None) -> Optional[str]:
    """
    Normalize date string to ISO format (YYYY-MM-DDTHH:MM:SS).
    
    Args:
        date_string: Date string in various formats
        format_hints: Optional list of format strings to try
        
    Returns:
        ISO format date string or None if parsing fails
    """
    if not date_string:
        return None
    
    # Common date formats to try
    formats = format_hints or [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M',
        '%Y-%m-%d',
        '%d/%m/%Y %H:%M:%S',
        '%d/%m/%Y %H:%M',
        '%d/%m/%Y',
        '%m/%d/%Y %H:%M:%S',
        '%m/%d/%Y %H:%M',
        '%m/%d/%Y',
        '%d-%m-%Y %H:%M:%S',
        '%d-%m-%Y %H:%M',
        '%d-%m-%Y',
        '%B %d, %Y %H:%M:%S',
        '%B %d, %Y %H:%M',
        '%B %d, %Y',
        '%d %B %Y %H:%M:%S',
        '%d %B %Y %H:%M',
        '%d %B %Y',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%SZ',
        '%Y-%m-%dT%H:%M:%S%z',
    ]
    
    date_string = date_string.strip()
    
    # Try parsing with each format
    for fmt in formats:
        try:
            dt = datetime.strptime(date_string, fmt)
            return dt.isoformat()
        except ValueError:
            continue
    
    # Try ISO parsing as fallback
    try:
        dt = datetime.fromisoformat(date_string.replace('Z', '+00:00'))
        return dt.isoformat()
    except (ValueError, AttributeError):
        pass
    
    logger.warning(f"Could not parse date: {date_string}")
    return None


def normalize_text(text: Optional[str]) -> Optional[str]:
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text string
        
    Returns:
        Cleaned text string or None
    """
    if not text:
        return None
    
    # Remove HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    
    # Normalize whitespace
    text = ' '.join(text.split())
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text if text else None


def detect_island(location: Optional[str], title: Optional[str] = None) -> Optional[str]:
    """
    Detect island code from location or title text.
    
    Args:
        location: Location string
        title: Optional title string
        
    Returns:
        Island code (e.g., 'gran-canaria') or None
    """
    if not location and not title:
        return None
    
    text = f"{location or ''} {title or ''}".lower()
    
    island_keywords = {
        'gran-canaria': ['gran canaria', 'las palmas', 'las palmas de gran canaria'],
        'tenerife': ['tenerife', 'santa cruz de tenerife', 'san cristóbal de la laguna'],
        'lanzarote': ['lanzarote', 'arrecife'],
        'fuerteventura': ['fuerteventura', 'puerto del rosario'],
        'la-palma': ['la palma', 'santa cruz de la palma'],
        'la-gomera': ['la gomera', 'san sebastián de la gomera'],
        'el-hierro': ['el hierro', 'valverde'],
    }
    
    for code, keywords in island_keywords.items():
        if any(keyword in text for keyword in keywords):
            return code
    
    return None


def categorize_event_type(title: Optional[str], description: Optional[str] = None) -> Optional[str]:
    """
    Categorize event type based on title and description.
    
    Args:
        title: Event title
        description: Optional event description
        
    Returns:
        Event type code (e.g., 'concert') or None
    """
    if not title:
        return None
    
    text = f"{title.lower()} {description.lower() if description else ''}"
    
    type_keywords = {
        'concert': ['concert', 'concierto', 'live music', 'música en vivo'],
        'exhibition': ['exhibition', 'exposición', 'art show', 'galería'],
        'festival': ['festival', 'festivales'],
        'club-night': ['club', 'nightclub', 'discoteca', 'dance', 'baile'],
        'theater': ['theater', 'theatre', 'teatro', 'play', 'obra'],
        'sports': ['sport', 'deporte', 'match', 'game', 'competition', 'competencia'],
    }
    
    for code, keywords in type_keywords.items():
        if any(keyword in text for keyword in keywords):
            return code
    
    return 'other'


def normalize_location(location: Optional[str]) -> Optional[str]:
    """
    Normalize location string.
    
    Args:
        location: Raw location string
        
    Returns:
        Normalized location string or None
    """
    if not location:
        return None
    
    # Clean HTML and whitespace
    location = normalize_text(location)
    
    # Remove common prefixes/suffixes
    location = re.sub(r'^(location|ubicación|dirección):\s*', '', location, flags=re.IGNORECASE)
    
    return location.strip() if location else None

