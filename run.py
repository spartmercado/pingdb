#!/usr/bin/env python3
"""
PingDB Startup Wrapper - Handles environment and starts the application
"""
import sys
import os

# Add project directory to Python path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Check for required libraries and provide helpful error messages
required_packages = {
    'flask': 'Flask',
    'speedtest': 'speedtest-cli', 
    'apscheduler': 'APScheduler',
    'dotenv': 'python-dotenv'
}

missing_packages = []
for module, package_name in required_packages.items():
    try:
        __import__(module)
    except ImportError:
        missing_packages.append(package_name)

if missing_packages:
    print("❌ Missing required packages:")
    for pkg in missing_packages:
        print(f"   - {pkg}")
    print("\n📦 Install with:")
    print(f"   pip3 install {' '.join(missing_packages)}")
    sys.exit(1)

# All packages available, start the app
print("✓ All dependencies available")
print("🚀 Starting PingDB...")
print()

from src.main import main

try:
    main()
except KeyboardInterrupt:
    print("\n⏹️  Shutting down...")
    sys.exit(0)
except Exception as e:
    print(f"\n❌ Error: {e}")
    sys.exit(1)
