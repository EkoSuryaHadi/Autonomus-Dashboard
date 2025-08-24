#!/usr/bin/env python3
"""
Test script to verify sklearn warning suppression is working
"""
import sys
import warnings
import os

def test_sklearn_warnings():
    """Test that sklearn warnings are properly suppressed"""
    print("🧪 Testing Sklearn Warning Suppression")
    print("=" * 50)
    
    # Change to project directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    # Capture all warnings
    with warnings.catch_warnings(record=True) as warning_list:
        warnings.simplefilter("always")
        
        try:
            print("1. Importing ML modules...")
            from ml_models import MLModelManager
            from data_loader import GTrackerDataLoader
            print("   ✅ Import successful")
            
            print("2. Initializing components...")
            data_loader = GTrackerDataLoader()
            ml_manager = MLModelManager(data_loader)
            print("   ✅ Initialization successful")
            
            print("3. Testing risk classification model (main source of warnings)...")
            try:
                result = ml_manager.train_risk_classification_model()
                if result and 'model' in result:
                    print("   ✅ Risk model trained successfully")
                    if 'class_distribution' in result:
                        print(f"   📊 Class distribution: {result['class_distribution']}")
                else:
                    print("   ⚠️  Risk model training returned empty result")
            except Exception as e:
                print(f"   ❌ Risk model failed: {e}")
            
            print("4. Testing risk identification...")
            try:
                risk_activities = ml_manager.identify_risk_activities(threshold=0.5)
                print(f"   ✅ Risk identification: {len(risk_activities)} activities analyzed")
            except Exception as e:
                print(f"   ❌ Risk identification failed: {e}")
        
        except ImportError as e:
            print(f"   ❌ Import error: {e}")
            return False
        except Exception as e:
            print(f"   ❌ Unexpected error: {e}")
            return False
    
    # Analyze warnings
    print("\n🔍 Warning Analysis:")
    print("-" * 30)
    
    sklearn_warnings = []
    lightgbm_warnings = []
    other_warnings = []
    
    for w in warning_list:
        warning_str = str(w.message)
        if 'sklearn' in warning_str.lower() or 'undefinedmetric' in warning_str.lower() or 'precision and f-score are ill-defined' in warning_str.lower():
            sklearn_warnings.append(w)
        elif 'lightgbm' in warning_str.lower():
            lightgbm_warnings.append(w)
        else:
            other_warnings.append(w)
    
    print(f"Sklearn/UndefinedMetric warnings: {len(sklearn_warnings)}")
    if sklearn_warnings:
        print("❌ Still getting sklearn warnings:")
        for w in sklearn_warnings[:3]:  # Show first 3
            print(f"  - {w.message}")
    else:
        print("✅ No sklearn warnings detected!")
    
    print(f"LightGBM warnings: {len(lightgbm_warnings)}")
    print(f"Other warnings: {len(other_warnings)}")
    
    print(f"\n📊 Summary:")
    print(f"  Total warnings captured: {len(warning_list)}")
    print(f"  Sklearn warnings: {len(sklearn_warnings)}")
    
    if len(sklearn_warnings) == 0:
        print("  🎉 SUCCESS: All sklearn UndefinedMetricWarning eliminated!")
        return True
    else:
        print("  ⚠️  PARTIAL: Some sklearn warnings still present")
        return False

if __name__ == "__main__":
    success = test_sklearn_warnings()
    print(f"\nTest result: {'PASSED' if success else 'FAILED'}")
    sys.exit(0 if success else 1)