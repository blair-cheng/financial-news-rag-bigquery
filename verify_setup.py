#!/usr/bin/env python3
"""
Mirror of History - Environment Verification Script
Quickly check if the system environment is properly configured
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check Python version"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major == 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - version meets requirements")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - requires Python 3.9+")
        return False

def check_dependencies():
    """Check dependencies"""
    print("\n📦 Checking dependencies...")
    required_packages = [
        'google-cloud-bigquery',
        'pandas',
        'pyyaml'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package} - installed")
        except ImportError:
            print(f"❌ {package} - not installed")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n💡 Install missing packages: pip install {' '.join(missing_packages)}")
        return False
    return True

def check_google_cloud_auth():
    """Check Google Cloud authentication"""
    print("\n🔐 Checking Google Cloud authentication...")
    try:
        from google.cloud import bigquery
        client = bigquery.Client()
        # Try to list projects
        projects = list(client.list_projects())
        if projects:
            print("✅ Google Cloud authentication - OK")
            return True
        else:
            print("❌ Google Cloud authentication - cannot access projects")
            return False
    except Exception as e:
        print(f"❌ Google Cloud authentication failed: {e}")
        print("💡 Run: gcloud auth application-default login")
        return False

def check_config_files():
    """Check configuration files"""
    print("\n⚙️ Checking configuration files...")
    config_files = [
        'config/database.yaml',
        '.env'
    ]
    
    all_exist = True
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"✅ {config_file} - exists")
        else:
            print(f"❌ {config_file} - not found")
            if config_file == 'config/database.yaml':
                print("💡 Run: cp config/database.yaml.template config/database.yaml")
            elif config_file == '.env':
                print("💡 Run: cp env.template .env")
            all_exist = False
    
    return all_exist

def check_data_files():
    """Check data files"""
    print("\n📊 Checking data files...")
    data_dir = Path('data')
    if data_dir.exists():
        files = list(data_dir.glob('*.csv')) + list(data_dir.glob('*.json'))
        if files:
            print(f"✅ Data directory contains {len(files)} files")
            return True
        else:
            print("❌ Data directory is empty")
            return False
    else:
        print("❌ Data directory does not exist")
        return False

def main():
    """Main function"""
    print("🚀 Mirror of History - Environment Verification")
    print("=" * 50)
    
    checks = [
        check_python_version,
        check_dependencies,
        check_google_cloud_auth,
        check_config_files,
        check_data_files
    ]
    
    results = []
    for check in checks:
        results.append(check())
    
    print("\n" + "=" * 50)
    print("📋 Verification Results")
    
    if all(results):
        print("🎉 All checks passed! Environment configuration is correct.")
        print("\n💡 Next steps:")
        print("   python run_mirror.py --show-dates")
        return 0
    else:
        print("⚠️ Some checks failed, please fix according to the above prompts.")
        print("\n📖 Detailed documentation: docs/setup.md")
        return 1

if __name__ == "__main__":
    sys.exit(main())
