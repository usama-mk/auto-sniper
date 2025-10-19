"""
Data models for AutoSniper
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum

class CarCondition(str, Enum):
    USED = "used"
    NEW = "new"
    REFURBISHED = "refurbished"

class CarListing(BaseModel):
    """Model for car listing data"""
    id: Optional[str] = None
    title: str
    make: str
    model: str
    year: int
    price: float
    mileage: Optional[int] = None
    condition: CarCondition = CarCondition.USED
    location: str
    url: str
    image_url: Optional[str] = None
    description: Optional[str] = None
    phone_number: Optional[str] = None
    posted_date: Optional[datetime] = None
    is_scam: bool = False
    market_price: Optional[float] = None
    price_difference_percentage: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class PriceBaseline(BaseModel):
    """Model for price baseline data"""
    id: Optional[str] = None
    make: str
    model: str
    year: int
    average_price: float
    min_price: float
    max_price: float
    sample_size: int
    last_updated: datetime = Field(default_factory=datetime.now)

class Alert(BaseModel):
    """Model for alert data"""
    id: Optional[str] = None
    listing_id: str
    message: str
    sent_at: datetime = Field(default_factory=datetime.now)
    whatsapp_sent: bool = False

class ScrapingSession(BaseModel):
    """Model for tracking scraping sessions"""
    id: Optional[str] = None
    started_at: datetime = Field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    listings_found: int = 0
    alerts_sent: int = 0
    errors: List[str] = []
