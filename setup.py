"""
Setup script for AutoSniper
"""

import os
import shutil
from pathlib import Path

def setup_environment():
    """Setup environment file"""
    print("🔧 Setting up environment...")
    
    env_example = Path("env.example")
    env_file = Path(".env")
    
    if not env_file.exists():
        if env_example.exists():
            shutil.copy(env_example, env_file)
            print("✅ Created .env file from env.example")
            print("⚠️  Please edit .env file with your actual API keys")
        else:
            print("❌ env.example file not found")
            return False
    else:
        print("✅ .env file already exists")
    
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    
    directories = ["logs", "data", "temp"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def show_next_steps():
    """Show next steps to user"""
    print("\n🎯 Next Steps:")
    print("=" * 40)
    print("1. Edit .env file with your API keys:")
    print("   - SUPABASE_URL and SUPABASE_KEY")
    print("   - GEMINI_API_KEY")
    print("   - TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")
    print("   - TARGET_WHATSAPP_NUMBER")
    print()
    print("2. Run database schema:")
    print("   - Go to your Supabase project")
    print("   - Open SQL Editor")
    print("   - Run the SQL from database_schema.sql")
    print()
    print("3. Test the system:")
    print("   python test_system.py")
    print()
    print("4. Start monitoring:")
    print("   python start.py")
    print()
    print("5. Or run directly:")
    print("   python main.py")

def main():
    """Main setup function"""
    print("🚀 AutoSniper Setup")
    print("=" * 40)
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Create directories
    create_directories()
    
    # Show next steps
    show_next_steps()
    
    print("\n✅ Setup completed!")
    return True

if __name__ == "__main__":
    main()
