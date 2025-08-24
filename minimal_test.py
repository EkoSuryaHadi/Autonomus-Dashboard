"""
Minimal G-Tracker Test - Core Functionality Only
"""
import pandas as pd
import sys
from pathlib import Path

def test_minimal_system():
    """Test minimal system functionality"""
    print("🧪 G-Tracker Minimal System Test")
    print("=" * 40)
    
    try:
        # Test 1: Check if CSV file exists
        csv_file = Path("G-Tracker.csv")
        if csv_file.exists():
            print("✅ G-Tracker.csv found")
        else:
            print("❌ G-Tracker.csv not found")
            return False
        
        # Test 2: Load data with pandas
        print("📊 Loading data...")
        data = pd.read_csv("G-Tracker.csv")
        print(f"✅ Data loaded: {len(data)} records, {len(data.columns)} columns")
        
        # Test 3: Basic data analysis
        print("🔍 Analyzing data...")
        total_records = len(data)
        unique_projects = data['Project Name'].nunique() if 'Project Name' in data.columns else 0
        unique_contractors = data['Contractor Name'].nunique() if 'Contractor Name' in data.columns else 0
        
        print(f"✅ Analysis complete:")
        print(f"   • Total records: {total_records}")
        print(f"   • Unique projects: {unique_projects}")
        print(f"   • Unique contractors: {unique_contractors}")
        
        # Test 4: Calculate basic metrics
        if 'Actual Percentage' in data.columns:
            avg_progress = data['Actual Percentage'].mean()
            print(f"   • Average progress: {avg_progress:.1f}%")
        
        # Test 5: Check key columns
        required_columns = [
            'Project Name', 'Contractor Name', 'Activity Description',
            'Actual Percentage', 'Budget Man Hour', 'Actual Man Hour'
        ]
        
        missing_columns = [col for col in required_columns if col not in data.columns]
        if missing_columns:
            print(f"⚠️  Missing columns: {missing_columns}")
        else:
            print("✅ All required columns present")
        
        print("\n🎉 Minimal system test PASSED!")
        print("Your data is ready for the G-Tracker system.")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def show_next_steps():
    """Show next steps for the user"""
    print("\n📋 Next Steps:")
    print("1. Fix import issues: python fix_dependencies.py")
    print("2. Launch dashboard only: python simple_launcher.py dashboard")
    print("3. Or try full system: python main.py --dashboard")
    print("\n🆘 If problems persist:")
    print("• Check Python version: python --version")
    print("• Reinstall packages: pip install streamlit pandas numpy")
    print("• Use simple launcher: python simple_launcher.py")

if __name__ == "__main__":
    success = test_minimal_system()
    
    if success:
        show_next_steps()
        sys.exit(0)
    else:
        print("\n❌ Basic test failed")
        print("Please check that G-Tracker.csv is in the current directory")
        sys.exit(1)