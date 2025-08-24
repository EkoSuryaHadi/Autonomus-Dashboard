# 🚀 G-Tracker Quick Start Guide

## Immediate Setup (2 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Quick Test
```bash
python main.py --test
```

### 3. Launch System
```bash
python main.py --full
```

🎉 **Done!** Your autonomous system is now running at http://localhost:8050

## What You Get Instantly

### 📊 **Real-Time Dashboard**
- Live KPI monitoring for Garuda LNG Project
- Interactive charts showing progress, costs, quality
- Contractor performance analysis
- Bottleneck identification

### 🤖 **AI-Powered Insights**
- Machine learning predictions for project completion
- Risk assessment for all activities
- Anomaly detection for delays and cost overruns
- Automated recommendations

### 🔔 **Autonomous Monitoring**
- 24/7 automatic monitoring
- Intelligent alerts for issues
- Email/Slack notifications (configurable)
- Self-healing thresholds

### 📈 **Advanced Analytics**
- Progress variance analysis
- Resource utilization tracking
- Quality indicators
- Timeline forecasting

## Key Commands

```bash
# Complete system (recommended)
python main.py --full

# Dashboard only
python main.py --dashboard

# Monitoring only
python main.py --monitor

# Interactive mode
python main.py --interactive

# Run tests
python main.py --test

# Show help
python main.py --help
```

## Dashboard Features

Navigate to **http://localhost:8050** for:

### 📈 Overview Tab
- **6 Key KPIs** with status indicators
- **Progress gauge** showing overall completion
- **Area-wise progress** breakdown

### 👷 Performance Tab
- **Contractor rankings** by performance score
- **Efficiency vs Quality** scatter plots
- **Detailed metrics** table

### 🚨 Issues Tab
- **Bottleneck analysis** by severity
- **Issue categorization** (schedule, cost, quality)
- **Problem details** with recommendations

### 🔮 Predictions Tab
- **30-day progress forecast** with confidence intervals
- **Risk assessment** charts
- **High-risk activities** identification

### 💡 Recommendations Tab
- **AI-generated action items** prioritized by impact
- **Specific recommendations** for contractors and activities
- **Implementation guidance**

### 📥 Export Tab
- **Excel reports** with complete analysis
- **ML model exports** for backup/sharing
- **Processed data** export options

## Sample Output

The system automatically analyzes your G-Tracker.csv and provides:

```
📊 Project Overview:
   • Total Records: 400+ activities
   • Active Contractors: 3 companies  
   • Project Areas: 4 zones (E04, T02, T03, T04)
   • Overall Progress: 85.2%

🎯 Key Insights:
   • PT Multi Persada Makmur: Top performer (92% efficiency)
   • Cable laying activities: 7.5% complete vs planned
   • Area E04: Potential schedule risk detected
   • Quality index: 88.5% (Good status)

⚠️ Active Alerts:
   • 3 High-priority issues requiring attention
   • 7 Medium-priority monitoring items
   • Cost overrun detected in T03 area
```

## Customization

### Alert Thresholds (config.py)
```python
ALERT_THRESHOLDS = {
    "progress_variance": 10.0,    # % deviation
    "cost_overrun": 15.0,         # % over budget  
    "schedule_delay": 5.0,        # days behind
    "quality_score": 0.8          # minimum quality
}
```

### Dashboard Settings
```python
DASHBOARD_PORT = 8050          # Change port if needed
UPDATE_INTERVAL_MINUTES = 60  # Monitoring frequency
```

## Troubleshooting

**Dashboard won't start?**
```bash
# Check if port is in use
netstat -an | findstr :8050

# Use different port
streamlit run dashboard.py --server.port 8051
```

**Data not loading?**
```bash
# Verify CSV file
python -c "import pandas as pd; print(pd.read_csv('G-Tracker.csv').shape)"
```

**Need help?**
```bash
python main.py --interactive
# Then type: help
```

## Next Steps

1. **Explore the Dashboard** - Navigate through all tabs
2. **Review Recommendations** - Check AI suggestions
3. **Set Up Notifications** - Configure email/Slack alerts
4. **Schedule Regular Reports** - Automate weekly exports
5. **Customize Thresholds** - Adjust alert sensitivity

🎯 **Pro Tip**: Leave the system running 24/7 for continuous monitoring and automatic alerts!

---
*Built for the Garuda LNG Project • Autonomous AI System v1.0*