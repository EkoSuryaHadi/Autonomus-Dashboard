"""
G-Tracker Analysis Engine - Core analytics and KPI calculation module
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Union
import logging
from dataclasses import dataclass
from config import config
from data_loader import GTrackerDataLoader

@dataclass
class KPIResult:
    """Structure for KPI calculation results"""
    name: str
    value: float
    status: str  # 'excellent', 'good', 'warning', 'critical'
    trend: str   # 'improving', 'stable', 'declining'
    description: str
    timestamp: datetime

class GTrackerAnalysisEngine:
    """Core analysis engine for G-Tracker project data"""
    
    def __init__(self, data_loader: GTrackerDataLoader = None):
        self.data_loader = data_loader or GTrackerDataLoader()
        self.logger = self._setup_logging()
        self.data = None
        self.kpi_cache = {}
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for the analysis engine"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(config.LOGS_DIR / "analysis_engine.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def load_and_prepare_data(self) -> pd.DataFrame:
        """Load and prepare data for analysis"""
        self.data = self.data_loader.preprocess_data()
        self.logger.info("Data loaded and prepared for analysis")
        return self.data
    
    def calculate_all_kpis(self) -> Dict[str, KPIResult]:
        """Calculate all configured KPIs"""
        if self.data is None:
            self.load_and_prepare_data()
        
        kpis = {}
        
        for kpi_name in config.KPI_METRICS:
            try:
                kpi_result = self._calculate_kpi(kpi_name)
                kpis[kpi_name] = kpi_result
                self.logger.info(f"Calculated KPI: {kpi_name} = {kpi_result.value}")
            except Exception as e:
                self.logger.error(f"Error calculating KPI {kpi_name}: {str(e)}")
        
        self.kpi_cache = kpis
        return kpis
    
    def _calculate_kpi(self, kpi_name: str) -> KPIResult:
        """Calculate individual KPI based on name"""
        
        if kpi_name == "overall_progress":
            return self._kpi_overall_progress()
        elif kpi_name == "budget_utilization":
            return self._kpi_budget_utilization()
        elif kpi_name == "schedule_performance":
            return self._kpi_schedule_performance()
        elif kpi_name == "quality_index":
            return self._kpi_quality_index()
        elif kpi_name == "contractor_performance":
            return self._kpi_contractor_performance()
        elif kpi_name == "risk_score":
            return self._kpi_risk_score()
        else:
            raise ValueError(f"Unknown KPI: {kpi_name}")
    
    def _kpi_overall_progress(self) -> KPIResult:
        """Calculate overall project progress KPI"""
        avg_progress = self.data['Actual Percentage'].mean()
        planned_progress = self.data['Last Accum %'].mean()
        
        # Determine status based on progress vs plan
        variance = avg_progress - planned_progress
        if variance >= 5:
            status = 'excellent'
        elif variance >= 0:
            status = 'good'
        elif variance >= -5:
            status = 'warning'
        else:
            status = 'critical'
        
        # Determine trend (simplified - would use historical data in practice)
        trend = 'stable'  # Would calculate from time series data
        
        return KPIResult(
            name="Overall Progress",
            value=avg_progress,
            status=status,
            trend=trend,
            description=f"Average project completion: {avg_progress:.1f}% (vs planned {planned_progress:.1f}%)",
            timestamp=datetime.now()
        )
    
    def _kpi_budget_utilization(self) -> KPIResult:
        """Calculate budget utilization KPI"""
        total_budget_hours = self.data['Budget Man Hour'].sum()
        total_actual_hours = self.data['Actual Man Hour'].sum()
        
        if total_budget_hours > 0:
            utilization = (total_actual_hours / total_budget_hours) * 100
        else:
            utilization = 0
        
        # Status based on budget utilization
        if utilization <= 90:
            status = 'excellent'
        elif utilization <= 100:
            status = 'good'
        elif utilization <= 110:
            status = 'warning'
        else:
            status = 'critical'
        
        return KPIResult(
            name="Budget Utilization",
            value=utilization,
            status=status,
            trend='stable',
            description=f"Man-hour utilization: {utilization:.1f}% of budget",
            timestamp=datetime.now()
        )
    
    def _kpi_schedule_performance(self) -> KPIResult:
        """Calculate schedule performance index"""
        avg_schedule_perf = self.data['Schedule_Performance'].mean()
        
        # Convert to percentage and determine status
        perf_percentage = avg_schedule_perf * 100
        
        if perf_percentage >= 100:
            status = 'excellent'
        elif perf_percentage >= 95:
            status = 'good'
        elif perf_percentage >= 85:
            status = 'warning'
        else:
            status = 'critical'
        
        return KPIResult(
            name="Schedule Performance",
            value=perf_percentage,
            status=status,
            trend='stable',
            description=f"Schedule performance index: {perf_percentage:.1f}%",
            timestamp=datetime.now()
        )
    
    def _kpi_quality_index(self) -> KPIResult:
        """Calculate quality index based on variance and completion"""
        avg_quality = self.data['Quality_Indicator'].mean() * 100
        
        if avg_quality >= 90:
            status = 'excellent'
        elif avg_quality >= 80:
            status = 'good'
        elif avg_quality >= 70:
            status = 'warning'
        else:
            status = 'critical'
        
        return KPIResult(
            name="Quality Index",
            value=avg_quality,
            status=status,
            trend='stable',
            description=f"Quality index: {avg_quality:.1f}%",
            timestamp=datetime.now()
        )
    
    def _kpi_contractor_performance(self) -> KPIResult:
        """Calculate overall contractor performance"""
        contractor_scores = self.data.groupby('Contractor Name').agg({
            'Quality_Indicator': 'mean',
            'MH_Efficiency': 'mean',
            'Progress_Variance': lambda x: abs(x).mean()
        })
        
        # Calculate composite score
        contractor_scores['composite_score'] = (
            contractor_scores['Quality_Indicator'] * 0.4 +
            (2 - contractor_scores['MH_Efficiency']).clip(0, 1) * 0.3 +
            (1 - contractor_scores['Progress_Variance'] / 100).clip(0, 1) * 0.3
        ) * 100
        
        avg_performance = contractor_scores['composite_score'].mean()
        
        if avg_performance >= 85:
            status = 'excellent'
        elif avg_performance >= 75:
            status = 'good'
        elif avg_performance >= 65:
            status = 'warning'
        else:
            status = 'critical'
        
        return KPIResult(
            name="Contractor Performance",
            value=avg_performance,
            status=status,
            trend='stable',
            description=f"Average contractor performance: {avg_performance:.1f}%",
            timestamp=datetime.now()
        )
    
    def _kpi_risk_score(self) -> KPIResult:
        """Calculate project risk score"""
        # Risk factors
        critical_delays = (self.data['Is_Critical'] == 1) & (self.data['Progress_Variance'] < -5)
        budget_overruns = self.data['MH_Efficiency'] > 1.2
        quality_issues = self.data['Quality_Indicator'] < 0.8
        
        # Calculate risk components
        delay_risk = critical_delays.sum() / len(self.data) * 100
        cost_risk = budget_overruns.sum() / len(self.data) * 100
        quality_risk = quality_issues.sum() / len(self.data) * 100
        
        # Composite risk score (lower is better)
        risk_score = (delay_risk * 0.4 + cost_risk * 0.3 + quality_risk * 0.3)
        
        if risk_score <= 10:
            status = 'excellent'
        elif risk_score <= 20:
            status = 'good'
        elif risk_score <= 35:
            status = 'warning'
        else:
            status = 'critical'
        
        return KPIResult(
            name="Risk Score",
            value=risk_score,
            status=status,
            trend='stable',
            description=f"Project risk level: {risk_score:.1f}% (lower is better)",
            timestamp=datetime.now()
        )
    
    def identify_bottlenecks(self) -> List[Dict]:
        """Identify project bottlenecks and issues"""
        if self.data is None:
            self.load_and_prepare_data()
        
        bottlenecks = []
        
        # Activity-based bottlenecks
        activity_issues = self.data[
            (self.data['Progress_Variance'] < -10) |
            (self.data['MH_Efficiency'] > 1.3) |
            (self.data['Quality_Indicator'] < 0.7)
        ]
        
        for _, row in activity_issues.iterrows():
            severity = 'high' if row['Is_Critical'] else 'medium'
            
            issue_type = []
            if row['Progress_Variance'] < -10:
                issue_type.append('schedule_delay')
            if row['MH_Efficiency'] > 1.3:
                issue_type.append('cost_overrun')
            if row['Quality_Indicator'] < 0.7:
                issue_type.append('quality_issue')
            
            bottlenecks.append({
                'activity': row['Activity Description'],
                'area': row['Area Code'],
                'contractor': row['Contractor Name'],
                'severity': severity,
                'issues': issue_type,
                'progress_variance': row['Progress_Variance'],
                'efficiency': row['MH_Efficiency'],
                'quality': row['Quality_Indicator']
            })
        
        return sorted(bottlenecks, key=lambda x: x['severity'], reverse=True)
    
    def generate_recommendations(self) -> List[Dict]:
        """Generate actionable recommendations based on analysis"""
        if self.data is None:
            self.load_and_prepare_data()
        
        recommendations = []
        kpis = self.calculate_all_kpis()
        bottlenecks = self.identify_bottlenecks()
        
        # KPI-based recommendations
        for kpi_name, kpi in kpis.items():
            if kpi.status in ['warning', 'critical']:
                rec = self._generate_kpi_recommendation(kpi_name, kpi)
                if rec:
                    recommendations.append(rec)
        
        # Bottleneck-based recommendations
        for bottleneck in bottlenecks[:5]:  # Top 5 bottlenecks
            rec = self._generate_bottleneck_recommendation(bottleneck)
            if rec:
                recommendations.append(rec)
        
        return recommendations
    
    def _generate_kpi_recommendation(self, kpi_name: str, kpi: KPIResult) -> Optional[Dict]:
        """Generate recommendation based on KPI status"""
        
        recommendations_map = {
            'overall_progress': {
                'warning': "Monitor project progress closely and identify causes of delays",
                'critical': "Immediate intervention required - reassess timeline and resources"
            },
            'budget_utilization': {
                'warning': "Review resource allocation and optimize man-hour utilization",
                'critical': "Budget overrun detected - implement cost control measures"
            },
            'schedule_performance': {
                'warning': "Schedule slippage detected - accelerate critical activities",
                'critical': "Major schedule delays - consider project rescoping"
            },
            'quality_index': {
                'warning': "Quality concerns identified - increase QC oversight",
                'critical': "Significant quality issues - halt work until resolved"
            },
            'contractor_performance': {
                'warning': "Some contractors underperforming - provide additional support",
                'critical': "Poor contractor performance - consider replacement"
            },
            'risk_score': {
                'warning': "Elevated project risk - implement mitigation strategies",
                'critical': "High project risk - immediate risk management required"
            }
        }
        
        if kpi_name in recommendations_map and kpi.status in recommendations_map[kpi_name]:
            return {
                'type': 'kpi_based',
                'priority': 'high' if kpi.status == 'critical' else 'medium',
                'category': kpi_name,
                'description': recommendations_map[kpi_name][kpi.status],
                'value': kpi.value,
                'status': kpi.status
            }
        
        return None
    
    def _generate_bottleneck_recommendation(self, bottleneck: Dict) -> Dict:
        """Generate recommendation based on bottleneck analysis"""
        
        actions = []
        if 'schedule_delay' in bottleneck['issues']:
            actions.append("Expedite resource allocation")
        if 'cost_overrun' in bottleneck['issues']:
            actions.append("Review work methods and efficiency")
        if 'quality_issue' in bottleneck['issues']:
            actions.append("Implement additional quality controls")
        
        return {
            'type': 'bottleneck_based',
            'priority': bottleneck['severity'],
            'category': 'operational',
            'description': f"Address issues in {bottleneck['activity']} - {', '.join(actions)}",
            'area': bottleneck['area'],
            'contractor': bottleneck['contractor'],
            'issues': bottleneck['issues']
        }
    
    def get_performance_trends(self, days: int = 30) -> Dict:
        """Analyze performance trends over specified period"""
        if self.data is None:
            self.load_and_prepare_data()
        
        if 'Doc Date' not in self.data.columns:
            return {}
        
        # Filter recent data
        cutoff_date = self.data['Doc Date'].max() - timedelta(days=days)
        recent_data = self.data[self.data['Doc Date'] >= cutoff_date]
        
        if len(recent_data) == 0:
            return {}
        
        # Calculate trends
        trends = {
            'progress_trend': recent_data.groupby('Doc Date')['Actual Percentage'].mean().to_dict(),
            'efficiency_trend': recent_data.groupby('Doc Date')['MH_Efficiency'].mean().to_dict(),
            'quality_trend': recent_data.groupby('Doc Date')['Quality_Indicator'].mean().to_dict(),
            'variance_trend': recent_data.groupby('Doc Date')['Progress_Variance'].mean().to_dict()
        }
        
        return trends
    
    def export_analysis_report(self, format: str = 'excel') -> str:
        """Export comprehensive analysis report"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Gather all analysis data
        kpis = self.calculate_all_kpis()
        bottlenecks = self.identify_bottlenecks()
        recommendations = self.generate_recommendations()
        trends = self.get_performance_trends()
        
        if format.lower() == 'excel':
            output_path = config.REPORTS_DIR / f"gtracker_analysis_{timestamp}.xlsx"
            
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # KPIs sheet
                kpi_df = pd.DataFrame([
                    {
                        'KPI': kpi.name,
                        'Value': kpi.value,
                        'Status': kpi.status,
                        'Description': kpi.description,
                        'Timestamp': kpi.timestamp
                    }
                    for kpi in kpis.values()
                ])
                kpi_df.to_excel(writer, sheet_name='KPIs', index=False)
                
                # Bottlenecks sheet
                if bottlenecks:
                    bottleneck_df = pd.DataFrame(bottlenecks)
                    bottleneck_df.to_excel(writer, sheet_name='Bottlenecks', index=False)
                
                # Recommendations sheet
                if recommendations:
                    rec_df = pd.DataFrame(recommendations)
                    rec_df.to_excel(writer, sheet_name='Recommendations', index=False)
        
        self.logger.info(f"Analysis report exported to {output_path}")
        return str(output_path)