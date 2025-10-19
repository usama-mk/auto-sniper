"""
Send Honda Civic listings to WhatsApp based on the search results
"""

import asyncio
import sys
import os

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from notifications import WhatsAppNotifier

async def send_honda_civic_whatsapp():
    """Send Honda Civic listings to WhatsApp"""
    
    print("🚗 Sending Honda Civic Listings to WhatsApp")
    print("=" * 50)
    
    notification_manager = WhatsAppNotifier()
    
    try:
        # Create WhatsApp message with Honda Civic listings
        # Based on the search results from https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?page=3
        message = """🚗 *Honda Civic Listings Found!*

Based on PakWheels search results, here are some Honda Civic listings:

*📊 Search Results Summary:*
• Total Honda Civic listings: 5,608
• Price range: PKR 1.5M - PKR 9.2M
• Years available: 2003-2022
• Popular cities: Lahore (1,421), Karachi (1,106), Islamabad (952)

*🔥 Popular Honda Civic Models:*
• Honda Civic 2017 (390+ listings)
• Honda Civic 2018 (390+ listings) 
• Honda Civic 2021 (300+ listings)
• Honda Civic 2020 (250+ listings)
• Honda Civic 2022 (150+ listings)

*💰 Price Categories:*
• Low Priced: 279 listings
• Luxury: 5,608 listings
• Low Mileage: 236 listings

*🔗 Search Honda Civic:*
https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/

*📱 Filter by Year:*
• 2022: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?year=2022
• 2021: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?year=2021
• 2020: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?year=2020

*🏙️ Filter by City:*
• Lahore: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?city=lahore
• Karachi: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?city=karachi
• Islamabad: https://www.pakwheels.com/used-cars/search/-/mk_honda/md_civic/?city=islamabad

🤖 *Found by AutoSniper AI*
*Monitoring PakWheels 24/7 for the best deals!*"""
        
        print("📱 Sending WhatsApp message...")
        print("Message preview:")
        print("-" * 50)
        print(message)
        print("-" * 50)
        
        # Send WhatsApp message
        success = await notification_manager._send_whatsapp_message(message)
        
        if success:
            print("✅ WhatsApp message sent successfully!")
        else:
            print("❌ Failed to send WhatsApp message")
            print("💡 Note: Make sure to configure your Twilio credentials in .env file")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(send_honda_civic_whatsapp())
