"""
G-Tracker Autonomous System - Main Application Launcher
"""
import sys
import subprocess
import argparse
from pathlib import Path
import threading
import time
from datetime import datetime

# Import G-Tracker modules with error handling
try:
    from config import config
    from autonomous_monitor import AutomousMonitor
    from test_system import run_all_tests
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("\n🔧 Troubleshooting:")
    print("1. Make sure all dependencies are installed: pip install -r requirements.txt")
    print("2. Verify you're in the correct directory: e:\\Project\\ML\\Project AI")
    print("3. Check Python version: python --version (3.8+ required)")
    print("4. Try running setup: python setup.py")
    sys.exit(1)

class GTrackerApp:
    """Main application controller for G-Tracker system"""
    
    def __init__(self):
        self.monitor = None
        self.dashboard_process = None
        
    def launch_dashboard(self):
        """Launch the Streamlit dashboard"""
        try:
            print("🚀 Launching G-Tracker Dashboard...")
            dashboard_path = Path(__file__).parent / "dashboard.py"
            
            cmd = [
                sys.executable, "-m", "streamlit", "run", 
                str(dashboard_path),
                "--server.port", str(config.DASHBOARD_PORT),
                "--server.address", config.DASHBOARD_HOST
            ]
            
            self.dashboard_process = subprocess.Popen(cmd)
            print(f"📊 Dashboard launched at http://{config.DASHBOARD_HOST}:{config.DASHBOARD_PORT}")
            return True
            
        except Exception as e:
            print(f"❌ Error launching dashboard: {str(e)}")
            return False
    
    def start_monitoring(self):
        """Start autonomous monitoring"""
        try:
            print("🤖 Starting Autonomous Monitoring...")
            self.monitor = AutomousMonitor()
            self.monitor.start_monitoring()
            print("✅ Autonomous monitoring started")
            return True
            
        except Exception as e:
            print(f"❌ Error starting monitoring: {str(e)}")
            return False
    
    def stop_monitoring(self):
        """Stop autonomous monitoring"""
        if self.monitor:
            print("🛑 Stopping autonomous monitoring...")
            self.monitor.stop_monitoring()
            print("✅ Monitoring stopped")
    
    def stop_dashboard(self):
        """Stop dashboard"""
        if self.dashboard_process:
            print("🛑 Stopping dashboard...")
            self.dashboard_process.terminate()
            self.dashboard_process.wait()
            print("✅ Dashboard stopped")
    
    def run_tests(self):
        """Run system tests"""
        print("🧪 Running System Tests...")
        success = run_all_tests()
        if success:
            print("✅ All tests passed!")
        else:
            print("❌ Some tests failed!")
        return success
    
    def show_status(self):
        """Show system status"""
        print("📊 G-Tracker System Status")
        print("=" * 40)
        
        # Dashboard status
        dashboard_status = "Running" if self.dashboard_process and self.dashboard_process.poll() is None else "Stopped"
        print(f"Dashboard: {dashboard_status}")
        
        # Monitoring status
        if self.monitor:
            monitor_status = self.monitor.get_system_status()
            print(f"Monitoring: {'Active' if monitor_status['monitoring_active'] else 'Inactive'}")
            print(f"Active Alerts: {monitor_status['active_alerts_count']}")
            print(f"Last Check: {monitor_status['last_check']}")
        else:
            print("Monitoring: Not initialized")
        
        print("=" * 40)
    
    def interactive_mode(self):
        """Run in interactive mode"""
        print("🎮 G-Tracker Interactive Mode")
        print("Commands: dashboard, monitor, status, test, quit")
        
        while True:
            try:
                command = input("\nG-Tracker> ").strip().lower()
                
                if command == "dashboard":
                    self.launch_dashboard()
                    
                elif command == "monitor":
                    self.start_monitoring()
                    
                elif command == "status":
                    self.show_status()
                    
                elif command == "test":
                    self.run_tests()
                    
                elif command in ["quit", "exit", "q"]:
                    print("🛑 Shutting down...")
                    self.stop_monitoring()
                    self.stop_dashboard()
                    break
                    
                elif command == "help":
                    print("Available commands:")
                    print("  dashboard - Launch web dashboard")
                    print("  monitor   - Start autonomous monitoring")
                    print("  status    - Show system status")
                    print("  test      - Run system tests")
                    print("  quit      - Exit application")
                    
                else:
                    print(f"Unknown command: {command}. Type 'help' for available commands.")
                    
            except KeyboardInterrupt:
                print("\n🛑 Shutting down...")
                self.stop_monitoring()
                self.stop_dashboard()
                break
            except Exception as e:
                print(f"❌ Error: {str(e)}")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="G-Tracker Autonomous Project Management System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --full                    # Launch complete system
  python main.py --dashboard               # Launch dashboard only
  python main.py --monitor                 # Start monitoring only
  python main.py --test                    # Run tests
  python main.py --interactive             # Interactive mode
        """
    )
    
    parser.add_argument('--full', action='store_true', 
                       help='Launch complete system (dashboard + monitoring)')
    parser.add_argument('--dashboard', action='store_true', 
                       help='Launch dashboard only')
    parser.add_argument('--monitor', action='store_true', 
                       help='Start autonomous monitoring only')
    parser.add_argument('--test', action='store_true', 
                       help='Run system tests')
    parser.add_argument('--interactive', action='store_true', 
                       help='Run in interactive mode')
    parser.add_argument('--status', action='store_true', 
                       help='Show system status')
    
    args = parser.parse_args()
    
    app = GTrackerApp()
    
    print("🚀 G-Tracker Autonomous System")
    print("=" * 50)
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    try:
        if args.test:
            app.run_tests()
            
        elif args.full:
            print("🔄 Launching complete system...")
            app.launch_dashboard()
            app.start_monitoring()
            
            print("\n✅ System launched successfully!")
            print(f"🌐 Dashboard: http://{config.DASHBOARD_HOST}:{config.DASHBOARD_PORT}")
            print("🤖 Autonomous monitoring active")
            print("\nPress Ctrl+C to stop the system...")
            
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                print("\n🛑 Shutting down system...")
                app.stop_monitoring()
                app.stop_dashboard()
                
        elif args.dashboard:
            app.launch_dashboard()
            print("Press Ctrl+C to stop...")
            try:
                if app.dashboard_process:
                    app.dashboard_process.wait()
                else:
                    print("❌ Dashboard failed to start")
            except KeyboardInterrupt:
                app.stop_dashboard()
                
        elif args.monitor:
            app.start_monitoring()
            print("Press Ctrl+C to stop...")
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                app.stop_monitoring()
                
        elif args.status:
            app.show_status()
            
        elif args.interactive:
            app.interactive_mode()
            
        else:
            print("ℹ️  Use --help to see available options")
            print("Quick start: python main.py --full")
            
    except Exception as e:
        print(f"❌ Application error: {str(e)}")
        sys.exit(1)
    
    print("👋 G-Tracker system stopped. Goodbye!")

if __name__ == "__main__":
    main()