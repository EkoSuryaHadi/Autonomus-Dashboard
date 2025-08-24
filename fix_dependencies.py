"""
G-Tracker Dependency Checker and Installer
"""
import sys
import subprocess
import importlib
from pathlib import Path

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
        return False

def check_core_modules():
    """Check if core Python modules are working"""
    core_modules = [
        'json', 'datetime', 'pathlib', 'logging', 
        'threading', 'time', 'sys', 'os'
    ]
    
    print("🔍 Checking core Python modules...")
    all_good = True
    
    for module in core_modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module} - CRITICAL ERROR")
            all_good = False
    
    return all_good

def install_package(package):
    """Install a single package using pip"""
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package, "--user"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def check_and_install_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn', 'plotly',
        'streamlit', 'scikit-learn', 'schedule'
    ]
    
    print("📦 Checking required packages...")
    
    missing_packages = []
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n🔧 Installing {len(missing_packages)} missing packages...")
        
        for package in missing_packages:
            print(f"  📥 Installing {package}...")
            if install_package(package):
                print(f"    ✅ {package} installed")
            else:
                print(f"    ❌ Failed to install {package}")
        
        print("\n🔄 Re-checking packages...")
        failed_packages = []
        for package in missing_packages:
            try:
                importlib.import_module(package)
                print(f"  ✅ {package}")
            except ImportError:
                print(f"  ❌ {package} - Still missing")
                failed_packages.append(package)
        
        return len(failed_packages) == 0
    
    return True

def check_email_functionality():
    """Check email functionality with fallback"""
    print("📧 Checking email functionality...")
    try:
        from email.mime.text import MimeText
        from email.mime.multipart import MimeMultipart
        import smtplib
        print("  ✅ Email modules available")
        return True
    except ImportError as e:
        print(f"  ⚠️  Email modules not available: {e}")
        print("  ℹ️  Email notifications will be disabled (system will still work)")
        return False

def check_optional_packages():
    """Check optional packages"""
    optional_packages = {
        'requests': 'Slack notifications',
        'xgboost': 'Advanced ML models',
        'lightgbm': 'Advanced ML models',
        'openpyxl': 'Excel export functionality'
    }
    
    print("🔧 Checking optional packages...")
    
    for package, purpose in optional_packages.items():
        try:
            importlib.import_module(package)
            print(f"  ✅ {package} - {purpose}")
        except ImportError:
            print(f"  ⚠️  {package} - Missing ({purpose} will be limited)")

def fix_common_issues():
    """Try to fix common import issues"""
    print("🔧 Attempting to fix common issues...")
    
    # Try to upgrade pip
    try:
        print("  📦 Upgrading pip...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ], stdout=subprocess.DEVNULL)
        print("    ✅ pip upgraded")
    except:
        print("    ⚠️  Could not upgrade pip")
    
    # Install/upgrade setuptools
    try:
        print("  🔧 Installing setuptools...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "setuptools"
        ], stdout=subprocess.DEVNULL)
        print("    ✅ setuptools installed")
    except:
        print("    ⚠️  Could not install setuptools")

def main():
    """Main dependency checker"""
    print("🔍 G-Tracker Dependency Checker")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Python version incompatible. Please upgrade to Python 3.8+")
        return False
    
    # Check core modules
    if not check_core_modules():
        print("\n❌ Core Python modules missing. Please reinstall Python.")
        return False
    
    # Try to fix common issues
    fix_common_issues()
    
    # Check and install dependencies
    if not check_and_install_dependencies():
        print("\n⚠️  Some packages could not be installed automatically.")
        print("Try manual installation:")
        print("  pip install pandas numpy matplotlib seaborn plotly streamlit scikit-learn")
        return False
    
    # Check email functionality
    check_email_functionality()
    
    # Check optional packages
    check_optional_packages()
    
    print("\n" + "=" * 50)
    print("✅ Dependency check complete!")
    print("\nNext steps:")
    print("1. Try launching the system: python main.py --full")
    print("2. If issues persist, run: python main.py --test")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Dependency check failed")
        sys.exit(1)
    else:
        print("\n🎉 All dependencies OK!")
        sys.exit(0)"""
G-Tracker Dependency Checker and Installer
"""
import sys
import subprocess
import importlib
from pathlib import Path

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} - Requires Python 3.8+")
        return False

def check_core_modules():
    """Check if core Python modules are working"""
    core_modules = [
        'json', 'datetime', 'pathlib', 'logging', 
        'threading', 'time', 'sys', 'os'
    ]
    
    print("🔍 Checking core Python modules...")
    all_good = True
    
    for module in core_modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {module}")
        except ImportError:
            print(f"  ❌ {module} - CRITICAL ERROR")
            all_good = False
    
    return all_good

def install_package(package):
    """Install a single package using pip"""
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", package, "--user"
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def check_and_install_dependencies():
    """Check and install required dependencies"""
    required_packages = [
        'pandas', 'numpy', 'matplotlib', 'seaborn', 'plotly',
        'streamlit', 'scikit-learn', 'schedule'
    ]
    
    print("📦 Checking required packages...")
    
    missing_packages = []
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n🔧 Installing {len(missing_packages)} missing packages...")
        
        for package in missing_packages:
            print(f"  📥 Installing {package}...")
            if install_package(package):
                print(f"    ✅ {package} installed")
            else:
                print(f"    ❌ Failed to install {package}")
        
        print("\n🔄 Re-checking packages...")
        failed_packages = []
        for package in missing_packages:
            try:
                importlib.import_module(package)
                print(f"  ✅ {package}")
            except ImportError:
                print(f"  ❌ {package} - Still missing")
                failed_packages.append(package)
        
        return len(failed_packages) == 0
    
    return True

def check_email_functionality():
    """Check email functionality with fallback"""
    print("📧 Checking email functionality...")
    try:
        from email.mime.text import MimeText
        from email.mime.multipart import MimeMultipart
        import smtplib
        print("  ✅ Email modules available")
        return True
    except ImportError as e:
        print(f"  ⚠️  Email modules not available: {e}")
        print("  ℹ️  Email notifications will be disabled (system will still work)")
        return False

def check_optional_packages():
    """Check optional packages"""
    optional_packages = {
        'requests': 'Slack notifications',
        'xgboost': 'Advanced ML models',
        'lightgbm': 'Advanced ML models',
        'openpyxl': 'Excel export functionality'
    }
    
    print("🔧 Checking optional packages...")
    
    for package, purpose in optional_packages.items():
        try:
            importlib.import_module(package)
            print(f"  ✅ {package} - {purpose}")
        except ImportError:
            print(f"  ⚠️  {package} - Missing ({purpose} will be limited)")

def fix_common_issues():
    """Try to fix common import issues"""
    print("🔧 Attempting to fix common issues...")
    
    # Try to upgrade pip
    try:
        print("  📦 Upgrading pip...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "pip"
        ], stdout=subprocess.DEVNULL)
        print("    ✅ pip upgraded")
    except:
        print("    ⚠️  Could not upgrade pip")
    
    # Install/upgrade setuptools
    try:
        print("  🔧 Installing setuptools...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "--upgrade", "setuptools"
        ], stdout=subprocess.DEVNULL)
        print("    ✅ setuptools installed")
    except:
        print("    ⚠️  Could not install setuptools")

def main():
    """Main dependency checker"""
    print("🔍 G-Tracker Dependency Checker")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        print("\n❌ Python version incompatible. Please upgrade to Python 3.8+")
        return False
    
    # Check core modules
    if not check_core_modules():
        print("\n❌ Core Python modules missing. Please reinstall Python.")
        return False
    
    # Try to fix common issues
    fix_common_issues()
    
    # Check and install dependencies
    if not check_and_install_dependencies():
        print("\n⚠️  Some packages could not be installed automatically.")
        print("Try manual installation:")
        print("  pip install pandas numpy matplotlib seaborn plotly streamlit scikit-learn")
        return False
    
    # Check email functionality
    check_email_functionality()
    
    # Check optional packages
    check_optional_packages()
    
    print("\n" + "=" * 50)
    print("✅ Dependency check complete!")
    print("\nNext steps:")
    print("1. Try launching the system: python main.py --full")
    print("2. If issues persist, run: python main.py --test")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n❌ Dependency check failed")
        sys.exit(1)
    else:
        print("\n🎉 All dependencies OK!")
        sys.exit(0)