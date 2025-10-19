"""
WhatsApp notification system using Twilio
"""

import asyncio
from typing import Dict, Any, Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioException
from src.config import Config
from src.models import CarListing, Alert
from src.database import db

class WhatsAppNotifier:
    def __init__(self):
        self.client: Optional[Client] = None
        self._init_twilio()
    
    def _init_twilio(self):
        """Initialize Twilio client"""
        try:
            if Config.TWILIO_ACCOUNT_SID and Config.TWILIO_AUTH_TOKEN:
                self.client = Client(Config.TWILIO_ACCOUNT_SID, Config.TWILIO_AUTH_TOKEN)
                print("Twilio client initialized successfully")
            else:
                print("Twilio credentials not configured")
                self.client = None
        except Exception as e:
            print(f"Error initializing Twilio client: {e}")
            self.client = None
    
    async def send_car_alert(self, listing: CarListing, analysis: Dict[str, Any]) -> bool:
        """Send WhatsApp alert for a good car deal"""
        try:
            if not self.client:
                print("Twilio client not available")
                return False
            
            # Create alert message
            message = self._create_alert_message(listing, analysis)
            
            # Send WhatsApp message
            success = await self._send_whatsapp_message(message)
            
            if success:
                # Save alert to database
                alert = Alert(
                    listing_id=listing.id or "unknown",
                    message=message,
                    whatsapp_sent=True
                )
                await db.save_alert(alert)
                print(f"WhatsApp alert sent for {listing.title}")
            
            return success
            
        except Exception as e:
            print(f"Error sending car alert: {e}")
            return False
    
    def _create_alert_message(self, listing: CarListing, analysis: Dict[str, Any]) -> str:
        """Create formatted alert message"""
        try:
            # Format price
            price = f"PKR {listing.price:,.0f}"
            market_price = f"PKR {analysis.get('market_price', 0):,.0f}"
            price_diff = analysis.get('price_difference_percentage', 0)
            
            # Format mileage
            mileage_text = f"{listing.mileage:,} km" if listing.mileage else "Not specified"
            
            # Create message
            message = f"""🚗 *Hot Deal Found!*

*{listing.title}* — {price}
Market Avg: {market_price} ({price_diff:.1f}% below market)
📍 {listing.location} | {mileage_text}

{listing.url}

*Analysis:*
{analysis.get('reasoning', 'Good deal detected!')}

*Confidence:* {analysis.get('confidence', 0)}%

Found by AutoSniper AI 🤖"""
            
            return message
            
        except Exception as e:
            print(f"Error creating alert message: {e}")
            return f"🚗 Good deal found: {listing.title} - {listing.price} - {listing.url}"
    
    async def _send_whatsapp_message(self, message: str) -> bool:
        """Send WhatsApp message via Twilio"""
        try:
            if not self.client:
                return False
            
            # Send message
            message_obj = self.client.messages.create(
                body=message,
                from_=Config.TWILIO_WHATSAPP_NUMBER,
                to=Config.TARGET_WHATSAPP_NUMBER
            )
            
            print(f"WhatsApp message sent: {message_obj.sid}")
            return True
            
        except TwilioException as e:
            print(f"Twilio error sending WhatsApp message: {e}")
            return False
        except Exception as e:
            print(f"Error sending WhatsApp message: {e}")
            return False
    
    async def send_test_message(self) -> bool:
        """Send a test WhatsApp message"""
        try:
            test_message = """🤖 *AutoSniper Test Message*

This is a test message from AutoSniper AI. The system is working correctly and ready to monitor PakWheels for good car deals!

*Status:* ✅ Active
*Monitoring:* PakWheels listings
*AI Analysis:* Enabled

You will receive alerts when we find cars significantly below market value."""
            
            return await self._send_whatsapp_message(test_message)
            
        except Exception as e:
            print(f"Error sending test message: {e}")
            return False
    
    async def send_system_status(self, status: str, details: str = "") -> bool:
        """Send system status update"""
        try:
            status_message = f"""🔧 *AutoSniper Status Update*

*Status:* {status}
*Time:* {asyncio.get_event_loop().time()}

{details if details else "System is running normally."}

AutoSniper AI 🤖"""
            
            return await self._send_whatsapp_message(status_message)
            
        except Exception as e:
            print(f"Error sending status message: {e}")
            return False
    
    async def send_error_alert(self, error: str, context: str = "") -> bool:
        """Send error alert"""
        try:
            error_message = f"""⚠️ *AutoSniper Error Alert*

*Error:* {error}
*Context:* {context if context else "Unknown"}

Please check the system logs for more details.

AutoSniper AI 🤖"""
            
            return await self._send_whatsapp_message(error_message)
            
        except Exception as e:
            print(f"Error sending error alert: {e}")
            return False
    
    async def send_summary_report(self, stats: Dict[str, Any]) -> bool:
        """Send daily summary report"""
        try:
            report_message = f"""📊 *AutoSniper Daily Report*

*Scans Today:* {stats.get('scans', 0)}
*Listings Found:* {stats.get('listings', 0)}
*Good Deals Found:* {stats.get('good_deals', 0)}
*Alerts Sent:* {stats.get('alerts', 0)}
*Models Monitored:* {', '.join(stats.get('models', []))}

*Top Deals:*
{stats.get('top_deals', 'No deals found today')}

AutoSniper AI 🤖"""
            
            return await self._send_whatsapp_message(report_message)
            
        except Exception as e:
            print(f"Error sending summary report: {e}")
            return False

# Global notifier instance
notifier = WhatsAppNotifier()
