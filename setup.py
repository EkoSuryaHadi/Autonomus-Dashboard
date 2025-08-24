"""
G-Tracker System Setup Script
"""
import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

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

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    directories = ["data", "models", "reports", "logs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ Directories created")

def verify_data_file():
    """Verify G-Tracker CSV file exists"""
    csv_file = Path("G-Tracker.csv")
    if csv_file.exists():
        print("✅ G-Tracker.csv found")
        return True
    else:
        print("⚠️  G-Tracker.csv not found - please ensure the file is in the project directory")
        return False

def run_initial_test():
    """Run initial system test"""
    print("🧪 Running initial system test...")
    try:
        # Import and test basic functionality
        from data_loader import GTrackerDataLoader
        
        loader = GTrackerDataLoader()
        data = loader.load_data()
        print(f"✅ Data loaded successfully: {len(data)} records")
        
        summary = loader.get_summary_statistics()
        print(f"✅ Summary statistics generated: {summary['total_records']} total records")
        
        return True
    except Exception as e:
        print(f"❌ Initial test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 G-Tracker Autonomous System Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Verify data file
    data_exists = verify_data_file()
    
    # Run initial test if data exists
    if data_exists:
        if not run_initial_test():
            print("⚠️  Initial test failed, but setup is complete")
    
    print("\n" + "=" * 50)
    print("🎉 G-Tracker Setup Complete!")
    print("\nNext steps:")
    print("1. Ensure G-Tracker.csv is in the project directory")
    print("2. Run: python main.py --test")
    print("3. Launch system: python main.py --full")
    print("\nFor help: python main.py --help")

if __name__ == "__main__":
    main()"""
G-Tracker System Setup Script
"""
import subprocess
import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {sys.version.split()[0]} detected")
    return True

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

def create_directories():
    """Create necessary directories"""
    print("📁 Creating directories...")
    directories = ["data", "models", "reports", "logs"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    
    print("✅ Directories created")

def verify_data_file():
    """Verify G-Tracker CSV file exists"""
    csv_file = Path("G-Tracker.csv")
    if csv_file.exists():
        print("✅ G-Tracker.csv found")
        return True
    else:
        print("⚠️  G-Tracker.csv not found - please ensure the file is in the project directory")
        return False

def run_initial_test():
    """Run initial system test"""
    print("🧪 Running initial system test...")
    try:
        # Import and test basic functionality
        from data_loader import GTrackerDataLoader
        
        loader = GTrackerDataLoader()
        data = loader.load_data()
        print(f"✅ Data loaded successfully: {len(data)} records")
        
        summary = loader.get_summary_statistics()
        print(f"✅ Summary statistics generated: {summary['total_records']} total records")
        
        return True
    except Exception as e:
        print(f"❌ Initial test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 G-Tracker Autonomous System Setup")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Verify data file
    data_exists = verify_data_file()
    
    # Run initial test if data exists
    if data_exists:
        if not run_initial_test():
            print("⚠️  Initial test failed, but setup is complete")
    
    print("\n" + "=" * 50)
    print("🎉 G-Tracker Setup Complete!")
    print("\nNext steps:")
    print("1. Ensure G-Tracker.csv is in the project directory")
    print("2. Run: python main.py --test")
    print("3. Launch system: python main.py --full")
    print("\nFor help: python main.py --help")

if __name__ == "__main__":
    main()