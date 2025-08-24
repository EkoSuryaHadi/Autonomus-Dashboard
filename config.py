"""
G-Tracker Autonomous System Configuration
"""
import os
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class SystemConfig:
    """Central configuration for the G-Tracker autonomous system"""
    
    # File paths
    DATA_FILE: str = "G-Tracker.csv"
    BASE_DIR: Path = Path(__file__).parent
    DATA_DIR: Path = BASE_DIR / "data"
    MODELS_DIR: Path = BASE_DIR / "models"
    REPORTS_DIR: Path = BASE_DIR / "reports"
    LOGS_DIR: Path = BASE_DIR / "logs"
    
    # Database settings
    DATABASE_URL: str = "sqlite:///gtracker.db"
    REDIS_URL: str = "redis://localhost:6379"
    
    # Dashboard settings
    DASHBOARD_HOST: str = "localhost"
    DASHBOARD_PORT: int = 8050
    API_HOST: str = "localhost"
    API_PORT: int = 8000
    
    # Monitoring settings
    UPDATE_INTERVAL_MINUTES: int = 60
    ALERT_THRESHOLDS: Dict[str, float] = None
    EMAIL_NOTIFICATIONS: bool = False
    SLACK_NOTIFICATIONS: bool = False
    
    # ML Model settings
    MODEL_RETRAIN_DAYS: int = 7
    PREDICTION_HORIZON_DAYS: int = 30
    CONFIDENCE_THRESHOLD: float = 0.8
    
    # Analysis settings
    KPI_METRICS: List[str] = None
    CRITICAL_ACTIVITIES: List[str] = None
    
    def __post_init__(self):
        """Initialize default values and create directories"""
        if self.ALERT_THRESHOLDS is None:
            self.ALERT_THRESHOLDS = {
                "progress_variance": 10.0,  # % deviation from plan
                "cost_overrun": 15.0,       # % over budget
                "schedule_delay": 5.0,      # days behind schedule
                "quality_score": 0.8        # minimum quality threshold
            }
        
        if self.KPI_METRICS is None:
            self.KPI_METRICS = [
                "overall_progress",
                "budget_utilization", 
                "schedule_performance",
                "quality_index",
                "contractor_performance",
                "risk_score"
            ]
        
        if self.CRITICAL_ACTIVITIES is None:
            self.CRITICAL_ACTIVITIES = [
                "Cable laying",
                "Equipment installation", 
                "QC Certification",
                "Termination at Source",
                "Termination at Destination"
            ]
        
        # Create necessary directories
        for directory in [self.DATA_DIR, self.MODELS_DIR, self.REPORTS_DIR, self.LOGS_DIR]:
            directory.mkdir(exist_ok=True)

# Global configuration instance
config = SystemConfig()

# Environment-based overrides
if os.getenv("ENVIRONMENT") == "production":
    config.DATABASE_URL = os.getenv("DATABASE_URL", config.DATABASE_URL)
    config.REDIS_URL = os.getenv("REDIS_URL", config.REDIS_URL)
    config.EMAIL_NOTIFICATIONS = True
    config.SLACK_NOTIFICATIONS = True