"""
AI-powered price analysis using Gemini API
"""

import asyncio
import json
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import google.generativeai as genai
from src.config import Config
from src.models import CarListing, PriceBaseline
from src.database import db

class PriceAnalyzer:
    def __init__(self):
        self.gemini_model = None
        self._init_gemini()
    
    def _init_gemini(self):
        """Initialize Gemini API"""
        try:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-pro')
            print("Gemini API initialized successfully")
        except Exception as e:
            print(f"Error initializing Gemini API: {e}")
            self.gemini_model = None
    
    async def analyze_listing_price(self, listing: CarListing) -> Dict[str, Any]:
        """Analyze if a listing is a good deal using AI"""
        try:
            if not self.gemini_model:
                return {"is_good_deal": False, "reason": "AI model not available"}
            
            # Get market baseline
            baseline = await db.get_price_baseline(listing.make, listing.model, listing.year)
            
            if not baseline:
                # Create baseline from recent listings
                baseline = await self._create_baseline_from_recent_listings(listing.make, listing.model, listing.year)
            
            if not baseline:
                return {"is_good_deal": False, "reason": "No market data available"}
            
            # Calculate price difference first
            price_difference = ((baseline.average_price - listing.price) / baseline.average_price) * 100
            
            # Try AI analysis, but fallback to simple rule-based analysis
            try:
                # Prepare analysis prompt
                analysis_prompt = self._create_analysis_prompt(listing, baseline)
                
                # Get AI analysis
                response = await self._get_ai_analysis(analysis_prompt)
                
                # Parse response
                analysis_result = self._parse_ai_response(response)
                
                return {
                    "is_good_deal": analysis_result.get("is_good_deal", False),
                    "confidence": analysis_result.get("confidence", 0),
                    "reasoning": analysis_result.get("reasoning", ""),
                    "market_price": baseline.average_price,
                    "price_difference_percentage": price_difference,
                    "is_scam": analysis_result.get("is_scam", False),
                    "scam_indicators": analysis_result.get("scam_indicators", [])
                }
            except Exception as ai_error:
                print(f"AI analysis failed, using fallback: {ai_error}")
                
                # Fallback: Simple rule-based analysis
                is_good_deal = price_difference >= 10.0  # 10% below market
                is_scam = price_difference >= 50.0  # 50% below market might be scam
                
                return {
                    "is_good_deal": is_good_deal,
                    "confidence": 70 if is_good_deal else 30,
                    "reasoning": f"Fallback analysis: {price_difference:.1f}% below market price",
                    "market_price": baseline.average_price,
                    "price_difference_percentage": price_difference,
                    "is_scam": is_scam,
                    "scam_indicators": ["Price too good to be true"] if is_scam else []
                }
            
        except Exception as e:
            print(f"Error analyzing listing price: {e}")
            return {"is_good_deal": False, "reason": f"Analysis error: {str(e)}"}
    
    async def _create_baseline_from_recent_listings(self, make: str, model: str, year: int) -> Optional[PriceBaseline]:
        """Create price baseline from recent listings"""
        try:
            # Get recent listings for the same make/model/year
            recent_listings = await db.get_recent_listings(make, model, days=90)
            
            if len(recent_listings) < 3:
                return None
            
            # Calculate statistics
            prices = [listing.price for listing in recent_listings if listing.price]
            if not prices:
                return None
            
            prices.sort()
            average_price = sum(prices) / len(prices)
            min_price = min(prices)
            max_price = max(prices)
            
            baseline = PriceBaseline(
                make=make,
                model=model,
                year=year,
                average_price=average_price,
                min_price=min_price,
                max_price=max_price,
                sample_size=len(prices),
                last_updated=datetime.now()
            )
            
            # Save baseline
            await db.save_price_baseline(baseline)
            return baseline
            
        except Exception as e:
            print(f"Error creating baseline: {e}")
            return None
    
    def _create_analysis_prompt(self, listing: CarListing, baseline: PriceBaseline) -> str:
        """Create AI analysis prompt"""
        prompt = f"""
        Analyze this car listing to determine if it's a good deal or potentially a scam:
        
        Car Details:
        - Title: {listing.title}
        - Make: {listing.make}
        - Model: {listing.model}
        - Year: {listing.year}
        - Price: PKR {listing.price:,.0f}
        - Mileage: {listing.mileage if listing.mileage else 'Not specified'}
        - Location: {listing.location}
        - Description: {listing.description if listing.description else 'No description'}
        
        Market Baseline:
        - Average Price: PKR {baseline.average_price:,.0f}
        - Price Range: PKR {baseline.min_price:,.0f} - PKR {baseline.max_price:,.0f}
        - Sample Size: {baseline.sample_size} listings
        
        Analysis Requirements:
        1. Determine if this is a good deal (price significantly below market average)
        2. Assess if this could be a scam based on:
           - Price being too good to be true
           - Suspicious description patterns
           - Unusual location or contact details
           - Missing important information
        3. Provide confidence level (0-100)
        4. Give reasoning for your assessment
        
        Respond in JSON format:
        {{
            "is_good_deal": true/false,
            "confidence": 0-100,
            "reasoning": "explanation",
            "is_scam": true/false,
            "scam_indicators": ["list", "of", "indicators"]
        }}
        """
        return prompt
    
    async def _get_ai_analysis(self, prompt: str) -> str:
        """Get AI analysis from Gemini"""
        try:
            if not self.gemini_model:
                return '{"is_good_deal": false, "reason": "AI model not available"}'
            
            # Generate response
            response = await asyncio.to_thread(
                self.gemini_model.generate_content,
                prompt
            )
            
            return response.text
            
        except Exception as e:
            print(f"Error getting AI analysis: {e}")
            raise e  # Re-raise to trigger fallback mechanism
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """Parse AI response JSON"""
        try:
            # Extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start == -1 or json_end == 0:
                return {"is_good_deal": False, "reason": "Invalid AI response format"}
            
            json_str = response[json_start:json_end]
            result = json.loads(json_str)
            
            return result
            
        except json.JSONDecodeError as e:
            print(f"Error parsing AI response: {e}")
            return {"is_good_deal": False, "reason": "Failed to parse AI response"}
        except Exception as e:
            print(f"Error parsing AI response: {e}")
            return {"is_good_deal": False, "reason": "Unexpected error parsing response"}
    
    async def batch_analyze_listings(self, listings: List[CarListing]) -> List[Dict[str, Any]]:
        """Analyze multiple listings in batch"""
        results = []
        
        for listing in listings:
            try:
                analysis = await self.analyze_listing_price(listing)
                results.append({
                    "listing": listing,
                    "analysis": analysis
                })
                
                # Add delay to avoid rate limiting
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"Error analyzing listing {listing.title}: {e}")
                results.append({
                    "listing": listing,
                    "analysis": {"is_good_deal": False, "reason": f"Analysis failed: {str(e)}"}
                })
        
        return results
    
    async def update_listing_with_analysis(self, listing: CarListing, analysis: Dict[str, Any]) -> CarListing:
        """Update listing with analysis results"""
        try:
            # Update listing with analysis results
            listing.market_price = analysis.get("market_price")
            listing.price_difference_percentage = analysis.get("price_difference_percentage")
            listing.is_scam = analysis.get("is_scam", False)
            listing.updated_at = datetime.now()
            
            return listing
            
        except Exception as e:
            print(f"Error updating listing with analysis: {e}")
            return listing
