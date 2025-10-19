"""
Debug script to test PakWheels scraping directly
"""

import asyncio
import sys
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import re

async def test_pakwheels_direct():
    """Test direct access to PakWheels Honda Civic 2022"""
    
    print("🔍 Testing PakWheels Honda Civic 2022 scraping...")
    
    # Test URLs
    test_urls = [
        "https://www.pakwheels.com/used-cars/honda-civic",
        "https://www.pakwheels.com/used-cars/honda-civic-2022",
        "https://www.pakwheels.com/used-cars?make=Honda&model=Civic&year=2022",
        "https://www.pakwheels.com/used-cars?make=Honda&model=Civic"
    ]
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Set to True for headless
        page = await browser.new_page()
        
        # Set user agent
        await page.set_extra_http_headers({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
        
        for i, url in enumerate(test_urls, 1):
            print(f"\n📋 Test {i}: {url}")
            try:
                # Navigate to page
                print("   Navigating...")
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                
                # Wait a bit for content to load
                await page.wait_for_timeout(3000)
                
                # Get page content
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Look for car listings
                print("   Searching for car listings...")
                
                # Try different selectors
                selectors = [
                    'div[class*="car-listing"]',
                    'div[class*="listing"]',
                    'div[class*="ad-item"]',
                    'div[data-testid*="listing"]',
                    'div[data-testid*="car"]',
                    '.car-listing',
                    '.listing-item',
                    '.ad-item'
                ]
                
                listings_found = 0
                for selector in selectors:
                    elements = soup.select(selector)
                    if elements:
                        print(f"   Found {len(elements)} elements with selector: {selector}")
                        listings_found += len(elements)
                        
                        # Show first few listings
                        for j, element in enumerate(elements[:3]):
                            text = element.get_text(strip=True)[:200]
                            print(f"     Listing {j+1}: {text}...")
                
                if listings_found == 0:
                    print("   ❌ No listings found with any selector")
                    
                    # Check if page loaded correctly
                    title = soup.find('title')
                    if title:
                        print(f"   Page title: {title.get_text()}")
                    
                    # Look for any divs that might contain listings
                    all_divs = soup.find_all('div', limit=20)
                    print(f"   Total divs on page: {len(all_divs)}")
                    
                    # Check for specific text patterns
                    page_text = soup.get_text()
                    if 'honda' in page_text.lower() or 'civic' in page_text.lower():
                        print("   ✅ Page contains 'honda' or 'civic' text")
                    else:
                        print("   ❌ Page doesn't contain 'honda' or 'civic' text")
                
                else:
                    print(f"   ✅ Found {listings_found} potential listings")
                
            except Exception as e:
                print(f"   ❌ Error: {e}")
            
            # Wait between requests
            await asyncio.sleep(2)
        
        await browser.close()

async def test_simple_search():
    """Test a simple search approach"""
    
    print("\n🔍 Testing simple search approach...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        
        try:
            # Go to main PakWheels page
            print("   Going to PakWheels main page...")
            await page.goto("https://www.pakwheels.com", wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)
            
            # Try to find search elements
            print("   Looking for search elements...")
            
            # Look for search input
            search_input = await page.query_selector('input[type="search"], input[placeholder*="search"], input[name*="search"]')
            if search_input:
                print("   ✅ Found search input")
                await search_input.fill("Honda Civic 2022")
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(5000)
                
                # Check results
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Look for results
                results = soup.find_all('div', class_=re.compile(r'listing|car|ad'))
                print(f"   Found {len(results)} potential results")
                
            else:
                print("   ❌ No search input found")
            
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        await browser.close()

if __name__ == "__main__":
    print("🚗 PakWheels Scraper Debug Tool")
    print("=" * 50)
    
    asyncio.run(test_pakwheels_direct())
    asyncio.run(test_simple_search())
    
    print("\n" + "=" * 50)
    print("🏁 Debug complete!")
