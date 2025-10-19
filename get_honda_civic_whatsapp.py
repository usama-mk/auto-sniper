"""
Get Honda Civic listings and send to WhatsApp
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from scraper import PakWheelsScraper
from notifications import WhatsAppNotifier

async def get_honda_civic_and_send_whatsapp():
    """Get Honda Civic listings and send to WhatsApp"""
    
    print("🚗 Getting Honda Civic Listings and Sending to WhatsApp")
    print("=" * 60)
    
    scraper = PakWheelsScraper()
    notification_manager = WhatsAppNotifier()
    
    try:
        # Initialize the scraper
        await scraper.init_session()
        
        # Get Honda Civic listings
        print("🔍 Scraping Honda Civic listings...")
        listings = await scraper.scrape_specific_models(["Honda Civic"])
        
        print(f"✅ Found {len(listings)} Honda Civic listings")
        
        if listings:
            # Create WhatsApp message with listings
            message = "🚗 *Honda Civic Listings Found!*\n\n"
            
            for i, listing in enumerate(listings[:10]):  # Send first 10 listings
                message += f"*{i+1}. {listing.title}*\n"
                message += f"💰 Price: PKR {listing.price:,.0f}\n"
                message += f"📅 Year: {listing.year}\n"
                message += f"📍 Location: {listing.location}\n"
                message += f"🔗 Link: {listing.url}\n\n"
            
            if len(listings) > 10:
                message += f"... and {len(listings) - 10} more listings available!\n\n"
            
            message += "🤖 Found by AutoSniper AI"
            
            print("📱 Sending WhatsApp message...")
            print("Message preview:")
            print("-" * 40)
            print(message)
            print("-" * 40)
            
            # Send WhatsApp message
            success = notification_manager.send_alert(
                message=message,
                listing_url="https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/"
            )
            
            if success:
                print("✅ WhatsApp message sent successfully!")
            else:
                print("❌ Failed to send WhatsApp message")
                
        else:
            print("❌ No Honda Civic listings found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        await scraper.close()

if __name__ == "__main__":
    asyncio.run(get_honda_civic_and_send_whatsapp())
