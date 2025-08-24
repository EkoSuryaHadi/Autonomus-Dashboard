"""
G-Tracker Autonomous Monitoring and Alerting System
"""
import asyncio
import logging
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, asdict
from pathlib import Path
import schedule
import time
import threading

# Handle email imports with fallback
try:
    import smtplib
    from email.mime.text import MimeText
    from email.mime.multipart import MimeMultipart
    EMAIL_AVAILABLE = True
except ImportError:
    print("Warning: Email functionality not available - notifications will be logged only")
    EMAIL_AVAILABLE = False
    MimeText = None
    MimeMultipart = None
    smtplib = None

from config import config
from data_loader import GTrackerDataLoader
from analysis_engine import GTrackerAnalysisEngine, KPIResult
from ml_models import MLModelManager

@dataclass
class Alert:
    """Alert data structure"""
    id: str
    timestamp: datetime
    severity: str  # 'low', 'medium', 'high', 'critical'
    category: str
    title: str
    description: str
    data: Dict
    resolved: bool = False
    acknowledged: bool = False
    
    def to_dict(self) -> Dict:
        """Convert alert to dictionary"""
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        return result

class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self):
        self.alerts: List[Alert] = []
        self.alert_handlers: List[Callable] = []
        self.logger = self._setup_logging()
        self.alert_history_file = config.LOGS_DIR / "alert_history.json"
        
        # Load existing alerts
        self._load_alert_history()
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for alert manager"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(config.LOGS_DIR / "alert_manager.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def add_alert(self, alert: Alert):
        """Add new alert"""
        self.alerts.append(alert)
        self.logger.info(f"New alert: {alert.severity} - {alert.title}")
        
        # Trigger alert handlers
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception as e:
                self.logger.error(f"Alert handler error: {str(e)}")
        
        # Save to history
        self._save_alert_history()
    
    def register_handler(self, handler: Callable):
        """Register alert handler"""
        self.alert_handlers.append(handler)
    
    def get_active_alerts(self, severity: str = None) -> List[Alert]:
        """Get active (unresolved) alerts"""
        active = [alert for alert in self.alerts if not alert.resolved]
        
        if severity:
            active = [alert for alert in active if alert.severity == severity]
        
        return sorted(active, key=lambda x: x.timestamp, reverse=True)
    
    def resolve_alert(self, alert_id: str):
        """Mark alert as resolved"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.resolved = True
                self.logger.info(f"Alert resolved: {alert_id}")
                break
    
    def acknowledge_alert(self, alert_id: str):
        """Mark alert as acknowledged"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                self.logger.info(f"Alert acknowledged: {alert_id}")
                break
    
    def _load_alert_history(self):
        """Load alert history from file"""
        if self.alert_history_file.exists():
            try:
                with open(self.alert_history_file, 'r') as f:
                    alert_data = json.load(f)
                
                for alert_dict in alert_data:
                    alert_dict['timestamp'] = datetime.fromisoformat(alert_dict['timestamp'])
                    alert = Alert(**alert_dict)
                    self.alerts.append(alert)
                
                self.logger.info(f"Loaded {len(self.alerts)} alerts from history")
            except Exception as e:
                self.logger.error(f"Error loading alert history: {str(e)}")
    
    def _save_alert_history(self):
        """Save alert history to file"""
        try:
            alert_data = [alert.to_dict() for alert in self.alerts]
            with open(self.alert_history_file, 'w') as f:
                json.dump(alert_data, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving alert history: {str(e)}")

class EmailNotifier:
    """Email notification handler"""
    
    def __init__(self, smtp_server: str = None, smtp_port: int = 587, 
                 username: str = None, password: str = None):
        self.smtp_server = smtp_server or "smtp.gmail.com"
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.logger = logging.getLogger(__name__)
    
    def send_alert_email(self, alert: Alert, recipients: List[str]):
        """Send alert email"""
        if not EMAIL_AVAILABLE:
            self.logger.warning("Email functionality not available - alert logged instead")
            self.logger.info(f"EMAIL ALERT: {alert.severity.upper()} - {alert.title}: {alert.description}")
            return
            
        if not self.username or not self.password:
            self.logger.warning("Email credentials not configured")
            return
        
        try:
            # Create message
            msg = MimeMultipart()
            msg['From'] = self.username
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = f"[G-Tracker Alert] {alert.severity.upper()}: {alert.title}"
            
            # Email body
            body = f"""
            G-Tracker Alert Notification
            
            Severity: {alert.severity.upper()}
            Category: {alert.category}
            Time: {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
            
            Description:
            {alert.description}
            
            Additional Data:
            {json.dumps(alert.data, indent=2)}
            
            This is an automated message from the G-Tracker monitoring system.
            """
            
            msg.attach(MimeText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            self.logger.info(f"Alert email sent: {alert.id}")
            
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}")

class SlackNotifier:
    """Slack notification handler"""
    
    def __init__(self, webhook_url: str = None):
        self.webhook_url = webhook_url
        self.logger = logging.getLogger(__name__)
    
    def send_alert_slack(self, alert: Alert):
        """Send alert to Slack"""
        if not self.webhook_url:
            self.logger.warning("Slack webhook not configured - alert logged instead")
            self.logger.info(f"SLACK ALERT: {alert.severity.upper()} - {alert.title}: {alert.description}")
            return
        
        try:
            # Try to import requests, fallback to logging if not available
            try:
                import requests
            except ImportError:
                self.logger.warning("Requests library not available - alert logged instead")
                self.logger.info(f"SLACK ALERT: {alert.severity.upper()} - {alert.title}: {alert.description}")
                return
            
            # Color based on severity
            color_map = {
                'low': '#36a64f',      # green
                'medium': '#ff9500',   # orange
                'high': '#ff4500',     # red-orange
                'critical': '#ff0000'  # red
            }
            
            payload = {
                "attachments": [
                    {
                        "color": color_map.get(alert.severity, '#cccccc'),
                        "title": f"G-Tracker Alert: {alert.title}",
                        "text": alert.description,
                        "fields": [
                            {
                                "title": "Severity",
                                "value": alert.severity.upper(),
                                "short": True
                            },
                            {
                                "title": "Category",
                                "value": alert.category,
                                "short": True
                            },
                            {
                                "title": "Time",
                                "value": alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                                "short": True
                            }
                        ],
                        "footer": "G-Tracker Monitoring System",
                        "ts": int(alert.timestamp.timestamp())
                    }
                ]
            }
            
            response = requests.post(self.webhook_url, json=payload)
            response.raise_for_status()
            
            self.logger.info(f"Alert sent to Slack: {alert.id}")
            
        except Exception as e:
            self.logger.error(f"Error sending Slack notification: {str(e)}")

class AutomousMonitor:
    """Main autonomous monitoring system"""
    
    def __init__(self):
        self.data_loader = GTrackerDataLoader()
        self.analysis_engine = GTrackerAnalysisEngine(self.data_loader)
        self.ml_manager = MLModelManager(self.data_loader)
        self.alert_manager = AlertManager()
        
        self.logger = self._setup_logging()
        self.running = False
        self.monitor_thread = None
        
        # Setup notifiers
        self.email_notifier = EmailNotifier()
        self.slack_notifier = SlackNotifier()
        
        # Register alert handlers
        self._setup_alert_handlers()
        
        # Last check time
        self.last_check = None
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for autonomous monitor"""
        logger = logging.getLogger(__name__)
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.FileHandler(config.LOGS_DIR / "autonomous_monitor.log")
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _setup_alert_handlers(self):
        """Setup alert notification handlers"""
        
        def email_handler(alert: Alert):
            """Send email for critical alerts"""
            if alert.severity in ['high', 'critical'] and config.EMAIL_NOTIFICATIONS:
                recipients = ["project.manager@example.com"]  # Configure as needed
                self.email_notifier.send_alert_email(alert, recipients)
        
        def slack_handler(alert: Alert):
            """Send Slack notification"""
            if config.SLACK_NOTIFICATIONS:
                self.slack_notifier.send_alert_slack(alert)
        
        self.alert_manager.register_handler(email_handler)
        self.alert_manager.register_handler(slack_handler)
    
    def check_kpi_thresholds(self) -> List[Alert]:
        """Check KPIs against configured thresholds"""
        alerts = []
        
        try:
            kpis = self.analysis_engine.calculate_all_kpis()
            
            for kpi_name, kpi in kpis.items():
                if kpi.status in ['warning', 'critical']:
                    severity = 'high' if kpi.status == 'critical' else 'medium'
                    
                    alert = Alert(
                        id=f"kpi_{kpi_name}_{int(datetime.now().timestamp())}",
                        timestamp=datetime.now(),
                        severity=severity,
                        category='kpi',
                        title=f"KPI Alert: {kpi.name}",
                        description=f"{kpi.description} (Status: {kpi.status})",
                        data={'kpi_name': kpi_name, 'value': kpi.value, 'status': kpi.status}
                    )
                    alerts.append(alert)
        
        except Exception as e:
            self.logger.error(f"Error checking KPI thresholds: {str(e)}")
        
        return alerts
    
    def check_progress_anomalies(self) -> List[Alert]:
        """Check for progress anomalies"""
        alerts = []
        
        try:
            data = self.analysis_engine.load_and_prepare_data()
            
            # Check for large negative progress variance
            critical_delays = data[
                (data['Progress_Variance'] < -config.ALERT_THRESHOLDS['progress_variance']) &
                (data['Is_Critical'] == 1)
            ]
            
            for _, row in critical_delays.iterrows():
                alert = Alert(
                    id=f"delay_{row['Activity Code']}_{int(datetime.now().timestamp())}",
                    timestamp=datetime.now(),
                    severity='high',
                    category='schedule',
                    title=f"Critical Activity Delayed: {row['Activity Description']}",
                    description=f"Activity in {row['Area Code']} is {abs(row['Progress_Variance']):.1f}% behind schedule",
                    data={
                        'activity': row['Activity Description'],
                        'area': row['Area Code'],
                        'contractor': row['Contractor Name'],
                        'variance': row['Progress_Variance']
                    }
                )
                alerts.append(alert)
        
        except Exception as e:
            self.logger.error(f"Error checking progress anomalies: {str(e)}")
        
        return alerts
    
    def check_cost_overruns(self) -> List[Alert]:
        """Check for cost overruns"""
        alerts = []
        
        try:
            data = self.analysis_engine.load_and_prepare_data()
            
            # Check for efficiency issues (cost overruns)
            cost_issues = data[data['MH_Efficiency'] > (1 + config.ALERT_THRESHOLDS['cost_overrun']/100)]
            
            for _, row in cost_issues.iterrows():
                overrun_pct = (row['MH_Efficiency'] - 1) * 100
                
                alert = Alert(
                    id=f"cost_{row['Activity Code']}_{int(datetime.now().timestamp())}",
                    timestamp=datetime.now(),
                    severity='medium' if overrun_pct < 20 else 'high',
                    category='cost',
                    title=f"Cost Overrun: {row['Activity Description']}",
                    description=f"Activity efficiency is {overrun_pct:.1f}% over budget",
                    data={
                        'activity': row['Activity Description'],
                        'area': row['Area Code'],
                        'contractor': row['Contractor Name'],
                        'efficiency': row['MH_Efficiency'],
                        'overrun_pct': overrun_pct
                    }
                )
                alerts.append(alert)
        
        except Exception as e:
            self.logger.error(f"Error checking cost overruns: {str(e)}")
        
        return alerts
    
    def check_quality_issues(self) -> List[Alert]:
        """Check for quality issues"""
        alerts = []
        
        try:
            data = self.analysis_engine.load_and_prepare_data()
            
            # Check for low quality indicators
            quality_issues = data[data['Quality_Indicator'] < config.ALERT_THRESHOLDS['quality_score']]
            
            for _, row in quality_issues.iterrows():
                alert = Alert(
                    id=f"quality_{row['Activity Code']}_{int(datetime.now().timestamp())}",
                    timestamp=datetime.now(),
                    severity='medium' if row['Quality_Indicator'] > 0.7 else 'high',
                    category='quality',
                    title=f"Quality Issue: {row['Activity Description']}",
                    description=f"Quality indicator is {row['Quality_Indicator']:.2f} (below threshold)",
                    data={
                        'activity': row['Activity Description'],
                        'area': row['Area Code'],
                        'contractor': row['Contractor Name'],
                        'quality_score': row['Quality_Indicator']
                    }
                )
                alerts.append(alert)
        
        except Exception as e:
            self.logger.error(f"Error checking quality issues: {str(e)}")
        
        return alerts
    
    def check_ml_predictions(self) -> List[Alert]:
        """Check ML model predictions for risks"""
        alerts = []
        
        try:
            # Check if risk model exists
            if 'risk_classification' not in self.ml_manager.models:
                self.ml_manager.train_risk_classification_model()
            
            # Get high-risk activities
            risk_activities = self.ml_manager.identify_risk_activities(threshold=0.8)
            
            for _, row in risk_activities.head(5).iterrows():  # Top 5 risks
                alert = Alert(
                    id=f"ml_risk_{row['Activity Description'][:10]}_{int(datetime.now().timestamp())}",
                    timestamp=datetime.now(),
                    severity='high',
                    category='prediction',
                    title=f"High Risk Predicted: {row['Activity Description']}",
                    description=f"ML model predicts {row['Risk_Score']:.1%} risk for this activity",
                    data={
                        'activity': row['Activity Description'],
                        'area': row['Area Code'],
                        'contractor': row['Contractor Name'],
                        'risk_score': row['Risk_Score']
                    }
                )
                alerts.append(alert)
        
        except Exception as e:
            self.logger.error(f"Error checking ML predictions: {str(e)}")
        
        return alerts
    
    def run_monitoring_cycle(self):
        """Run one complete monitoring cycle"""
        self.logger.info("Starting monitoring cycle")
        
        all_alerts = []
        
        # Run all checks
        checks = [
            self.check_kpi_thresholds,
            self.check_progress_anomalies,
            self.check_cost_overruns,
            self.check_quality_issues,
            self.check_ml_predictions
        ]
        
        for check in checks:
            try:
                alerts = check()
                all_alerts.extend(alerts)
            except Exception as e:
                self.logger.error(f"Error in check {check.__name__}: {str(e)}")
        
        # Process new alerts
        for alert in all_alerts:
            # Check if similar alert already exists (avoid duplicates)
            existing = [a for a in self.alert_manager.get_active_alerts() 
                      if a.category == alert.category and a.data.get('activity') == alert.data.get('activity')]
            
            if not existing:
                self.alert_manager.add_alert(alert)
        
        self.last_check = datetime.now()
        self.logger.info(f"Monitoring cycle completed. Found {len(all_alerts)} new alerts")
    
    def start_monitoring(self):
        """Start autonomous monitoring"""
        if self.running:
            self.logger.warning("Monitoring already running")
            return
        
        self.running = True
        self.logger.info("Starting autonomous monitoring")
        
        # Schedule monitoring cycles
        schedule.every(config.UPDATE_INTERVAL_MINUTES).minutes.do(self.run_monitoring_cycle)
        
        # Run monitoring in separate thread
        def monitor_loop():
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        self.monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitor_thread.start()
        
        # Run initial check
        self.run_monitoring_cycle()
    
    def stop_monitoring(self):
        """Stop autonomous monitoring"""
        self.running = False
        self.logger.info("Stopping autonomous monitoring")
        
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        active_alerts = self.alert_manager.get_active_alerts()
        
        return {
            'monitoring_active': self.running,
            'last_check': self.last_check.isoformat() if self.last_check else None,
            'active_alerts_count': len(active_alerts),
            'critical_alerts': len([a for a in active_alerts if a.severity == 'critical']),
            'high_alerts': len([a for a in active_alerts if a.severity == 'high']),
            'medium_alerts': len([a for a in active_alerts if a.severity == 'medium']),
            'total_alerts': len(self.alert_manager.alerts)
        }

# CLI interface for the monitoring system
def main():
    """Main CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description="G-Tracker Autonomous Monitoring System")
    parser.add_argument('--start', action='store_true', help='Start monitoring')
    parser.add_argument('--stop', action='store_true', help='Stop monitoring')
    parser.add_argument('--status', action='store_true', help='Show system status')
    parser.add_argument('--check', action='store_true', help='Run single monitoring cycle')
    
    args = parser.parse_args()
    
    monitor = AutomousMonitor()
    
    if args.start:
        print("Starting autonomous monitoring...")
        monitor.start_monitoring()
        print("Monitoring started. Press Ctrl+C to stop.")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping monitoring...")
            monitor.stop_monitoring()
    
    elif args.check:
        print("Running monitoring cycle...")
        monitor.run_monitoring_cycle()
        print("Monitoring cycle completed.")
    
    elif args.status:
        status = monitor.get_system_status()
        print("System Status:")
        for key, value in status.items():
            print(f"  {key}: {value}")
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()