"""
G-Tracker Data Loading and Preprocessing Module
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging
from pathlib import Path
from config import config

class GTrackerDataLoader:
    """Handles loading and preprocessing of G-Tracker project data"""
    
    def __init__(self, file_path: str = None):
        self.file_path = file_path or config.DATA_FILE
        self.logger = self._setup_logging()
        self.raw_data = None
        self.processed_data = None
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the data loader"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(config.LOGS_DIR / "data_loader.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def load_data(self) -> pd.DataFrame:
        """Load raw data from CSV file"""
        try:
            self.logger.info(f"Loading data from {self.file_path}")
            self.raw_data = pd.read_csv(self.file_path)
            self.logger.info(f"Loaded {len(self.raw_data)} records")
            return self.raw_data
        except Exception as e:
            self.logger.error(f"Error loading data: {str(e)}")
            raise
    
    def preprocess_data(self) -> pd.DataFrame:
        """Preprocess and clean the data"""
        if self.raw_data is None:
            self.load_data()
        
        df = self.raw_data.copy()
        
        # Clean column names
        df.columns = df.columns.str.strip()
        
        # Convert date columns
        date_columns = ['Work Package Doc Date', 'Doc Date']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # Convert numeric columns
        numeric_columns = [
            'Budget Quantity', 'Man Hour Rate', 'Unit Rate', 'Budget Man Hour',
            'Last Accum %', 'Last Accum MH', 'Actual Percentage', 
            'Actual Quantity', 'Actual Man Hour'
        ]
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Calculate derived metrics
        df = self._calculate_derived_metrics(df)
        
        # Handle missing values
        df = self._handle_missing_values(df)
        
        # Add temporal features
        df = self._add_temporal_features(df)
        
        self.processed_data = df
        self.logger.info("Data preprocessing completed")
        
        return df
    
    def _calculate_derived_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate key performance metrics"""
        
        # Progress variance (Actual vs Last Accumulated)
        df['Progress_Variance'] = df['Actual Percentage'] - df['Last Accum %']
        
        # Man hour efficiency
        df['MH_Efficiency'] = np.where(
            df['Budget Man Hour'] > 0,
            df['Actual Man Hour'] / df['Budget Man Hour'],
            1.0
        )
        
        # Cost variance
        df['Cost_Variance'] = np.where(
            df['Budget Quantity'] > 0,
            (df['Actual Quantity'] * df['Unit Rate']) - (df['Budget Quantity'] * df['Unit Rate']),
            0
        )
        
        # Schedule performance indicator
        df['Schedule_Performance'] = np.where(
            df['Actual Percentage'] > 0,
            df['Actual Percentage'] / np.maximum(df['Last Accum %'], 1),
            0
        )
        
        # Activity criticality score
        critical_activities = config.CRITICAL_ACTIVITIES
        df['Is_Critical'] = df['Activity Description'].isin(critical_activities).astype(int)
        
        # Quality indicator based on completion percentage and variance
        df['Quality_Indicator'] = np.where(
            abs(df['Progress_Variance']) <= 5,  # Within 5% variance
            1.0,
            np.maximum(0.5, 1 - abs(df['Progress_Variance']) / 100)
        )
        
        return df
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values appropriately"""
        
        # Fill missing percentages with 0
        percentage_cols = ['Last Accum %', 'Actual Percentage']
        for col in percentage_cols:
            if col in df.columns:
                df[col] = df[col].fillna(0)
        
        # Fill missing quantities with 0
        quantity_cols = ['Budget Quantity', 'Actual Quantity']
        for col in quantity_cols:
            if col in df.columns:
                df[col] = df[col].fillna(0)
        
        # Forward fill categorical variables within groups
        categorical_cols = ['Project Name', 'Contractor Name', 'Area Code']
        for col in categorical_cols:
            if col in df.columns:
                df[col] = df[col].fillna(method='ffill')
        
        return df
    
    def _add_temporal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add time-based features for analysis"""
        
        if 'Doc Date' in df.columns:
            # Extract temporal components
            df['Year'] = df['Doc Date'].dt.year
            df['Month'] = df['Doc Date'].dt.month
            df['Quarter'] = df['Doc Date'].dt.quarter
            df['Week'] = df['Doc Date'].dt.isocalendar().week
            df['Day_of_Week'] = df['Doc Date'].dt.dayofweek
            
            # Calculate days since project start
            project_start = df['Doc Date'].min()
            df['Days_Since_Start'] = (df['Doc Date'] - project_start).dt.days
            
            # Calculate days to project end (estimated)
            project_end = df['Doc Date'].max() + timedelta(days=365)  # Assume 1 year project
            df['Days_To_End'] = (project_end - df['Doc Date']).dt.days
        
        return df
    
    def get_summary_statistics(self) -> Dict:
        """Generate summary statistics for the dataset"""
        if self.processed_data is None:
            self.preprocess_data()
        
        df = self.processed_data
        
        summary = {
            'total_records': len(df),
            'unique_projects': df['Project Name'].nunique(),
            'unique_contractors': df['Contractor Name'].nunique(),
            'unique_activities': df['Activity Description'].nunique(),
            'date_range': {
                'start': df['Doc Date'].min().strftime('%Y-%m-%d') if 'Doc Date' in df.columns else None,
                'end': df['Doc Date'].max().strftime('%Y-%m-%d') if 'Doc Date' in df.columns else None
            },
            'overall_progress': {
                'avg_actual_percentage': df['Actual Percentage'].mean(),
                'avg_planned_percentage': df['Last Accum %'].mean(),
                'total_budget_hours': df['Budget Man Hour'].sum(),
                'total_actual_hours': df['Actual Man Hour'].sum()
            },
            'performance_metrics': {
                'avg_progress_variance': df['Progress_Variance'].mean(),
                'avg_mh_efficiency': df['MH_Efficiency'].mean(),
                'avg_quality_indicator': df['Quality_Indicator'].mean(),
                'critical_activities_count': df['Is_Critical'].sum()
            }
        }
        
        return summary
    
    def export_processed_data(self, format: str = 'csv') -> str:
        """Export processed data to file"""
        if self.processed_data is None:
            self.preprocess_data()
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        if format.lower() == 'csv':
            output_path = config.DATA_DIR / f"processed_gtracker_{timestamp}.csv"
            self.processed_data.to_csv(output_path, index=False)
        elif format.lower() == 'excel':
            output_path = config.DATA_DIR / f"processed_gtracker_{timestamp}.xlsx"
            self.processed_data.to_excel(output_path, index=False)
        else:
            raise ValueError("Supported formats: 'csv', 'excel'")
        
        self.logger.info(f"Processed data exported to {output_path}")
        return str(output_path)

# Helper functions for common data operations
def get_contractor_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze contractor performance metrics"""
    contractor_stats = df.groupby('Contractor Name').agg({
        'Actual Percentage': 'mean',
        'Progress_Variance': 'mean',
        'MH_Efficiency': 'mean',
        'Quality_Indicator': 'mean',
        'Budget Man Hour': 'sum',
        'Actual Man Hour': 'sum'
    }).round(2)
    
    contractor_stats['Performance_Score'] = (
        contractor_stats['Quality_Indicator'] * 0.4 +
        (2 - contractor_stats['MH_Efficiency']).clip(0, 1) * 0.3 +
        (1 - abs(contractor_stats['Progress_Variance']) / 100).clip(0, 1) * 0.3
    )
    
    return contractor_stats.sort_values('Performance_Score', ascending=False)

def get_activity_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Analyze activity performance and bottlenecks"""
    activity_stats = df.groupby('Activity Description').agg({
        'Actual Percentage': ['mean', 'std', 'count'],
        'Progress_Variance': 'mean',
        'MH_Efficiency': 'mean',
        'Is_Critical': 'first'
    }).round(2)
    
    # Flatten column names
    activity_stats.columns = ['_'.join(col).strip() for col in activity_stats.columns]
    
    # Identify bottlenecks
    activity_stats['Is_Bottleneck'] = (
        (activity_stats['Progress_Variance_mean'] < -10) |
        (activity_stats['MH_Efficiency_mean'] > 1.2)
    ).astype(int)
    
    return activity_stats

def get_project_timeline(df: pd.DataFrame) -> pd.DataFrame:
    """Generate project timeline analysis"""
    if 'Doc Date' not in df.columns:
        return pd.DataFrame()
    
    timeline = df.groupby(['Doc Date', 'Area Code']).agg({
        'Actual Percentage': 'mean',
        'Budget Man Hour': 'sum',
        'Actual Man Hour': 'sum',
        'Progress_Variance': 'mean'
    }).reset_index()
    
    return timeline.sort_values('Doc Date')