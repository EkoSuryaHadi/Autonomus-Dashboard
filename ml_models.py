"""
G-Tracker Machine Learning Models - Predictive Analytics Module
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import logging
import pickle
import joblib
from pathlib import Path
import warnings

# Suppress sklearn UndefinedMetricWarning globally for this module
warnings.filterwarnings('ignore', category=UserWarning, module='sklearn.metrics')
warnings.filterwarnings('ignore', message='.*UndefinedMetricWarning.*')
warnings.filterwarnings('ignore', message='.*Precision and F-score are ill-defined.*')
warnings.filterwarnings('ignore', message='.*F-score is ill-defined.*')
warnings.filterwarnings('ignore', message='.*invalid value encountered.*')

from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
import xgboost as xgb
import lightgbm as lgb

from config import config
from data_loader import GTrackerDataLoader

class MLModelManager:
    """Manages machine learning models for G-Tracker predictions"""
    
    def __init__(self, data_loader: Optional[GTrackerDataLoader] = None):
        self.data_loader = data_loader or GTrackerDataLoader()
        self.logger = self._setup_logging()
        self.models = {}
        self.scalers = {}
        self.encoders = {}
        self.feature_importance = {}
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for ML models"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(config.LOGS_DIR / "ml_models.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def prepare_features(self, data: pd.DataFrame = None) -> Tuple[pd.DataFrame, Dict]:
        """Prepare features for machine learning models"""
        if data is None:
            data = self.data_loader.preprocess_data()
        
        # Select relevant features for ML
        feature_columns = [
            'Budget Quantity', 'Man Hour Rate', 'Unit Rate', 'Budget Man Hour',
            'Last Accum %', 'Incidence Protocol', 'Is_Critical', 'Days_Since_Start'
        ]
        
        # Add categorical features
        categorical_features = [
            'Work Package Code', 'Contractor Name', 'Area Code', 
            'Activity Code', 'UOM', 'Key Activity'
        ]
        
        # Create feature dataframe
        features_df = data.copy()
        
        # Handle categorical variables
        for cat_col in categorical_features:
            if cat_col in features_df.columns:
                if cat_col not in self.encoders:
                    self.encoders[cat_col] = LabelEncoder()
                    features_df[f'{cat_col}_encoded'] = self.encoders[cat_col].fit_transform(
                        features_df[cat_col].astype(str)
                    )
                else:
                    features_df[f'{cat_col}_encoded'] = self.encoders[cat_col].transform(
                        features_df[cat_col].astype(str)
                    )
                feature_columns.append(f'{cat_col}_encoded')
        
        # Add engineered features
        engineered_features = self._create_engineered_features(features_df)
        features_df = pd.concat([features_df, engineered_features], axis=1)
        
        # Select final feature set
        available_features = [col for col in feature_columns if col in features_df.columns]
        X = features_df[available_features].fillna(0)
        
        # Clean feature names (remove whitespace and special characters)
        clean_feature_names = []
        for feature in available_features:
            clean_name = feature.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('/', '_')
            clean_feature_names.append(clean_name)
        
        # Rename columns to clean names
        X.columns = clean_feature_names
        
        # Feature metadata
        feature_info = {
            'feature_names': clean_feature_names,
            'original_feature_names': available_features,
            'categorical_features': [f'{col}_encoded'.replace(' ', '_').replace('-', '_').replace('(', '').replace(')', '').replace('/', '_') 
                                   for col in categorical_features if col in data.columns],
            'numerical_features': [name for name, orig in zip(clean_feature_names, available_features) 
                                 if not orig.endswith('_encoded')]
        }
        
        return X, feature_info
    
    def _create_engineered_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create additional engineered features"""
        engineered = pd.DataFrame(index=df.index)
        
        # Resource intensity
        engineered['Resource_Intensity'] = df['Budget Man Hour'] / (df['Budget Quantity'] + 1)
        
        # Progress momentum (rate of progress)
        if 'Days_Since_Start' in df.columns:
            engineered['Progress_Rate'] = df['Actual Percentage'] / (df['Days_Since_Start'] + 1)
        
        # Complexity indicator
        engineered['Activity_Complexity'] = (
            df['Budget Man Hour'] * df['Man Hour Rate'] / (df['Unit Rate'] + 1)
        )
        
        # Project phase (early, middle, late)
        if 'Days_Since_Start' in df.columns:
            try:
                # Ensure numeric data and handle missing values
                days_col = pd.to_numeric(df['Days_Since_Start'], errors='coerce').fillna(0)
                max_days = days_col.max()
                min_days = days_col.min()
                unique_days = days_col.nunique()
                
                # Check if we have meaningful range for binning
                if max_days > min_days and max_days > 0 and not pd.isna(max_days) and unique_days >= 3:
                    try:
                        engineered['Project_Phase'] = pd.cut(
                            days_col, 
                            bins=[min_days, min_days + (max_days-min_days)*0.33, 
                                  min_days + (max_days-min_days)*0.66, max_days], 
                            labels=[0, 1, 2],
                            duplicates='drop',
                            include_lowest=True
                        ).astype(float)
                    except (ValueError, TypeError):
                        # If binning still fails, try quantile-based binning
                        try:
                            engineered['Project_Phase'] = pd.qcut(
                                days_col, 
                                q=3, 
                                labels=[0, 1, 2],
                                duplicates='drop'
                            ).astype(float)
                        except (ValueError, TypeError):
                            # Fall back to simple rule-based assignment
                            median_days = days_col.median()
                            engineered['Project_Phase'] = np.where(
                                days_col <= median_days * 0.5, 0,
                                np.where(days_col <= median_days * 1.5, 1, 2)
                            ).astype(float)
                else:
                    # No meaningful range or insufficient unique values
                    if unique_days <= 1:
                        # All values are the same, assign to middle phase
                        engineered['Project_Phase'] = 1.0
                    elif unique_days == 2:
                        # Only two unique values, assign binary phases
                        engineered['Project_Phase'] = np.where(days_col <= days_col.median(), 0, 2).astype(float)
                    else:
                        # Assign default phase
                        engineered['Project_Phase'] = 1.0
            except Exception as e:
                # If any error occurs, assign default phase
                self.logger.warning(f"Error creating Project_Phase feature: {str(e)}")
                engineered['Project_Phase'] = 1.0
        else:
            # Column doesn't exist, assign default phase
            engineered['Project_Phase'] = 1.0
        
        # Contractor workload
        contractor_workload = df.groupby('Contractor Name')['Budget Man Hour'].transform('sum')
        engineered['Contractor_Workload'] = contractor_workload
        
        return engineered.fillna(0)
    
    def train_progress_prediction_model(self, target_column: str = 'Actual Percentage') -> Dict:
        """Train model to predict project progress"""
        data = self.data_loader.preprocess_data()
        X, feature_info = self.prepare_features(data)
        y = data[target_column].fillna(0)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Define models to try with optimized parameters
        models_to_try = {
            'random_forest': RandomForestRegressor(
                n_estimators=100, 
                random_state=42,
                min_samples_split=5,
                min_samples_leaf=2
            ),
            'gradient_boosting': GradientBoostingRegressor(
                random_state=42,
                n_estimators=50,
                max_depth=5
            ),
            'xgboost': xgb.XGBRegressor(
                random_state=42,
                n_estimators=50,
                max_depth=5,
                verbosity=0
            ),
            'lightgbm': lgb.LGBMRegressor(
                random_state=42,
                n_estimators=50,
                max_depth=5,
                force_row_wise=True,
                verbose=-1,
                min_child_samples=20,
                reg_alpha=0.1,
                reg_lambda=0.1
            )
        }
        
        best_model = None
        best_score = float('-inf')
        model_results = {}
        
        # Train and evaluate models
        for name, model in models_to_try.items():
            try:
                # Data validation for tree-based models
                if name in ['random_forest', 'gradient_boosting', 'xgboost', 'lightgbm']:
                    # Check for sufficient data variation
                    if len(X_train) < 20:
                        self.logger.warning(f"Insufficient training data for {name}: {len(X_train)} samples")
                        continue
                    
                    # Check target variation
                    if y_train.nunique() < 2:
                        self.logger.warning(f"Insufficient target variation for {name}: {y_train.nunique()} unique values")
                        continue
                    
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)
                else:
                    model.fit(X_train_scaled, y_train)
                    y_pred = model.predict(X_test_scaled)
                
                # Calculate metrics
                r2 = r2_score(y_test, y_pred)
                mae = mean_absolute_error(y_test, y_pred)
                rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                
                # Skip models with poor performance
                if r2 < -1.0:  # Worse than predicting mean
                    self.logger.warning(f"Poor performance for {name}: R² = {r2:.3f}, skipping")
                    continue
                
                model_results[name] = {
                    'r2_score': r2,
                    'mae': mae,
                    'rmse': rmse,
                    'model': model
                }
                
                if r2 > best_score:
                    best_score = r2
                    best_model = model
                
                self.logger.info(f"{name} - R²: {r2:.3f}, MAE: {mae:.3f}, RMSE: {rmse:.3f}")
                
            except Exception as e:
                self.logger.error(f"Error training {name}: {str(e)}")
                continue
        
        # Store best model
        model_key = f'progress_prediction_{target_column}'
        
        # If no model was successful, use a simple baseline
        if best_model is None:
            self.logger.warning("No models trained successfully, using baseline model")
            # Use a simple linear regression as fallback
            from sklearn.linear_model import LinearRegression
            best_model = LinearRegression()
            best_model.fit(X_train_scaled, y_train)
            y_pred_baseline = best_model.predict(X_test_scaled)
            best_score = r2_score(y_test, y_pred_baseline)
            self.logger.info(f"Baseline model - R²: {best_score:.3f}")
        
        self.models[model_key] = best_model
        self.scalers[model_key] = scaler
        
        # Feature importance
        if hasattr(best_model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'feature': feature_info['feature_names'],
                'importance': best_model.feature_importances_
            }).sort_values('importance', ascending=False)
            self.feature_importance[model_key] = importance_df
        
        return {
            'best_model': best_model,
            'best_score': best_score,
            'all_results': model_results,
            'feature_importance': self.feature_importance.get(model_key)
        }
    
    def train_completion_prediction_model(self) -> Dict:
        """Train model to predict activity completion dates"""
        data = self.data_loader.preprocess_data()
        
        # Filter to activities with completion data
        completed_activities = data[data['Actual Percentage'] == 100].copy()
        
        if len(completed_activities) < 10:
            self.logger.warning("Insufficient completed activities for training")
            return {}
        
        X, feature_info = self.prepare_features(completed_activities)
        
        # Create target: days to complete (simplified)
        if 'Days_Since_Start' in completed_activities.columns:
            y = completed_activities['Days_Since_Start']
        else:
            self.logger.error("Cannot create completion target without time data")
            return {}
        
        # Train model similar to progress prediction
        return self.train_progress_prediction_model('Days_Since_Start')
    
    def train_risk_classification_model(self) -> Dict:
        """Train model to classify project risks"""
        # Suppress sklearn warnings for this specific function
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', category=UserWarning)
            warnings.filterwarnings('ignore', message='.*UndefinedMetricWarning.*')
            warnings.filterwarnings('ignore', message='.*Precision and F-score are ill-defined.*')
            
            data = self.data_loader.preprocess_data()
            X, feature_info = self.prepare_features(data)
            
            # Create risk labels based on multiple factors with better distribution
            risk_score = (
                (data['Progress_Variance'] < -10).astype(int) * 2 +  # Schedule risk
                (data['MH_Efficiency'] > 1.2).astype(int) * 2 +      # Cost risk
                (data['Quality_Indicator'] < 0.8).astype(int) * 1    # Quality risk
            )
            
            # Ensure better class distribution with adjusted bins
            try:
                # Use more conservative binning to ensure sufficient samples per class
                risk_percentiles = np.percentile(risk_score, [33, 67])
                y = pd.cut(risk_score, 
                          bins=[-1, risk_percentiles[0], risk_percentiles[1], 100], 
                          labels=['Low', 'Medium', 'High'])
                
                # Check class distribution
                class_counts = y.value_counts()
                self.logger.info(f"Risk class distribution: {class_counts.to_dict()}")
                
                # If any class has very few samples (< 10), use binary classification
                if any(count < 10 for count in class_counts):
                    self.logger.warning("Some risk classes have very few samples, using binary classification")
                    # Use binary classification instead
                    y = (risk_score >= np.median(risk_score)).astype(int)
                    y = y.map({0: 'Low', 1: 'High'})
                    
            except Exception as e:
                self.logger.error(f"Error creating risk labels: {str(e)}")
                # Fallback to binary classification
                y = (risk_score >= np.median(risk_score)).astype(int)
                y = y.map({0: 'Low', 1: 'High'})
            
            # Remove any NaN values
            valid_indices = ~pd.isna(y)
            X = X[valid_indices]
            y = y[valid_indices]
            
            if len(y) < 20:  # Increased minimum samples
                self.logger.error("Insufficient data for risk classification (need at least 20 samples)")
                return {}
            
            # Check final class distribution
            final_class_counts = pd.Series(y).value_counts()
            if any(count < 5 for count in final_class_counts):
                self.logger.warning("Final class distribution has very small classes, this may cause sklearn warnings")
            
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.metrics import classification_report, confusion_matrix
            
            try:
                # Split data with stratification if possible
                unique_classes = pd.Series(y).unique()
                if len(unique_classes) > 1 and all(sum(pd.Series(y) == cls) >= 2 for cls in unique_classes):
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=0.2, random_state=42, stratify=y
                    )
                else:
                    X_train, X_test, y_train, y_test = train_test_split(
                        X, y, test_size=0.2, random_state=42
                    )
            except Exception as e:
                self.logger.warning(f"Stratified split failed: {str(e)}, using regular split")
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=0.2, random_state=42
                )
            
            # Train classifier - use None for class_weight if binary with small imbalance
            final_train_counts = pd.Series(y_train).value_counts()
            if len(final_train_counts) == 2 and min(final_train_counts) >= max(final_train_counts) * 0.3:
                # If binary and not severely imbalanced, don't use class_weight='balanced'
                class_weight_param = None
                self.logger.info("Using default class weights (not severely imbalanced)")
            else:
                # Use balanced weights for more imbalanced cases
                class_weight_param = 'balanced'
                self.logger.info("Using balanced class weights")
            
            model = RandomForestClassifier(
                n_estimators=50, 
                random_state=42,
                class_weight=class_weight_param,
                min_samples_split=max(5, len(y_train) // 20),  # Adaptive min_samples_split
                min_samples_leaf=max(2, len(y_train) // 50)    # Adaptive min_samples_leaf
            )
            
            # Train with warning suppression
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
            
            # Store model
            model_key = 'risk_classification'
            self.models[model_key] = model
            
            # Feature importance
            importance_df = pd.DataFrame({
                'feature': feature_info['feature_names'],
                'importance': model.feature_importances_
            }).sort_values('importance', ascending=False)
            self.feature_importance[model_key] = importance_df
            
            # Generate classification report with zero_division parameter
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    class_report = classification_report(y_test, y_pred, zero_division='warn')
            except Exception as e:
                self.logger.warning(f"Classification report generation failed: {str(e)}")
                class_report = "Classification report unavailable"
            
            # Generate class distribution safely
            try:
                if hasattr(y, 'value_counts'):
                    class_dist = y.value_counts().to_dict()
                else:
                    # Fallback for numpy arrays or other types
                    unique_vals, counts = np.unique(y, return_counts=True)
                    class_dist = dict(zip(unique_vals, counts))
            except Exception as e:
                self.logger.warning(f"Could not generate class distribution: {str(e)}")
                class_dist = {}
            
            return {
                'model': model,
                'classification_report': class_report,
                'feature_importance': importance_df,
                'class_distribution': class_dist
            }
    
    def predict_future_progress(self, days_ahead: int = 30) -> pd.DataFrame:
        """Predict project progress for future dates"""
        if 'progress_prediction_Actual Percentage' not in self.models:
            self.train_progress_prediction_model()
        
        model = self.models['progress_prediction_Actual Percentage']
        scaler = self.scalers['progress_prediction_Actual Percentage']
        
        data = self.data_loader.preprocess_data()
        
        # Create future scenarios
        future_predictions = []
        
        for days in range(1, days_ahead + 1):
            future_data = data.copy()
            
            # Simulate future date
            if 'Days_Since_Start' in future_data.columns:
                future_data['Days_Since_Start'] += days
            
            X_future, _ = self.prepare_features(future_data)
            
            # Make predictions
            if hasattr(model, 'predict'):
                predictions = model.predict(X_future)
            else:
                X_future_scaled = scaler.transform(X_future)
                predictions = model.predict(X_future_scaled)
            
            # Store results
            future_predictions.append({
                'days_ahead': days,
                'date': datetime.now() + timedelta(days=days),
                'predicted_progress': predictions.mean(),
                'min_progress': predictions.min(),
                'max_progress': predictions.max(),
                'std_progress': predictions.std()
            })
        
        return pd.DataFrame(future_predictions)
    
    def identify_risk_activities(self, threshold: float = 0.7) -> pd.DataFrame:
        """Identify activities at risk using ML model"""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            
            if 'risk_classification' not in self.models:
                self.train_risk_classification_model()
            
            model = self.models['risk_classification']
            data = self.data_loader.preprocess_data()
            X, _ = self.prepare_features(data)
            
            # Predict risk probabilities with warning suppression
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                risk_probs = model.predict_proba(X)
                risk_classes = model.classes_
            
            # Create results dataframe
            results = data[['Activity Description', 'Area Code', 'Contractor Name']].copy()
            
            # Add risk probabilities
            for i, risk_class in enumerate(risk_classes):
                results[f'Risk_{risk_class}'] = risk_probs[:, i]
            
            # Add overall risk score
            high_risk_idx = list(risk_classes).index('High') if 'High' in risk_classes else -1
            if high_risk_idx >= 0:
                results['Risk_Score'] = risk_probs[:, high_risk_idx]
            else:
                results['Risk_Score'] = 0
            
            # Filter high-risk activities
            high_risk = results[results['Risk_Score'] >= threshold].sort_values(
                'Risk_Score', ascending=False
            )
            
            return high_risk
    
    def save_models(self) -> str:
        """Save trained models to disk"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        model_dir = config.MODELS_DIR / f"models_{timestamp}"
        model_dir.mkdir(exist_ok=True)
        
        # Save models
        for name, model in self.models.items():
            model_path = model_dir / f"{name}.pkl"
            joblib.dump(model, model_path)
        
        # Save scalers
        for name, scaler in self.scalers.items():
            scaler_path = model_dir / f"{name}_scaler.pkl"
            joblib.dump(scaler, scaler_path)
        
        # Save encoders
        for name, encoder in self.encoders.items():
            encoder_path = model_dir / f"{name}_encoder.pkl"
            joblib.dump(encoder, encoder_path)
        
        # Save feature importance
        for name, importance in self.feature_importance.items():
            importance_path = model_dir / f"{name}_importance.csv"
            importance.to_csv(importance_path, index=False)
        
        self.logger.info(f"Models saved to {model_dir}")
        return str(model_dir)
    
    def load_models(self, model_dir: str) -> bool:
        """Load models from disk"""
        model_path = Path(model_dir)
        
        if not model_path.exists():
            self.logger.error(f"Model directory not found: {model_dir}")
            return False
        
        try:
            # Load models
            for model_file in model_path.glob("*.pkl"):
                if "scaler" in model_file.name:
                    name = model_file.name.replace("_scaler.pkl", "")
                    self.scalers[name] = joblib.load(model_file)
                elif "encoder" in model_file.name:
                    name = model_file.name.replace("_encoder.pkl", "")
                    self.encoders[name] = joblib.load(model_file)
                else:
                    name = model_file.name.replace(".pkl", "")
                    self.models[name] = joblib.load(model_file)
            
            # Load feature importance
            for importance_file in model_path.glob("*_importance.csv"):
                name = importance_file.name.replace("_importance.csv", "")
                self.feature_importance[name] = pd.read_csv(importance_file)
            
            self.logger.info(f"Models loaded from {model_dir}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error loading models: {str(e)}")
            return False
    
    def get_model_performance_summary(self) -> Dict:
        """Get summary of all model performances"""
        summary = {}
        
        for model_name, model in self.models.items():
            summary[model_name] = {
                'model_type': type(model).__name__,
                'feature_count': len(self.feature_importance.get(model_name, [])),
                'last_trained': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        
        return summary

# Utility functions for model evaluation and monitoring
def evaluate_model_drift(current_data: pd.DataFrame, reference_data: pd.DataFrame) -> Dict:
    """Evaluate if model performance has drifted"""
    from scipy.stats import ks_2samp
    
    drift_results = {}
    
    for column in current_data.columns:
        if column in reference_data.columns and pd.api.types.is_numeric_dtype(current_data[column]):
            statistic, p_value = ks_2samp(
                reference_data[column].dropna(),
                current_data[column].dropna()
            )
            
            drift_results[column] = {
                'ks_statistic': statistic,
                'p_value': p_value,
                'drift_detected': p_value < 0.05
            }
    
    return drift_results

def schedule_model_retraining() -> bool:
    """Check if models need retraining based on configuration"""
    # This would integrate with the automation system
    # For now, return True if it's been more than configured days
    return True  # Simplified for example