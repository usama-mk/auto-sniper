"""
Test script to run AutoSniper web app
"""

import os
import sys
from pathlib import Path

# Set test environment variables
os.environ["SUPABASE_URL"] = "https://test.supabase.co"
os.environ["SUPABASE_KEY"] = "test_key"
os.environ["GEMINI_API_KEY"] = "test_gemini_key"
os.environ["TWILIO_ACCOUNT_SID"] = "test_account_sid"
os.environ["TWILIO_AUTH_TOKEN"] = "test_auth_token"
os.environ["TWILIO_WHATSAPP_NUMBER"] = "whatsapp:+14155238886"
os.environ["TARGET_WHATSAPP_NUMBER"] = "whatsapp:+923001234567"
os.environ["SCRAPING_INTERVAL_MINUTES"] = "5"
os.environ["PRICE_THRESHOLD_PERCENTAGE"] = "15"
os.environ["MONITORED_MODELS"] = "Honda Civic, Toyota Corolla, Suzuki Alto, Honda City"

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    print("🚀 Starting AutoSniper Test App...")
    print("=" * 50)
    
    try:
        # Import and run the main app
        from main import app
        import uvicorn
        
        print("✅ AutoSniper app loaded successfully!")
        print("🌐 Starting web server on http://localhost:8000")
        print("📱 API Documentation: http://localhost:8000/docs")
        print("🔍 Health Check: http://localhost:8000/health")
        print("\nPress Ctrl+C to stop the server")
        print("=" * 50)
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            reload=False,
            log_level="info"
        )
        
    except KeyboardInterrupt:
        print("\n🛑 AutoSniper stopped by user")
    except Exception as e:
        print(f"❌ Error starting AutoSniper: {e}")
        sys.exit(1)
