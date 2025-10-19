#!/usr/bin/env python3
"""
Startup script for AutoSniper
"""

import asyncio
import sys
import os
from pathlib import Path

def check_requirements():
    """Check if all requirements are met"""
    print("🔍 Checking requirements...")
    
    # Check if .env file exists
    if not Path(".env").exists():
        print("❌ .env file not found")
        print("Please copy env.example to .env and configure your settings")
        return False
    
    # Check if required modules can be imported
    try:
        import fastapi
        import uvicorn
        import supabase
        import twilio
        import google.generativeai
        import playwright
        print("✅ All required modules are available")
        return True
    except ImportError as e:
        print(f"❌ Missing required module: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

async def main():
    """Main startup function"""
    print("🚀 Starting AutoSniper...")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Start the application
    try:
        print("✅ Starting FastAPI application...")
        import uvicorn
        uvicorn.run(
            "main:app",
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

if __name__ == "__main__":
    asyncio.run(main())
