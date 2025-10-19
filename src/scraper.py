"""
PakWheels scraper for fetching car listings
"""

import asyncio
import re
import time
from typing import List, Optional
from datetime import datetime
from bs4 import BeautifulSoup
import aiohttp
from playwright.async_api import async_playwright, Browser, Page
from src.config import Config
from src.models import CarListing, CarCondition

class PakWheelsScraper:
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.browser: Optional[Browser] = None
        self.headers = {
            "User-Agent": Config.USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
    
    async def __aenter__(self):
        await self.init_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    async def init_session(self):
        """Initialize HTTP session and browser"""
        self.session = aiohttp.ClientSession(headers=self.headers)
        
        # Initialize Playwright browser
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-web-security",
                "--disable-features=VizDisplayCompositor"
            ]
        )
    
    async def close(self):
        """Close session and browser"""
        try:
            if self.session and not self.session.closed:
                await self.session.close()
        except Exception as e:
            print(f"Error closing session: {e}")
        
        try:
            if self.browser:
                await self.browser.close()
        except Exception as e:
            print(f"Error closing browser: {e}")
    
    async def scrape_car_listings(self, make: str, model: str, max_pages: int = 5) -> List[CarListing]:
        """Scrape car listings for a specific make and model"""
        listings = []
        
        try:
            for page in range(1, max_pages + 1):
                print(f"Scraping page {page} for {make} {model}...")
                
                # Build search URL
                search_url = self._build_search_url(make, model, page)
                
                # Get page content
                page_content = await self._get_page_content(search_url)
                if not page_content:
                    print(f"Failed to get content for page {page}")
                    continue
                
                # Parse listings from page
                page_listings = await self._parse_listings_from_page(page_content, make, model)
                listings.extend(page_listings)
                
                # Add delay between requests
                await asyncio.sleep(2)
                
                # If no listings found on this page, stop
                if not page_listings:
                    break
            
            print(f"Found {len(listings)} listings for {make} {model}")
            return listings
            
        except Exception as e:
            print(f"Error scraping listings for {make} {model}: {e}")
            return listings
    
    def _build_search_url(self, make: str, model: str, page: int = 1, year: int = None, city: str = None) -> str:
        """Build search URL for PakWheels using the correct format with advanced filters"""
        # Convert make and model to PakWheels format
        make_code = make.lower()
        model_code = model.lower()
        
        # PakWheels search URL format (the correct one from your example)
        base_url = f"https://www.pakwheels.com/used-cars/search/-/mk_{make_code}/md_{model_code}/"
        
        # Build query parameters
        params = []
        if page > 1:
            params.append(f"page={page}")
        if year:
            params.append(f"year={year}")
        if city:
            # Convert city to lowercase for URL
            city_param = city.lower().replace(" ", "-")
            params.append(f"city={city_param}")
        
        # Add parameters to URL
        if params:
            return f"{base_url}?{'&'.join(params)}"
        else:
            return base_url
    
    async def _get_page_content(self, url: str) -> Optional[str]:
        """Get page content using Playwright"""
        try:
            page = await self.browser.new_page()
            
            # Set viewport and user agent
            await page.set_viewport_size({"width": 1920, "height": 1080})
            await page.set_extra_http_headers(self.headers)
            
            # Navigate to page with shorter timeout
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            
            # Wait for content to load
            await page.wait_for_timeout(2000)
            
            # Get page content
            content = await page.content()
            
            await page.close()
            return content
            
        except Exception as e:
            print(f"Error getting page content for {url}: {e}")
            try:
                await page.close()
            except:
                pass
            return None
    
    async def _parse_listings_from_page(self, html_content: str, make: str, model: str) -> List[CarListing]:
        """Parse car listings from HTML content"""
        listings = []
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find car listing containers - try multiple selectors
            listing_containers = []
            
            # Try different selectors based on PakWheels structure
            selectors = [
                'div[class*="listing"]',
                'div[class*="car"]', 
                'div[class*="ad"]',
                'div[data-testid*="listing"]',
                'div[data-testid*="car"]',
                '.car-listing',
                '.listing-item',
                '.ad-item',
                'div[class*="result"]'
            ]
            
            for selector in selectors:
                containers = soup.select(selector)
                if containers:
                    listing_containers.extend(containers)
                    print(f"Found {len(containers)} containers with selector: {selector}")
                    break
            
            # If no specific containers found, look for any divs that might contain car info
            if not listing_containers:
                # Look for divs containing price patterns
                all_divs = soup.find_all('div')
                for div in all_divs:
                    text = div.get_text()
                    if 'PKR' in text and ('lac' in text or 'crore' in text) and len(text) > 50:
                        listing_containers.append(div)
                
                print(f"Found {len(listing_containers)} potential listings by price pattern")
            
            for container in listing_containers:
                try:
                    listing = await self._parse_single_listing(container, make, model)
                    if listing:
                        listings.append(listing)
                except Exception as e:
                    print(f"Error parsing single listing: {e}")
                    continue
            
            return listings
            
        except Exception as e:
            print(f"Error parsing listings from page: {e}")
            return listings
    
    async def _parse_single_listing(self, container, make: str, model: str) -> Optional[CarListing]:
        """Parse a single car listing from container element"""
        try:
            # Get all text from container
            container_text = container.get_text()
            
            # Skip if container doesn't seem to contain car info
            if not any(keyword in container_text.lower() for keyword in ['honda', 'civic', 'toyota', 'corolla', 'suzuki', 'alto', 'city', 'pkr', 'lac']):
                return None
            
            # Extract title - look for various patterns
            title = "Unknown"
            title_patterns = [
                r'(Honda|Toyota|Suzuki)\s+\w+\s+\d{4}.*?(?=\s|$)',
                r'\d{4}\s+(Honda|Toyota|Suzuki)\s+\w+.*?(?=\s|$)',
                r'(Honda|Toyota|Suzuki)\s+\w+.*?(?=\s|$)'
            ]
            
            for pattern in title_patterns:
                match = re.search(pattern, container_text, re.IGNORECASE)
                if match:
                    title = match.group(0).strip()
                    break
            
            # If no pattern match, try to find any heading or title element
            if title == "Unknown":
                title_element = container.find(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'a'])
                if title_element:
                    title = title_element.get_text(strip=True)
            
            # Extract price - look for PKR patterns
            price_text = ""
            price_patterns = [
                r'PKR\s+[\d,]+(?:\.[\d]+)?\s*(?:lac|crore)?',
                r'Rs\.?\s*[\d,]+(?:\.[\d]+)?\s*(?:lac|crore)?',
                r'[\d,]+(?:\.[\d]+)?\s*(?:lac|crore)'
            ]
            
            for pattern in price_patterns:
                match = re.search(pattern, container_text, re.IGNORECASE)
                if match:
                    price_text = match.group(0).strip()
                    break
            
            # Extract year from title or text
            year = self._extract_year(title + " " + container_text)
            
            # Extract mileage
            mileage = self._extract_mileage(container_text)
            
            # Extract location
            location = self._extract_location(container_text)
            
            # Extract link
            link = ""
            link_element = container.find('a', href=True)
            if link_element:
                link = link_element['href']
                if link and not link.startswith('http'):
                    link = f"https://www.pakwheels.com{link}"
            
            # Only create listing if we have meaningful data
            if title != "Unknown" or price_text or year:
                # Convert price to float
                price_float = self._extract_price(price_text) if price_text else 0.0
                
                # Ensure we have required fields
                if not year:
                    year = 2022  # Default year
                if not location:
                    location = "Unknown"
                if not link:
                    link = ""
                
                listing = CarListing(
                    title=title,
                    price=price_float,
                    year=year,
                    mileage=mileage,
                    location=location,
                    url=link,
                    make=make,
                    model=model,
                    posted_date=datetime.now()
                )
                
                print(f"Parsed listing: {title} - {price_text} - {year} - {location}")
                return listing
            
            return None
            
        except Exception as e:
            print(f"Error parsing single listing: {e}")
            return None
    
    def _extract_price(self, price_text: str) -> Optional[float]:
        """Extract numeric price from text"""
        try:
            # Remove currency symbols and clean text
            price_text = re.sub(r'[^\d.,]', '', price_text)
            
            # Handle different formats (lac, crore, etc.)
            if 'lac' in price_text.lower() or 'lakh' in price_text.lower():
                # Convert lac to actual number
                number = float(re.sub(r'[^\d.]', '', price_text))
                return number * 100000  # 1 lac = 100,000
            elif 'crore' in price_text.lower():
                # Convert crore to actual number
                number = float(re.sub(r'[^\d.]', '', price_text))
                return number * 10000000  # 1 crore = 10,000,000
            else:
                # Direct number
                return float(price_text.replace(',', ''))
                
        except (ValueError, AttributeError):
            return None
    
    def _extract_year(self, title: str) -> Optional[int]:
        """Extract year from title"""
        try:
            # Look for 4-digit year
            year_match = re.search(r'\b(19|20)\d{2}\b', title)
            if year_match:
                return int(year_match.group())
            return None
        except:
            return None
    
    def _extract_mileage(self, container) -> Optional[int]:
        """Extract mileage from container"""
        try:
            # Look for mileage patterns
            mileage_text = container.get_text()
            mileage_match = re.search(r'(\d+(?:,\d+)*)\s*(?:km|kilometer|miles)', mileage_text, re.IGNORECASE)
            if mileage_match:
                return int(mileage_match.group(1).replace(',', ''))
            return None
        except:
            return None
    
    def _extract_location(self, container) -> str:
        """Extract location from container"""
        try:
            # Look for location patterns
            location_element = container.find(['span', 'div'], class_=re.compile(r'location|city|area'))
            if location_element:
                return location_element.get_text(strip=True)
            
            # Fallback to text search
            text = container.get_text()
            location_match = re.search(r'(?:in|at|from)\s+([A-Za-z\s]+)', text, re.IGNORECASE)
            if location_match:
                return location_match.group(1).strip()
            
            return "Unknown"
        except:
            return "Unknown"
    
    async def scrape_specific_models(self, models: List[str]) -> List[CarListing]:
        """Scrape listings for multiple car models with advanced filters"""
        from src.config_manager import config_manager
        
        all_listings = []
        
        # Get filter values from config
        year_filter = config_manager.get_year_filter()
        city_filter = config_manager.get_city_filter()
        make_filter = config_manager.get_make_filter()
        model_filter = config_manager.get_model_filter()
        price_min = config_manager.get_price_range_min()
        price_max = config_manager.get_price_range_max()
        
        for model in models:
            try:
                # Apply filters
                if make_filter and model_filter:
                    # Use specific make and model from filters
                    make = make_filter
                    model_name = model_filter
                else:
                    # Parse make and model from the model string
                    parts = model.split(' ', 1)
                    if len(parts) == 2:
                        make, model_name = parts
                    else:
                        make = parts[0]
                        model_name = parts[0]
                
                print(f"Scraping {make} {model_name}...")
                
                # Use filters in scraping
                listings = await self._scrape_model_with_filters(
                    make=make,
                    model=model_name,
                    year=year_filter,
                    city=city_filter
                )
                
                # Apply price filters
                if price_min or price_max:
                    listings = self._filter_by_price(listings, price_min, price_max)
                
                all_listings.extend(listings)
                print(f"Found {len(listings)} listings for {make} {model_name}")
                
                # Add delay between different models
                await asyncio.sleep(3)
                
            except Exception as e:
                print(f"Error scraping {model}: {e}")
                continue
        
        return all_listings
    
    async def _scrape_model_with_filters(self, make: str, model: str, year: int = None, city: str = None) -> List[CarListing]:
        """Scrape model with advanced filters"""
        listings = []
        
        try:
            for page in range(1, 6):  # Scrape up to 5 pages
                print(f"Scraping page {page} for {make} {model}...")
                
                # Build search URL with filters
                search_url = self._build_search_url(make, model, page, year, city)
                
                # Get page content
                page_content = await self._get_page_content(search_url)
                if not page_content:
                    print(f"Failed to get content for page {page}")
                    continue
                
                # Parse listings from page
                page_listings = await self._parse_listings_from_page(page_content, make, model)
                listings.extend(page_listings)
                
                # Add delay between requests
                await asyncio.sleep(2)
                
                # If no listings found on this page, stop
                if not page_listings:
                    break
            
            return listings
            
        except Exception as e:
            print(f"Error scraping {make} {model} with filters: {e}")
            return listings
    
    def _filter_by_price(self, listings: List[CarListing], price_min: float = None, price_max: float = None) -> List[CarListing]:
        """Filter listings by price range"""
        if not price_min and not price_max:
            return listings
        
        filtered = []
        for listing in listings:
            if price_min and listing.price < price_min:
                continue
            if price_max and listing.price > price_max:
                continue
            filtered.append(listing)
        
        return filtered
