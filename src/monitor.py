"""
Main monitoring system for AutoSniper
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
from src.config import Config
from src.config_manager import config_manager
from src.scraper import PakWheelsScraper
from src.price_analyzer import PriceAnalyzer
from src.notifications import notifier
from src.database import db
from src.models import CarListing, ScrapingSession

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CarMonitor:
    def __init__(self):
        self.is_running = False
        self.scraper = None
        self.price_analyzer = PriceAnalyzer()
        self.stats = {
            "scans": 0,
            "listings_found": 0,
            "good_deals": 0,
            "alerts_sent": 0,
            "errors": 0,
            "last_scan": None
        }
    
    async def start_monitoring(self):
        """Start the monitoring system"""
        try:
            self.is_running = True
            logger.info("Starting AutoSniper monitoring system...")
            
            # Send startup notification
            await notifier.send_system_status("Starting", "AutoSniper is now monitoring PakWheels for good deals!")
            
            # Start monitoring loop
            while self.is_running:
                try:
                    await self._monitoring_cycle()
                    
                    # Wait for next cycle
                    await asyncio.sleep(config_manager.get_scraping_interval() * 60)
                    
                except Exception as e:
                    logger.error(f"Error in monitoring cycle: {e}")
                    await notifier.send_error_alert(str(e), "Monitoring cycle error")
                    self.stats["errors"] += 1
                    
                    # Wait before retrying
                    await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"Error starting monitoring system: {e}")
            await notifier.send_error_alert(str(e), "Failed to start monitoring")
    
    async def stop_monitoring(self):
        """Stop the monitoring system"""
        try:
            self.is_running = False
            logger.info("Stopping AutoSniper monitoring system...")
            
            if self.scraper:
                await self.scraper.close()
            
            await notifier.send_system_status("Stopped", "AutoSniper monitoring has been stopped.")
            
        except Exception as e:
            logger.error(f"Error stopping monitoring system: {e}")
    
    async def _monitoring_cycle(self):
        """Single monitoring cycle"""
        try:
            logger.info("Starting monitoring cycle...")
            self.stats["scans"] += 1
            self.stats["last_scan"] = datetime.now()
            
            # Create scraping session
            session = ScrapingSession()
            
            # Initialize scraper
            async with PakWheelsScraper() as scraper:
                self.scraper = scraper
                
                # Scrape listings for monitored models
                all_listings = await scraper.scrape_specific_models(config_manager.get_monitored_models())
                session.listings_found = len(all_listings)
                self.stats["listings_found"] += len(all_listings)
                
                logger.info(f"Found {len(all_listings)} listings")
                
                if all_listings:
                    # Process each listing
                    await self._process_listings(all_listings, session)
                
                # Update session
                session.ended_at = datetime.now()
                logger.info(f"Monitoring cycle completed. Found {len(all_listings)} listings, sent {session.alerts_sent} alerts")
                
        except Exception as e:
            logger.error(f"Error in monitoring cycle: {e}")
            self.stats["errors"] += 1
            raise
    
    async def _process_listings(self, listings: List[CarListing], session: ScrapingSession):
        """Process scraped listings"""
        try:
            for listing in listings:
                try:
                    # Check if listing already exists
                    existing = await db.get_listing_by_url(listing.url)
                    if existing:
                        logger.info(f"Listing already exists: {listing.title}")
                        continue
                    
                    # Save listing to database
                    listing_id = await db.save_listing(listing)
                    if listing_id:
                        listing.id = listing_id
                    
                    # Analyze listing price
                    analysis = await self.price_analyzer.analyze_listing_price(listing)
                    
                    # Update listing with analysis
                    listing = await self.price_analyzer.update_listing_with_analysis(listing, analysis)
                    
                    # Check if it's a good deal
                    if analysis.get("is_good_deal", False) and not analysis.get("is_scam", False):
                        # Check price threshold
                        price_diff = analysis.get("price_difference_percentage", 0)
                        if price_diff >= config_manager.get_price_threshold():
                            # Send alert
                            success = await notifier.send_car_alert(listing, analysis)
                            if success:
                                session.alerts_sent += 1
                                self.stats["alerts_sent"] += 1
                                self.stats["good_deals"] += 1
                                logger.info(f"Alert sent for good deal: {listing.title}")
                    
                    # Add delay between listings
                    await asyncio.sleep(1)
                    
                except Exception as e:
                    logger.error(f"Error processing listing {listing.title}: {e}")
                    session.errors.append(str(e))
                    continue
            
        except Exception as e:
            logger.error(f"Error processing listings: {e}")
            raise
    
    async def scan_cars(self):
        """Manually trigger a car scan"""
        try:
            logger.info("Manual scan triggered")
            await self._monitoring_cycle()
            
        except Exception as e:
            logger.error(f"Error in manual scan: {e}")
            await notifier.send_error_alert(str(e), "Manual scan error")
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get monitoring statistics"""
        return {
            **self.stats,
            "is_running": self.is_running,
            "monitored_models": config_manager.get_monitored_models(),
            "scraping_interval": config_manager.get_scraping_interval(),
            "price_threshold": config_manager.get_price_threshold()
        }
    
    async def send_daily_report(self):
        """Send daily summary report"""
        try:
            # Get top deals from today
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
            # This would require additional database queries to get today's deals
            # For now, send basic stats
            report_stats = {
                "scans": self.stats["scans"],
                "listings": self.stats["listings_found"],
                "good_deals": self.stats["good_deals"],
                "alerts": self.stats["alerts_sent"],
                "models": config_manager.get_monitored_models(),
                "top_deals": "Check database for today's deals"
            }
            
            await notifier.send_summary_report(report_stats)
            
        except Exception as e:
            logger.error(f"Error sending daily report: {e}")
    
    async def test_system(self):
        """Test the system components"""
        try:
            logger.info("Testing AutoSniper system...")
            
            # Test WhatsApp
            whatsapp_ok = await notifier.send_test_message()
            if not whatsapp_ok:
                logger.warning("WhatsApp test failed")
            
            # Test scraper
            async with PakWheelsScraper() as scraper:
                test_listings = await scraper.scrape_car_listings("Honda", "Civic", max_pages=1)
                logger.info(f"Scraper test: Found {len(test_listings)} listings")
            
            # Test price analyzer
            if test_listings:
                test_listing = test_listings[0]
                analysis = await self.price_analyzer.analyze_listing_price(test_listing)
                logger.info(f"Price analyzer test: {analysis}")
            
            logger.info("System test completed")
            
        except Exception as e:
            logger.error(f"Error in system test: {e}")
            await notifier.send_error_alert(str(e), "System test error")
