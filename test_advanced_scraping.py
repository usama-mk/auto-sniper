"""
Test advanced scraping with filters and margin detection
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scraper import PakWheelsScraper
from config_manager import config_manager

async def test_advanced_scraping():
    """Test advanced scraping with filters"""
    
    print("🔍 Testing Advanced Scraping with Filters")
    print("=" * 60)
    
    # Set up test configuration
    print("📝 Setting up test configuration...")
    test_config = {
        "year_filter": 2022,
        "city_filter": "Lahore", 
        "make_filter": "Honda",
        "model_filter": "Civic",
        "price_range_min": 3000000,  # 3M PKR
        "price_range_max": 8000000,  # 8M PKR
        "price_threshold_percentage": 10.0  # 10% margin
    }
    
    # Update configuration
    try:
        updated_config = config_manager.update_config(test_config)
        print("✅ Configuration updated successfully")
        print(f"   Year Filter: {updated_config.get('year_filter')}")
        print(f"   City Filter: {updated_config.get('city_filter')}")
        print(f"   Make Filter: {updated_config.get('make_filter')}")
        print(f"   Model Filter: {updated_config.get('model_filter')}")
        print(f"   Price Range: PKR {updated_config.get('price_range_min'):,} - {updated_config.get('price_range_max'):,}")
        print(f"   Margin Threshold: {updated_config.get('price_threshold_percentage')}%")
    except Exception as e:
        print(f"❌ Error updating config: {e}")
        return
    
    # Test scraper
    scraper = PakWheelsScraper()
    
    try:
        # Initialize the scraper
        await scraper.init_session()
        
        # Test scraping with filters
        print("\n🚗 Testing scraping with advanced filters...")
        listings = await scraper.scrape_specific_models(["Honda Civic"])
        
        print(f"✅ Found {len(listings)} Honda Civic listings with filters")
        
        if listings:
            print("\n📋 Sample Listings:")
            for i, listing in enumerate(listings[:5]):
                print(f"\n{i+1}. {listing.title}")
                print(f"   Price: PKR {listing.price:,.0f}")
                print(f"   Year: {listing.year}")
                print(f"   Location: {listing.location}")
                print(f"   URL: {listing.url}")
                
                # Check if price is within range
                price_in_range = True
                if config_manager.get_price_range_min() and listing.price < config_manager.get_price_range_min():
                    price_in_range = False
                if config_manager.get_price_range_max() and listing.price > config_manager.get_price_range_max():
                    price_in_range = False
                
                print(f"   Price in range: {'✅' if price_in_range else '❌'}")
        else:
            print("❌ No listings found with current filters")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await scraper.close()
        
    # Test margin calculation
    print("\n💰 Testing margin calculation...")
    if listings:
        # Simulate market price (let's say 5M for 2022 Honda Civic)
        market_price = 5000000
        test_listing = listings[0]
        
        # Calculate percentage difference
        if test_listing.price < market_price:
            price_diff = ((market_price - test_listing.price) / market_price) * 100
            print(f"   Listing price: PKR {test_listing.price:,.0f}")
            print(f"   Market price: PKR {market_price:,.0f}")
            print(f"   Price difference: {price_diff:.1f}% below market")
            print(f"   Threshold: {config_manager.get_price_threshold()}%")
            print(f"   Good deal: {'✅' if price_diff >= config_manager.get_price_threshold() else '❌'}")
        else:
            print(f"   Listing price: PKR {test_listing.price:,.0f}")
            print(f"   Market price: PKR {market_price:,.0f}")
            print("   ❌ Listing is above market price")

if __name__ == "__main__":
    asyncio.run(test_advanced_scraping())
