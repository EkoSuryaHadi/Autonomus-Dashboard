#!/usr/bin/env python3
"""
Test script to verify ML model fixes and check for warnings
"""
import sys
import warnings
import logging
from io import StringIO

def test_ml_fixes():
    """Test the ML model fixes"""
    print("🔬 Testing ML Model Fixes")
    print("=" * 50)
    
    # Capture warnings
    with warnings.catch_warnings(record=True) as warning_list:
        warnings.simplefilter("always")
        
        # Capture logs
        log_capture_string = StringIO()
        ch = logging.StreamHandler(log_capture_string)
        ch.setLevel(logging.WARNING)
        
        try:
            print("1. Importing ML modules...")
            from ml_models import MLModelManager
            from data_loader import GTrackerDataLoader
            print("   ✅ Import successful")
            
            print("2. Initializing components...")
            data_loader = GTrackerDataLoader()
            ml_manager = MLModelManager(data_loader)
            print("   ✅ Initialization successful")
            
            print("3. Testing progress prediction model...")
            try:
                result = ml_manager.train_progress_prediction_model()
                if result and 'best_score' in result:
                    score = result['best_score']
                    print(f"   ✅ Progress model trained: R² = {score:.3f}")
                else:
                    print("   ⚠️  Progress model training returned empty result")
            except Exception as e:
                print(f"   ❌ Progress model failed: {e}")
            
            print("4. Testing risk classification model...")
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
            
            print("5. Testing prediction functions...")
            try:
                future_progress = ml_manager.predict_future_progress(days_ahead=7)
                print(f"   ✅ Future progress prediction: {len(future_progress)} days forecasted")
            except Exception as e:
                print(f"   ❌ Future progress prediction failed: {e}")
            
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
    
    # Check for warnings
    print("\n🚨 Warning Analysis:")
    print("-" * 30)
    
    lightgbm_warnings = [w for w in warning_list if 'LightGBM' in str(w.message)]
    sklearn_warnings = [w for w in warning_list if 'sklearn' in str(w.message) or 'UndefinedMetric' in str(w.message)]
    
    print(f"LightGBM warnings: {len(lightgbm_warnings)}")
    for w in lightgbm_warnings[:3]:  # Show first 3
        print(f"  - {w.message}")
    
    print(f"Sklearn warnings: {len(sklearn_warnings)}")
    for w in sklearn_warnings[:3]:  # Show first 3
        print(f"  - {w.message}")
    
    other_warnings = [w for w in warning_list if 'LightGBM' not in str(w.message) and 'sklearn' not in str(w.message) and 'UndefinedMetric' not in str(w.message)]
    print(f"Other warnings: {len(other_warnings)}")
    
    print(f"\n📊 Summary:")
    print(f"  Total warnings: {len(warning_list)}")
    print(f"  LightGBM warnings: {len(lightgbm_warnings)}")
    print(f"  Sklearn warnings: {len(sklearn_warnings)}")
    
    if len(lightgbm_warnings) == 0 and len(sklearn_warnings) == 0:
        print("  🎉 All major ML warnings resolved!")
        return True
    else:
        print("  ⚠️  Some warnings still present")
        return False

if __name__ == "__main__":
    success = test_ml_fixes()
    sys.exit(0 if success else 1)