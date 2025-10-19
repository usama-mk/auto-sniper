"""
Demo script showing all advanced features of AutoSniper
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scraper import PakWheelsScraper
from config_manager import config_manager
from notifications import WhatsAppNotifier

async def demo_advanced_features():
    """Demonstrate all advanced features"""
    
    print("🚗 AutoSniper Advanced Features Demo")
    print("=" * 60)
    
    # Demo 1: Configure advanced filters
    print("\n📝 Demo 1: Advanced Filter Configuration")
    print("-" * 40)
    
    advanced_config = {
        "year_filter": 2022,
        "city_filter": "Lahore",
        "make_filter": "Honda", 
        "model_filter": "Civic",
        "price_range_min": 2000000,  # 2M PKR
        "price_range_max": 6000000,  # 6M PKR
        "price_threshold_percentage": 15.0,  # 15% margin
        "monitored_models": ["Honda Civic", "Toyota Corolla"],
        "scraping_interval_minutes": 3
    }
    
    try:
        updated_config = config_manager.update_config(advanced_config)
        print("✅ Advanced configuration applied:")
        print(f"   🎯 Target: {updated_config['make_filter']} {updated_config['model_filter']} {updated_config['year_filter']}")
        print(f"   📍 Location: {updated_config['city_filter']}")
        print(f"   💰 Price Range: PKR {updated_config['price_range_min']:,.0f} - {updated_config['price_range_max']:,.0f}")
        print(f"   📊 Margin Threshold: {updated_config['price_threshold_percentage']}%")
        print(f"   ⏰ Check Interval: {updated_config['scraping_interval_minutes']} minutes")
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return
    
    # Demo 2: Test scraping with filters
    print("\n🔍 Demo 2: Advanced Scraping with Filters")
    print("-" * 40)
    
    scraper = PakWheelsScraper()
    
    try:
        await scraper.init_session()
        
        print("🚗 Scraping Honda Civic 2022 in Lahore...")
        listings = await scraper.scrape_specific_models(["Honda Civic"])
        
        print(f"✅ Found {len(listings)} listings matching criteria")
        
        if listings:
            print("\n📋 Filtered Results:")
            for i, listing in enumerate(listings[:3]):
                print(f"\n{i+1}. {listing.title}")
                print(f"   💰 Price: PKR {listing.price:,.0f}")
                print(f"   📅 Year: {listing.year}")
                print(f"   📍 Location: {listing.location}")
                print(f"   🔗 URL: {listing.url}")
                
                # Check filters
                year_match = listing.year == config_manager.get_year_filter()
                price_in_range = True
                if config_manager.get_price_range_min() and listing.price < config_manager.get_price_range_min():
                    price_in_range = False
                if config_manager.get_price_range_max() and listing.price > config_manager.get_price_range_max():
                    price_in_range = False
                
                print(f"   ✅ Year match: {'Yes' if year_match else 'No'}")
                print(f"   ✅ Price in range: {'Yes' if price_in_range else 'No'}")
        else:
            print("❌ No listings found with current filters")
            
    except Exception as e:
        print(f"❌ Scraping error: {e}")
    
    finally:
        await scraper.close()
    
    # Demo 3: Margin calculation demo
    print("\n💰 Demo 3: Margin Calculation")
    print("-" * 40)
    
    if listings:
        # Simulate market analysis
        market_price = 5000000  # 5M PKR for 2022 Honda Civic
        test_listing = listings[0]
        
        print(f"📊 Market Analysis:")
        print(f"   🚗 Car: {test_listing.title}")
        print(f"   💰 Listing Price: PKR {test_listing.price:,.0f}")
        print(f"   📈 Market Price: PKR {market_price:,.0f}")
        
        if test_listing.price < market_price:
            price_diff = ((market_price - test_listing.price) / market_price) * 100
            print(f"   📉 Price Difference: {price_diff:.1f}% below market")
            print(f"   🎯 Threshold: {config_manager.get_price_threshold()}%")
            
            if price_diff >= config_manager.get_price_threshold():
                print("   🎉 GOOD DEAL DETECTED! Would trigger alert.")
            else:
                print("   ⚠️  Below threshold. No alert triggered.")
        else:
            print("   ❌ Above market price. No deal.")
    
    # Demo 4: WhatsApp notification demo
    print("\n📱 Demo 4: WhatsApp Notification")
    print("-" * 40)
    
    if listings:
        notifier = WhatsAppNotifier()
        
        # Create demo message
        demo_message = f"""🚗 *AutoSniper Demo Alert*

*Car Found:* {listings[0].title}
*Price:* PKR {listings[0].price:,.0f}
*Year:* {listings[0].year}
*Location:* {listings[0].location}

*Filters Applied:*
• Year: {config_manager.get_year_filter()}
• City: {config_manager.get_city_filter()}
• Price Range: PKR {config_manager.get_price_range_min():,.0f} - {config_manager.get_price_range_max():,.0f}
• Margin Threshold: {config_manager.get_price_threshold()}%

*Link:* {listings[0].url}

🤖 *AutoSniper AI Demo*"""
        
        print("📱 Sending demo WhatsApp message...")
        print("Message preview:")
        print("-" * 30)
        print(demo_message)
        print("-" * 30)
        
        try:
            success = await notifier._send_whatsapp_message(demo_message)
            if success:
                print("✅ Demo WhatsApp message sent successfully!")
            else:
                print("❌ Failed to send demo message")
        except Exception as e:
            print(f"❌ WhatsApp error: {e}")
    
    # Demo 5: Configuration summary
    print("\n⚙️ Demo 5: Current Configuration")
    print("-" * 40)
    
    current_config = config_manager.get_config()
    print("📋 Active Settings:")
    print(f"   🎯 Monitored Models: {', '.join(current_config['monitored_models'])}")
    print(f"   📅 Year Filter: {current_config.get('year_filter', 'All years')}")
    print(f"   📍 City Filter: {current_config.get('city_filter', 'All cities')}")
    print(f"   🚗 Make Filter: {current_config.get('make_filter', 'All makes')}")
    print(f"   🏷️  Model Filter: {current_config.get('model_filter', 'All models')}")
    print(f"   💰 Price Range: PKR {current_config.get('price_range_min', 'No min')} - {current_config.get('price_range_max', 'No max')}")
    print(f"   📊 Margin Threshold: {current_config['price_threshold_percentage']}%")
    print(f"   ⏰ Check Interval: {current_config['scraping_interval_minutes']} minutes")
    
    print("\n🎉 Demo Complete!")
    print("=" * 60)
    print("💡 To use these features:")
    print("   1. Visit http://localhost:8000")
    print("   2. Click '⚙️ Configuration'")
    print("   3. Set your desired filters")
    print("   4. Save configuration")
    print("   5. The system will automatically monitor for deals!")

if __name__ == "__main__":
    asyncio.run(demo_advanced_features())
