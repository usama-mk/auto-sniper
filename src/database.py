"""
Database operations for AutoSniper
"""

import asyncio
from typing import List, Optional
from datetime import datetime
from supabase import create_client, Client
from src.config import Config
from src.models import CarListing, PriceBaseline, Alert, ScrapingSession, CarCondition

class Database:
    def __init__(self):
        self.supabase: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
    
    async def init_tables(self):
        """Initialize database tables if they don't exist"""
        # This would typically be done through Supabase dashboard
        # For now, we'll assume tables exist
        pass
    
    async def save_listing(self, listing: CarListing) -> str:
        """Save a car listing to the database"""
        try:
            result = self.supabase.table("car_listings").insert({
                "title": listing.title,
                "make": listing.make,
                "model": listing.model,
                "year": listing.year,
                "price": listing.price,
                "mileage": listing.mileage,
                "condition": listing.condition.value,
                "location": listing.location,
                "url": listing.url,
                "image_url": listing.image_url,
                "description": listing.description,
                "phone_number": listing.phone_number,
                "posted_date": listing.posted_date.isoformat() if listing.posted_date else None,
                "is_scam": listing.is_scam,
                "market_price": listing.market_price,
                "price_difference_percentage": listing.price_difference_percentage,
                "created_at": listing.created_at.isoformat(),
                "updated_at": listing.updated_at.isoformat()
            }).execute()
            
            if result.data:
                return result.data[0]["id"]
            return None
        except Exception as e:
            print(f"Error saving listing: {e}")
            return None
    
    async def get_listing_by_url(self, url: str) -> Optional[CarListing]:
        """Get a listing by URL"""
        try:
            result = self.supabase.table("car_listings").select("*").eq("url", url).execute()
            if result.data:
                data = result.data[0]
                return CarListing(
                    id=data["id"],
                    title=data["title"],
                    make=data["make"],
                    model=data["model"],
                    year=data["year"],
                    price=data["price"],
                    mileage=data["mileage"],
                    condition=CarCondition(data["condition"]),
                    location=data["location"],
                    url=data["url"],
                    image_url=data["image_url"],
                    description=data["description"],
                    phone_number=data["phone_number"],
                    posted_date=datetime.fromisoformat(data["posted_date"]) if data["posted_date"] else None,
                    is_scam=data["is_scam"],
                    market_price=data["market_price"],
                    price_difference_percentage=data["price_difference_percentage"],
                    created_at=datetime.fromisoformat(data["created_at"]),
                    updated_at=datetime.fromisoformat(data["updated_at"])
                )
            return None
        except Exception as e:
            print(f"Error getting listing: {e}")
            return None
    
    async def get_price_baseline(self, make: str, model: str, year: int) -> Optional[PriceBaseline]:
        """Get price baseline for a specific car model"""
        try:
            result = self.supabase.table("price_baselines").select("*").eq("make", make).eq("model", model).eq("year", year).execute()
            if result.data:
                data = result.data[0]
                return PriceBaseline(
                    id=data["id"],
                    make=data["make"],
                    model=data["model"],
                    year=data["year"],
                    average_price=data["average_price"],
                    min_price=data["min_price"],
                    max_price=data["max_price"],
                    sample_size=data["sample_size"],
                    last_updated=datetime.fromisoformat(data["last_updated"])
                )
            return None
        except Exception as e:
            print(f"Error getting price baseline: {e}")
            return None
    
    async def save_price_baseline(self, baseline: PriceBaseline) -> str:
        """Save or update price baseline"""
        try:
            # Check if baseline exists
            existing = await self.get_price_baseline(baseline.make, baseline.model, baseline.year)
            
            if existing:
                # Update existing baseline
                result = self.supabase.table("price_baselines").update({
                    "average_price": baseline.average_price,
                    "min_price": baseline.min_price,
                    "max_price": baseline.max_price,
                    "sample_size": baseline.sample_size,
                    "last_updated": baseline.last_updated.isoformat()
                }).eq("id", existing.id).execute()
            else:
                # Insert new baseline
                result = self.supabase.table("price_baselines").insert({
                    "make": baseline.make,
                    "model": baseline.model,
                    "year": baseline.year,
                    "average_price": baseline.average_price,
                    "min_price": baseline.min_price,
                    "max_price": baseline.max_price,
                    "sample_size": baseline.sample_size,
                    "last_updated": baseline.last_updated.isoformat()
                }).execute()
            
            if result.data:
                return result.data[0]["id"]
            return None
        except Exception as e:
            print(f"Error saving price baseline: {e}")
            return None
    
    async def get_recent_listings(self, make: str, model: str, days: int = 30) -> List[CarListing]:
        """Get recent listings for a specific car model"""
        try:
            from datetime import timedelta
            cutoff_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days)
            
            result = self.supabase.table("car_listings").select("*").eq("make", make).eq("model", model).gte("created_at", cutoff_date.isoformat()).execute()
            
            listings = []
            for data in result.data:
                listing = CarListing(
                    id=data["id"],
                    title=data["title"],
                    make=data["make"],
                    model=data["model"],
                    year=data["year"],
                    price=data["price"],
                    mileage=data["mileage"],
                    condition=CarCondition(data["condition"]),
                    location=data["location"],
                    url=data["url"],
                    image_url=data["image_url"],
                    description=data["description"],
                    phone_number=data["phone_number"],
                    posted_date=datetime.fromisoformat(data["posted_date"]) if data["posted_date"] else None,
                    is_scam=data["is_scam"],
                    market_price=data["market_price"],
                    price_difference_percentage=data["price_difference_percentage"],
                    created_at=datetime.fromisoformat(data["created_at"]),
                    updated_at=datetime.fromisoformat(data["updated_at"])
                )
                listings.append(listing)
            
            return listings
        except Exception as e:
            print(f"Error getting recent listings: {e}")
            return []
    
    async def save_alert(self, alert: Alert) -> str:
        """Save an alert"""
        try:
            result = self.supabase.table("alerts").insert({
                "listing_id": alert.listing_id,
                "message": alert.message,
                "sent_at": alert.sent_at.isoformat(),
                "whatsapp_sent": alert.whatsapp_sent
            }).execute()
            
            if result.data:
                return result.data[0]["id"]
            return None
        except Exception as e:
            print(f"Error saving alert: {e}")
            return None

# Global database instance
db = Database()

async def init_db():
    """Initialize database"""
    await db.init_tables()
