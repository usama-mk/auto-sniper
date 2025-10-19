"""
Test script for AutoSniper system
"""

import asyncio
import os
from dotenv import load_dotenv
from src.monitor import CarMonitor
from src.notifications import notifier

async def test_system():
    """Test all system components"""
    print("🤖 Testing AutoSniper System...")
    
    # Load environment variables
    load_dotenv()
    
    # Test 1: Check environment variables
    print("\n1. Checking environment variables...")
    required_vars = [
        "SUPABASE_URL", "SUPABASE_KEY", "GEMINI_API_KEY",
        "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TARGET_WHATSAPP_NUMBER"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file")
        return False
    else:
        print("✅ All environment variables are set")
    
    # Test 2: Test WhatsApp connection
    print("\n2. Testing WhatsApp connection...")
    try:
        whatsapp_ok = await notifier.send_test_message()
        if whatsapp_ok:
            print("✅ WhatsApp test message sent successfully")
        else:
            print("❌ WhatsApp test failed")
    except Exception as e:
        print(f"❌ WhatsApp test error: {e}")
    
    # Test 3: Test scraper
    print("\n3. Testing PakWheels scraper...")
    try:
        from src.scraper import PakWheelsScraper
        async with PakWheelsScraper() as scraper:
            test_listings = await scraper.scrape_car_listings("Honda", "Civic", max_pages=1)
            print(f"✅ Scraper test: Found {len(test_listings)} listings")
            
            if test_listings:
                listing = test_listings[0]
                print(f"   Sample listing: {listing.title} - PKR {listing.price:,.0f}")
    except Exception as e:
        print(f"❌ Scraper test error: {e}")
    
    # Test 4: Test price analyzer
    print("\n4. Testing AI price analyzer...")
    try:
        from src.price_analyzer import PriceAnalyzer
        analyzer = PriceAnalyzer()
        
        if test_listings:
            test_listing = test_listings[0]
            analysis = await analyzer.analyze_listing_price(test_listing)
            print(f"✅ Price analyzer test: {analysis.get('reasoning', 'Analysis completed')}")
        else:
            print("⚠️  No test listings available for price analysis")
    except Exception as e:
        print(f"❌ Price analyzer test error: {e}")
    
    # Test 5: Test database connection
    print("\n5. Testing database connection...")
    try:
        from src.database import db
        # Try to get a simple query
        result = await db.get_recent_listings("Honda", "Civic", days=1)
        print(f"✅ Database test: Connection successful, found {len(result)} recent listings")
    except Exception as e:
        print(f"❌ Database test error: {e}")
    
    print("\n🎉 System test completed!")
    print("\nTo start monitoring, run: python main.py")

if __name__ == "__main__":
    asyncio.run(test_system())
