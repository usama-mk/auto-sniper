"""
Deployment script for AutoSniper
"""

import os
import subprocess
import sys
from pathlib import Path

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        return False

def install_playwright():
    """Install Playwright browsers"""
    print("🎭 Installing Playwright browsers...")
    try:
        subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
        print("✅ Playwright browsers installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing Playwright browsers: {e}")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    print("🔧 Checking environment configuration...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found")
        print("Please copy env.example to .env and configure your settings")
        return False
    
    # Check for required variables
    required_vars = [
        "SUPABASE_URL", "SUPABASE_KEY", "GEMINI_API_KEY",
        "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TARGET_WHATSAPP_NUMBER"
    ]
    
    missing_vars = []
    with open(env_file, 'r') as f:
        content = f.read()
        for var in required_vars:
            if f"{var}=" not in content or f"{var}=your_" in content:
                missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing or unconfigured variables: {', '.join(missing_vars)}")
        print("Please update your .env file with actual values")
        return False
    
    print("✅ Environment configuration looks good")
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    directories = ["logs", "data"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def main():
    """Main deployment function"""
    print("🚀 AutoSniper Deployment Script")
    print("=" * 40)
    
    # Step 1: Install dependencies
    if not install_dependencies():
        print("❌ Deployment failed at dependency installation")
        return False
    
    # Step 2: Install Playwright browsers
    if not install_playwright():
        print("❌ Deployment failed at Playwright installation")
        return False
    
    # Step 3: Check environment configuration
    if not check_env_file():
        print("❌ Deployment failed at environment check")
        return False
    
    # Step 4: Create directories
    create_directories()
    
    print("\n🎉 Deployment completed successfully!")
    print("\nNext steps:")
    print("1. Run the database schema: database_schema.sql in your Supabase SQL editor")
    print("2. Test the system: python test_system.py")
    print("3. Start monitoring: python main.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
