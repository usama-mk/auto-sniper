"""
Test the fixed scraper with correct PakWheels URL format
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scraper import PakWheelsScraper

async def test_fixed_scraper():
    """Test the fixed scraper with Honda Civic 2022"""
    
    print("🔍 Testing Fixed PakWheels Scraper")
    print("=" * 50)
    
    scraper = PakWheelsScraper()
    
    try:
        # Initialize the scraper
        await scraper.init_session()
        
        # Test Honda Civic 2022
        print("🚗 Testing Honda Civic 2022...")
        listings = await scraper.scrape_specific_models(["Honda Civic"])
        
        print(f"✅ Found {len(listings)} listings")
        
        for i, listing in enumerate(listings[:5]):  # Show first 5
            print(f"\n📋 Listing {i+1}:")
            print(f"   Title: {listing.title}")
            print(f"   Price: {listing.price}")
            print(f"   Year: {listing.year}")
            print(f"   Mileage: {listing.mileage}")
            print(f"   Location: {listing.location}")
            print(f"   URL: {listing.url}")
        
        if len(listings) > 5:
            print(f"\n... and {len(listings) - 5} more listings")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(test_fixed_scraper())
