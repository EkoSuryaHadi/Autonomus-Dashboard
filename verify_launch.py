"""
G-Tracker System Launch Verification
"""
import requests
import time
import sys
from pathlib import Path

def check_dashboard_status(port=8050, host="localhost", timeout=30):
    """Check if the dashboard is running"""
    url = f"http://{host}:{port}"
    
    print(f"🔍 Checking dashboard at {url}...")
    
    for attempt in range(timeout):
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ Dashboard is running at {url}")
                return True
        except requests.exceptions.RequestException:
            if attempt == 0:
                print("⏳ Waiting for dashboard to start...")
            time.sleep(1)
    
    print(f"❌ Dashboard not accessible at {url}")
    return False

def check_data_file():
    """Check if G-Tracker.csv exists"""
    csv_file = Path("G-Tracker.csv")
    if csv_file.exists():
        print("✅ G-Tracker.csv found")
        return True
    else:
        print("❌ G-Tracker.csv not found")
        return False

def check_directories():
    """Check if required directories exist"""
    directories = ["data", "models", "reports", "logs"]
    all_exist = True
    
    for directory in directories:
        if Path(directory).exists():
            print(f"✅ Directory '{directory}' exists")
        else:
            print(f"❌ Directory '{directory}' missing")
            all_exist = False
    
    return all_exist

def test_basic_functionality():
    """Test basic system functionality"""
    try:
        print("🧪 Testing basic functionality...")
        
        # Test data loading
        from data_loader import GTrackerDataLoader
        loader = GTrackerDataLoader()
        data = loader.load_data()
        print(f"✅ Data loaded: {len(data)} records")
        
        # Test summary statistics
        summary = loader.get_summary_statistics()
        print(f"✅ Analysis working: {summary['total_records']} total records")
        
        return True
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def main():
    """Main verification function"""
    print("🔍 G-Tracker System Launch Verification")
    print("=" * 50)
    
    # Check components
    data_ok = check_data_file()
    dirs_ok = check_directories()
    func_ok = test_basic_functionality()
    dashboard_ok = check_dashboard_status()
    
    print("\n" + "=" * 50)
    print("📊 System Status Summary:")
    print(f"  Data File: {'✅' if data_ok else '❌'}")
    print(f"  Directories: {'✅' if dirs_ok else '❌'}")
    print(f"  Basic Functions: {'✅' if func_ok else '❌'}")
    print(f"  Dashboard: {'✅' if dashboard_ok else '❌'}")
    
    if all([data_ok, dirs_ok, func_ok, dashboard_ok]):
        print("\n🎉 System launched successfully!")
        print(f"🌐 Access dashboard: http://localhost:8050")
        print("🤖 Autonomous monitoring is active")
        print("\nNext steps:")
        print("1. Open http://localhost:8050 in your browser")
        print("2. Explore the 6 dashboard tabs")
        print("3. Review AI-generated recommendations")
        print("4. Check autonomous alerts")
    else:
        print("\n⚠️  Some components need attention")
        print("Run: python main.py --help for troubleshooting")
    
    return all([data_ok, dirs_ok, func_ok, dashboard_ok])

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)