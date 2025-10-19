"""
Get sample Honda Civic 2022 links from PakWheels
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scraper import PakWheelsScraper

async def get_sample_links():
    """Get sample Honda Civic 2022 links"""
    
    print("🔍 Getting Sample Honda Civic 2022 Links")
    print("=" * 50)
    
    scraper = PakWheelsScraper()
    
    try:
        # Initialize the scraper
        await scraper.init_session()
        
        # Test Honda Civic 2022 specifically
        print("🚗 Searching for Honda Civic 2022...")
        listings = await scraper.scrape_specific_models(["Honda Civic"])
        
        print(f"✅ Found {len(listings)} Honda Civic listings")
        
        # Filter for 2022 models and show links
        honda_civic_2022_links = []
        
        for listing in listings:
            if listing.year == 2022 or '2022' in listing.title:
                honda_civic_2022_links.append({
                    'title': listing.title,
                    'price': listing.price,
                    'year': listing.year,
                    'location': listing.location,
                    'url': listing.url
                })
        
        print(f"\n🎯 Honda Civic 2022 Listings Found: {len(honda_civic_2022_links)}")
        
        if honda_civic_2022_links:
            print("\n📋 Sample Honda Civic 2022 Links:")
            for i, listing in enumerate(honda_civic_2022_links[:10]):  # Show first 10
                print(f"\n{i+1}. {listing['title']}")
                print(f"   Price: PKR {listing['price']:,.0f}")
                print(f"   Year: {listing['year']}")
                print(f"   Location: {listing['location']}")
                print(f"   URL: {listing['url']}")
        else:
            print("\n❌ No Honda Civic 2022 listings found")
            print("📋 All Honda Civic listings found:")
            for i, listing in enumerate(listings[:5]):
                print(f"\n{i+1}. {listing.title}")
                print(f"   Price: PKR {listing.price:,.0f}")
                print(f"   Year: {listing.year}")
                print(f"   URL: {listing.url}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(get_sample_links())
