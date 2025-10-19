#!/usr/bin/env python3
"""
AutoSniper Startup Script
Enhanced version with better error handling and status display
"""

import os
import sys
import asyncio
import subprocess
import time
from pathlib import Path

def print_banner():
    """Print AutoSniper banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🚗 AutoSniper AI                          ║
    ║              PakWheels Car Deal Monitor                     ║
    ║                                                              ║
    ║  🤖 AI-Powered • 📱 WhatsApp Alerts • ⚙️ Advanced Filters   ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_requirements():
    """Check if all requirements are installed"""
    print("🔍 Checking requirements...")
    
    try:
        import fastapi
        import uvicorn
        import playwright
        import twilio
        import google.generativeai
        print("✅ All Python packages installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("💡 Run: pip install -r requirements.txt")
        return False

def check_playwright_browsers():
    """Check if Playwright browsers are installed"""
    print("🌐 Checking Playwright browsers...")
    
    try:
        result = subprocess.run(
            ["playwright", "install", "chromium"], 
            capture_output=True, 
            text=True
        )
        if result.returncode == 0:
            print("✅ Playwright browsers ready")
            return True
        else:
            print("⚠️  Installing Playwright browsers...")
            subprocess.run(["playwright", "install", "chromium"])
            print("✅ Playwright browsers installed")
            return True
    except FileNotFoundError:
        print("❌ Playwright not found. Installing...")
        subprocess.run([sys.executable, "-m", "pip", "install", "playwright"])
        subprocess.run(["playwright", "install", "chromium"])
        return True

def check_env_file():
    """Check if .env file exists and has required variables"""
    print("🔧 Checking environment configuration...")
    
    env_file = Path(".env")
    env_example = Path("env.example")
    
    if not env_file.exists():
        if env_example.exists():
            print("⚠️  .env file not found. Creating from template...")
            env_file.write_text(env_example.read_text())
            print("📝 Please edit .env file with your API keys")
            print("   Required: SUPABASE_URL, SUPABASE_KEY, GEMINI_API_KEY, TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN")
            return False
        else:
            print("❌ No .env file or template found")
            return False
    
    # Check for required variables
    env_content = env_file.read_text()
    required_vars = [
        "SUPABASE_URL",
        "SUPABASE_KEY", 
        "GEMINI_API_KEY",
        "TWILIO_ACCOUNT_SID",
        "TWILIO_AUTH_TOKEN"
    ]
    
    missing_vars = []
    for var in required_vars:
        if f"{var}=" not in env_content or f"{var}=your_" in env_content:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"⚠️  Missing or incomplete environment variables: {', '.join(missing_vars)}")
        print("📝 Please update your .env file with real API keys")
        return False
    
    print("✅ Environment configuration looks good")
    return True

def check_port_available():
    """Check if port 8000 is available"""
    import socket
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(('localhost', 8000))
            return True
    except OSError:
        return False

def kill_existing_processes():
    """Kill any existing processes on port 8000"""
    import subprocess
    import sys
    
    try:
        # Find processes using port 8000
        result = subprocess.run(['lsof', '-ti:8000'], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            print(f"🔄 Found existing processes on port 8000: {', '.join(pids)}")
            print("🔄 Stopping existing processes...")
            
            for pid in pids:
                if pid.strip():
                    subprocess.run(['kill', '-9', pid.strip()], capture_output=True)
            
            time.sleep(2)  # Wait for processes to stop
            print("✅ Existing processes stopped")
    except FileNotFoundError:
        # lsof not available on Windows, try netstat
        try:
            result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
            if ':8000' in result.stdout:
                print("⚠️  Port 8000 may be in use. Please check manually.")
        except FileNotFoundError:
            pass

def start_application():
    """Start the AutoSniper application"""
    print("🚀 Starting AutoSniper...")
    print("=" * 60)
    
    # Check if port is available
    if not check_port_available():
        print("⚠️  Port 8000 is already in use")
        kill_existing_processes()
        
        # Check again after killing processes
        if not check_port_available():
            print("❌ Port 8000 is still in use. Please stop other services or use a different port.")
            return
    
    try:
        # Import and start the app
        from main import app
        import uvicorn
        
        print("🌐 Web Interface: http://localhost:8000")
        print("📱 API Documentation: http://localhost:8000/docs")
        print("🔍 Health Check: http://localhost:8000/health")
        print("⚙️ Configuration: http://localhost:8000 (Click Configuration button)")
        print("")
        print("💡 Features Available:")
        print("   • Advanced filtering (year, city, make, model, price)")
        print("   • Dynamic margin threshold configuration")
        print("   • Real-time processing indicators")
        print("   • WhatsApp notifications")
        print("   • AI-powered deal detection")
        print("")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 60)
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True
        )
        
    except KeyboardInterrupt:
        print("\n🛑 AutoSniper stopped by user")
    except Exception as e:
        print(f"❌ Error starting AutoSniper: {e}")
        print("💡 Try running: python -m pip install -r requirements.txt")

def main():
    """Main startup function"""
    print_banner()
    
    # Check requirements
    if not check_requirements():
        return
    
    # Check Playwright browsers
    if not check_playwright_browsers():
        return
    
    # Check environment
    env_ok = check_env_file()
    if not env_ok:
        print("\n⚠️  Please configure your .env file before starting")
        print("📝 Edit .env file with your API keys:")
        print("   - SUPABASE_URL and SUPABASE_KEY (for database)")
        print("   - GEMINI_API_KEY (for AI analysis)")
        print("   - TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN (for WhatsApp)")
        print("   - TARGET_WHATSAPP_NUMBER (your WhatsApp number)")
        return
    
    # Start the application
    start_application()

if __name__ == "__main__":
    main()
