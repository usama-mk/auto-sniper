#!/usr/bin/env python3
"""
Clean start script for AutoSniper
Kills any existing processes and starts fresh
"""

import os
import sys
import subprocess
import time
import signal

def kill_port_8000():
    """Kill any processes using port 8000"""
    print("🧹 Cleaning up existing processes...")
    
    try:
        # Try lsof first (Unix/Mac)
        result = subprocess.run(['lsof', '-ti:8000'], capture_output=True, text=True)
        if result.returncode == 0 and result.stdout.strip():
            pids = result.stdout.strip().split('\n')
            print(f"🔄 Found processes on port 8000: {', '.join(pids)}")
            
            for pid in pids:
                if pid.strip():
                    try:
                        subprocess.run(['kill', '-9', pid.strip()], capture_output=True)
                        print(f"✅ Killed process {pid.strip()}")
                    except Exception as e:
                        print(f"⚠️  Could not kill process {pid.strip()}: {e}")
            
            time.sleep(2)
            print("✅ Cleanup completed")
        else:
            print("✅ No processes found on port 8000")
            
    except FileNotFoundError:
        # lsof not available, try netstat (Windows)
        try:
            result = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
            if ':8000' in result.stdout:
                print("⚠️  Port 8000 may be in use. Please check manually.")
            else:
                print("✅ Port 8000 appears to be free")
        except FileNotFoundError:
            print("⚠️  Cannot check port status. Please ensure port 8000 is free.")

def start_autosniper():
    """Start AutoSniper with clean environment"""
    print("🚀 Starting AutoSniper...")
    
    try:
        # Import and start
        from main import app
        import uvicorn
        
        print("🌐 Web Interface: http://localhost:8000")
        print("📱 API Documentation: http://localhost:8000/docs")
        print("🔍 Health Check: http://localhost:8000/health")
        print("")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 50)
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=False  # Reduce log noise
        )
        
    except KeyboardInterrupt:
        print("\n🛑 AutoSniper stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Try: pip install -r requirements.txt")

def main():
    """Main function"""
    print("🚗 AutoSniper - Clean Start")
    print("=" * 40)
    
    # Clean up existing processes
    kill_port_8000()
    
    # Start fresh
    start_autosniper()

if __name__ == "__main__":
    main()
