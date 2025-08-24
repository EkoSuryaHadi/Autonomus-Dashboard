"""
G-Tracker System Tests and Validation
"""
import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import tempfile
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from config import config
from data_loader import GTrackerDataLoader, get_contractor_performance
from analysis_engine import GTrackerAnalysisEngine
from ml_models import MLModelManager
from autonomous_monitor import AutomousMonitor, AlertManager, Alert

class TestDataLoader(unittest.TestCase):
    """Test data loading and preprocessing"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.data_loader = GTrackerDataLoader()
    
    def test_load_data(self):
        """Test data loading"""
        try:
            data = self.data_loader.load_data()
            self.assertIsInstance(data, pd.DataFrame)
            self.assertGreater(len(data), 0)
            print(f"✓ Data loaded: {len(data)} records")
        except Exception as e:
            self.fail(f"Data loading failed: {str(e)}")
    
    def test_preprocess_data(self):
        """Test data preprocessing"""
        try:
            data = self.data_loader.preprocess_data()
            self.assertIsInstance(data, pd.DataFrame)
            
            # Check for derived metrics
            expected_columns = [
                'Progress_Variance', 'MH_Efficiency', 'Cost_Variance',
                'Schedule_Performance', 'Quality_Indicator'
            ]
            
            for col in expected_columns:
                self.assertIn(col, data.columns, f"Missing column: {col}")
            
            print("✓ Data preprocessing completed with derived metrics")
        except Exception as e:
            self.fail(f"Data preprocessing failed: {str(e)}")
    
    def test_summary_statistics(self):
        """Test summary statistics generation"""
        try:
            summary = self.data_loader.get_summary_statistics()
            self.assertIsInstance(summary, dict)
            
            # Check required keys
            required_keys = ['total_records', 'unique_projects', 'overall_progress']
            for key in required_keys:
                self.assertIn(key, summary, f"Missing summary key: {key}")
            
            print("✓ Summary statistics generated successfully")
        except Exception as e:
            self.fail(f"Summary statistics failed: {str(e)}")

class TestAnalysisEngine(unittest.TestCase):
    """Test analysis engine functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.data_loader = GTrackerDataLoader()
        self.analysis_engine = GTrackerAnalysisEngine(self.data_loader)
    
    def test_kpi_calculation(self):
        """Test KPI calculations"""
        try:
            kpis = self.analysis_engine.calculate_all_kpis()
            self.assertIsInstance(kpis, dict)
            
            # Check that all configured KPIs are present
            for kpi_name in config.KPI_METRICS:
                self.assertIn(kpi_name, kpis, f"Missing KPI: {kpi_name}")
                
                kpi = kpis[kpi_name]
                self.assertIsInstance(kpi.value, (int, float))
                self.assertIn(kpi.status, ['excellent', 'good', 'warning', 'critical'])
            
            print(f"✓ All {len(kpis)} KPIs calculated successfully")
        except Exception as e:
            self.fail(f"KPI calculation failed: {str(e)}")
    
    def test_bottleneck_identification(self):
        """Test bottleneck identification"""
        try:
            bottlenecks = self.analysis_engine.identify_bottlenecks()
            self.assertIsInstance(bottlenecks, list)
            
            if bottlenecks:
                # Check bottleneck structure
                for bottleneck in bottlenecks:
                    required_keys = ['activity', 'severity', 'issues']
                    for key in required_keys:
                        self.assertIn(key, bottleneck, f"Missing bottleneck key: {key}")
            
            print(f"✓ Bottleneck analysis completed: {len(bottlenecks)} issues found")
        except Exception as e:
            self.fail(f"Bottleneck identification failed: {str(e)}")
    
    def test_recommendations(self):
        """Test recommendation generation"""
        try:
            recommendations = self.analysis_engine.generate_recommendations()
            self.assertIsInstance(recommendations, list)
            
            if recommendations:
                for rec in recommendations:
                    required_keys = ['type', 'priority', 'description']
                    for key in required_keys:
                        self.assertIn(key, rec, f"Missing recommendation key: {key}")
            
            print(f"✓ Generated {len(recommendations)} recommendations")
        except Exception as e:
            self.fail(f"Recommendation generation failed: {str(e)}")

class TestMLModels(unittest.TestCase):
    """Test machine learning models"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.data_loader = GTrackerDataLoader()
        self.ml_manager = MLModelManager(self.data_loader)
    
    def test_feature_preparation(self):
        """Test feature preparation for ML"""
        try:
            data = self.data_loader.preprocess_data()
            X, feature_info = self.ml_manager.prepare_features(data)
            
            self.assertIsInstance(X, pd.DataFrame)
            self.assertIsInstance(feature_info, dict)
            self.assertGreater(len(X.columns), 0)
            
            print(f"✓ Features prepared: {len(X.columns)} features for {len(X)} samples")
        except Exception as e:
            self.fail(f"Feature preparation failed: {str(e)}")
    
    def test_progress_prediction_model(self):
        """Test progress prediction model training"""
        try:
            result = self.ml_manager.train_progress_prediction_model()
            
            self.assertIsInstance(result, dict)
            self.assertIn('best_model', result)
            self.assertIn('best_score', result)
            
            # Check if model was stored
            model_key = 'progress_prediction_Actual Percentage'
            self.assertIn(model_key, self.ml_manager.models)
            
            print(f"✓ Progress prediction model trained: R² = {result['best_score']:.3f}")
        except Exception as e:
            self.fail(f"Progress prediction model training failed: {str(e)}")
    
    def test_risk_classification_model(self):
        """Test risk classification model training"""
        try:
            result = self.ml_manager.train_risk_classification_model()
            
            self.assertIsInstance(result, dict)
            self.assertIn('model', result)
            
            # Check if model was stored
            self.assertIn('risk_classification', self.ml_manager.models)
            
            print("✓ Risk classification model trained successfully")
        except Exception as e:
            self.fail(f"Risk classification model training failed: {str(e)}")
    
    def test_predictions(self):
        """Test model predictions"""
        try:
            # Train models first
            self.ml_manager.train_progress_prediction_model()
            self.ml_manager.train_risk_classification_model()
            
            # Test future progress prediction
            future_progress = self.ml_manager.predict_future_progress(days_ahead=7)
            self.assertIsInstance(future_progress, pd.DataFrame)
            
            # Test risk activity identification
            risk_activities = self.ml_manager.identify_risk_activities(threshold=0.3)
            self.assertIsInstance(risk_activities, pd.DataFrame)
            
            print(f"✓ Predictions generated: {len(future_progress)} future points, {len(risk_activities)} risk activities")
        except Exception as e:
            self.fail(f"Prediction generation failed: {str(e)}")

class TestAutonomousMonitor(unittest.TestCase):
    """Test autonomous monitoring system"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.monitor = AutomousMonitor()
    
    def test_alert_manager(self):
        """Test alert management"""
        try:
            alert_manager = AlertManager()
            
            # Create test alert
            test_alert = Alert(
                id="test_alert_001",
                timestamp=datetime.now(),
                severity="medium",
                category="test",
                title="Test Alert",
                description="This is a test alert",
                data={"test": True}
            )
            
            # Add alert
            alert_manager.add_alert(test_alert)
            
            # Check active alerts
            active_alerts = alert_manager.get_active_alerts()
            self.assertGreater(len(active_alerts), 0)
            
            # Resolve alert
            alert_manager.resolve_alert("test_alert_001")
            
            print("✓ Alert management system working correctly")
        except Exception as e:
            self.fail(f"Alert management failed: {str(e)}")
    
    def test_monitoring_checks(self):
        """Test individual monitoring checks"""
        try:
            # Test KPI threshold checking
            kpi_alerts = self.monitor.check_kpi_thresholds()
            self.assertIsInstance(kpi_alerts, list)
            
            # Test progress anomaly checking
            progress_alerts = self.monitor.check_progress_anomalies()
            self.assertIsInstance(progress_alerts, list)
            
            # Test cost overrun checking
            cost_alerts = self.monitor.check_cost_overruns()
            self.assertIsInstance(cost_alerts, list)
            
            # Test quality issue checking
            quality_alerts = self.monitor.check_quality_issues()
            self.assertIsInstance(quality_alerts, list)
            
            total_alerts = len(kpi_alerts) + len(progress_alerts) + len(cost_alerts) + len(quality_alerts)
            print(f"✓ Monitoring checks completed: {total_alerts} alerts generated")
        except Exception as e:
            self.fail(f"Monitoring checks failed: {str(e)}")
    
    def test_system_status(self):
        """Test system status reporting"""
        try:
            status = self.monitor.get_system_status()
            self.assertIsInstance(status, dict)
            
            required_keys = ['monitoring_active', 'active_alerts_count', 'total_alerts']
            for key in required_keys:
                self.assertIn(key, status, f"Missing status key: {key}")
            
            print("✓ System status reporting working correctly")
        except Exception as e:
            self.fail(f"System status failed: {str(e)}")

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def test_end_to_end_workflow(self):
        """Test complete end-to-end workflow"""
        try:
            print("\n🔄 Running end-to-end integration test...")
            
            # 1. Load and preprocess data
            data_loader = GTrackerDataLoader()
            data = data_loader.preprocess_data()
            print(f"  ✓ Data loaded: {len(data)} records")
            
            # 2. Run analysis
            analysis_engine = GTrackerAnalysisEngine(data_loader)
            kpis = analysis_engine.calculate_all_kpis()
            bottlenecks = analysis_engine.identify_bottlenecks()
            recommendations = analysis_engine.generate_recommendations()
            print(f"  ✓ Analysis completed: {len(kpis)} KPIs, {len(bottlenecks)} bottlenecks, {len(recommendations)} recommendations")
            
            # 3. Train ML models
            ml_manager = MLModelManager(data_loader)
            progress_result = ml_manager.train_progress_prediction_model()
            risk_result = ml_manager.train_risk_classification_model()
            print(f"  ✓ ML models trained: Progress R² = {progress_result['best_score']:.3f}")
            
            # 4. Test monitoring
            monitor = AutomousMonitor()
            monitor.run_monitoring_cycle()
            status = monitor.get_system_status()
            print(f"  ✓ Monitoring cycle completed: {status['active_alerts_count']} active alerts")
            
            # 5. Export reports
            report_path = analysis_engine.export_analysis_report()
            print(f"  ✓ Report exported: {report_path}")
            
            print("🎉 End-to-end integration test completed successfully!")
            
        except Exception as e:
            self.fail(f"End-to-end workflow failed: {str(e)}")

def run_all_tests():
    """Run all test suites"""
    print("🧪 G-Tracker System Test Suite")
    print("=" * 50)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_classes = [
        TestDataLoader,
        TestAnalysisEngine,
        TestMLModels,
        TestAutonomousMonitor,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 50)
    if result.wasSuccessful():
        print("🎉 All tests passed successfully!")
        print(f"✅ Ran {result.testsRun} tests")
    else:
        print("❌ Some tests failed!")
        print(f"🔴 Failures: {len(result.failures)}")
        print(f"🔴 Errors: {len(result.errors)}")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    run_all_tests()