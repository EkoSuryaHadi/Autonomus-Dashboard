"""
G-Tracker Simple Launcher (No Email Dependencies)
"""
import sys
import subprocess
from pathlib import Path

def launch_dashboard_only():
    """Launch just the dashboard without monitoring"""
    try:
        print("🚀 Launching G-Tracker Dashboard (Simple Mode)")
        print("=" * 50)
        
        dashboard_path = Path(__file__).parent / "dashboard.py"
        
        if not dashboard_path.exists():
            print("❌ Dashboard file not found")
            return False
        
        print("📊 Starting Streamlit dashboard...")
        print("🌐 Dashboard will be available at: http://localhost:8050")
        print("⏳ Please wait for the dashboard to load...")
        print("\nPress Ctrl+C to stop the dashboard")
        
        # Launch dashboard
        cmd = [
            sys.executable, "-m", "streamlit", "run", 
            str(dashboard_path),
            "--server.port", "8050",
            "--server.address", "localhost"
        ]
        
        subprocess.run(cmd)
        return True
        
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
        return True
    except Exception as e:
        print(f"❌ Error launching dashboard: {e}")
        return False

def test_basic_functionality():
    """Test basic data loading without monitoring"""
    try:
        print("🧪 Testing basic functionality...")
        
        # Test data loading
        sys.path.append(str(Path(__file__).parent))
        from data_loader import GTrackerDataLoader
        
        loader = GTrackerDataLoader()
        data = loader.load_data()
        print(f"✅ Data loaded successfully: {len(data)} records")
        
        # Test basic analysis
        summary = loader.get_summary_statistics()
        print(f"✅ Analysis working: {summary['total_records']} total records")
        print(f"✅ Project: {summary.get('unique_projects', 'N/A')} projects")
        print(f"✅ Contractors: {summary.get('unique_contractors', 'N/A')} contractors")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def show_help():
    """Show help information"""
    print("🆘 G-Tracker Simple Launcher Help")
    print("=" * 40)
    print("Available commands:")
    print("  python simple_launcher.py dashboard  - Launch dashboard only")
    print("  python simple_launcher.py test      - Test basic functionality")
    print("  python simple_launcher.py help      - Show this help")
    print("\nTroubleshooting:")
    print("1. Run: python fix_dependencies.py")
    print("2. Make sure G-Tracker.csv is in this directory")
    print("3. Check Python version: python --version (3.8+ required)")

def main():
    """Main function"""
    if len(sys.argv) < 2:
        command = "dashboard"  # Default to dashboard
    else:
        command = sys.argv[1].lower()
    
    if command == "dashboard":
        launch_dashboard_only()
    elif command == "test":
        if test_basic_functionality():
            print("\n🎉 Basic functionality test passed!")
            print("You can now run: python simple_launcher.py dashboard")
        else:
            print("\n❌ Basic functionality test failed")
            print("Try running: python fix_dependencies.py")
    elif command == "help":
        show_help()
    else:
        print(f"❌ Unknown command: {command}")
        show_help()

if __name__ == "__main__":
    main()