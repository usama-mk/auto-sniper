"""
Test script to get direct Honda Civic 2022 links from PakWheels
"""

import asyncio
import requests
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
import json

async def get_honda_civic_2022_links():
    """Get direct Honda Civic 2022 links from PakWheels"""
    
    print("🔍 Getting Honda Civic 2022 links from PakWheels...")
    
    # Try different approaches
    approaches = [
        {
            "name": "Direct Honda Civic search",
            "url": "https://www.pakwheels.com/used-cars/honda-civic",
            "method": "playwright"
        },
        {
            "name": "Search with filters",
            "url": "https://www.pakwheels.com/used-cars?make=Honda&model=Civic&year=2022",
            "method": "playwright"
        },
        {
            "name": "General Honda search",
            "url": "https://www.pakwheels.com/used-cars?make=Honda",
            "method": "playwright"
        }
    ]
    
    all_links = []
    
    for approach in approaches:
        print(f"\n📋 {approach['name']}")
        print(f"   URL: {approach['url']}")
        
        try:
            if approach['method'] == 'playwright':
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=True)
                    page = await browser.new_page()
                    
                    # Set headers
                    await page.set_extra_http_headers({
                        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                        "Accept-Language": "en-US,en;q=0.5",
                        "Accept-Encoding": "gzip, deflate, br",
                        "Connection": "keep-alive",
                        "Upgrade-Insecure-Requests": "1"
                    })
                    
                    # Navigate with longer timeout
                    print("   Navigating...")
                    await page.goto(approach['url'], wait_until="networkidle", timeout=60000)
                    
                    # Wait for content to load
                    await page.wait_for_timeout(5000)
                    
                    # Try to scroll to load more content
                    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await page.wait_for_timeout(3000)
                    
                    # Get all links on the page
                    links = await page.evaluate("""
                        () => {
                            const links = Array.from(document.querySelectorAll('a[href*="/used-cars/"]'));
                            return links.map(link => ({
                                href: link.href,
                                text: link.textContent.trim(),
                                title: link.title || link.textContent.trim()
                            }));
                        }
                    """)
                    
                    # Filter for Honda Civic 2022
                    civic_links = []
                    for link in links:
                        if ('honda' in link['text'].lower() and 'civic' in link['text'].lower()) or \
                           ('honda' in link['href'].lower() and 'civic' in link['href'].lower()):
                            civic_links.append(link)
                    
                    print(f"   Found {len(civic_links)} Honda Civic links")
                    
                    # Show first few links
                    for i, link in enumerate(civic_links[:5]):
                        print(f"     {i+1}. {link['text'][:100]}...")
                        print(f"        URL: {link['href']}")
                    
                    all_links.extend(civic_links)
                    await browser.close()
                    
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Remove duplicates
    unique_links = []
    seen_urls = set()
    
    for link in all_links:
        if link['href'] not in seen_urls:
            unique_links.append(link)
            seen_urls.add(link['href'])
    
    print(f"\n🎯 Total unique Honda Civic links found: {len(unique_links)}")
    
    # Save to file
    with open('honda_civic_links.json', 'w') as f:
        json.dump(unique_links, f, indent=2)
    
    print(f"💾 Links saved to honda_civic_links.json")
    
    # Show some example links
    print(f"\n📋 Sample Honda Civic 2022 links:")
    for i, link in enumerate(unique_links[:10]):
        print(f"{i+1}. {link['text']}")
        print(f"   {link['href']}")
        print()

async def test_specific_honda_civic_urls():
    """Test some specific Honda Civic URLs that might work"""
    
    print("\n🔍 Testing specific Honda Civic URLs...")
    
    # These are some common patterns for Honda Civic on PakWheels
    test_urls = [
        "https://www.pakwheels.com/used-cars/honda-civic-2022",
        "https://www.pakwheels.com/used-cars/honda-civic-2021", 
        "https://www.pakwheels.com/used-cars/honda-civic-2020",
        "https://www.pakwheels.com/used-cars/honda-civic-2019",
        "https://www.pakwheels.com/used-cars/honda-civic-2018"
    ]
    
    working_urls = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        for url in test_urls:
            try:
                print(f"   Testing: {url}")
                await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                await page.wait_for_timeout(3000)
                
                # Check if page has content
                content = await page.content()
                soup = BeautifulSoup(content, 'html.parser')
                
                # Look for car listings
                listings = soup.find_all('div', class_=re.compile(r'listing|car|ad|item'))
                
                if listings:
                    print(f"     ✅ Found {len(listings)} listings")
                    working_urls.append(url)
                else:
                    print(f"     ❌ No listings found")
                    
            except Exception as e:
                print(f"     ❌ Error: {e}")
        
        await browser.close()
    
    print(f"\n✅ Working URLs: {len(working_urls)}")
    for url in working_urls:
        print(f"   - {url}")

if __name__ == "__main__":
    print("🚗 Honda Civic 2022 Link Finder")
    print("=" * 50)
    
    asyncio.run(get_honda_civic_2022_links())
    asyncio.run(test_specific_honda_civic_urls())
    
    print("\n" + "=" * 50)
    print("🏁 Link finding complete!")
