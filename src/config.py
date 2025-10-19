"""
Configuration management for AutoSniper
"""

import os
from typing import List
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Database Configuration
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
    
    # AI Configuration
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # WhatsApp Configuration
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
    TARGET_WHATSAPP_NUMBER = os.getenv("TARGET_WHATSAPP_NUMBER", "whatsapp:+923001234567")
    
    # Scraping Configuration
    SCRAPING_INTERVAL_MINUTES = int(os.getenv("SCRAPING_INTERVAL_MINUTES", "5"))
    PRICE_THRESHOLD_PERCENTAGE = int(os.getenv("PRICE_THRESHOLD_PERCENTAGE", "15"))
    
    # Car Models to Monitor
    MONITORED_MODELS = os.getenv("MONITORED_MODELS", "Honda Civic, Toyota Corolla, Suzuki Alto, Honda City").split(", ")
    
    # PakWheels Configuration
    PAKWHEELS_BASE_URL = "https://www.pakwheels.com"
    PAKWHEELS_USED_CARS_URL = "https://www.pakwheels.com/used-cars"
    
    # User Agent for scraping
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
