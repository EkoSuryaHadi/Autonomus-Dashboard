"""
G-Tracker Dashboard Browser Launcher
"""
import webbrowser
import time
import requests

def launch_dashboard():
    """Launch the G-Tracker dashboard in default browser"""
    url = "http://localhost:8050"
    
    print("🚀 G-Tracker Dashboard Launcher")
    print("=" * 40)
    
    # Check if dashboard is running
    print("🔍 Checking dashboard status...")
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print("✅ Dashboard is running!")
            print(f"🌐 Opening {url} in your browser...")
            
            # Launch browser
            webbrowser.open(url)
            
            print("\n📊 Dashboard Features:")
            print("  📈 Overview - KPIs and progress charts")
            print("  👷 Performance - Contractor analysis")
            print("  🚨 Issues - Bottlenecks and problems")
            print("  🔮 Predictions - AI forecasts and risks")
            print("  💡 Recommendations - Action items")
            print("  📥 Export - Reports and data export")
            
            print(f"\n🎯 Access URL: {url}")
            
        else:
            print("❌ Dashboard not responding")
            print("Try running: python main.py --dashboard")
            
    except requests.exceptions.RequestException:
        print("❌ Dashboard not accessible")
        print("Make sure the system is running:")
        print("  python main.py --full")

if __name__ == "__main__":
    launch_dashboard()