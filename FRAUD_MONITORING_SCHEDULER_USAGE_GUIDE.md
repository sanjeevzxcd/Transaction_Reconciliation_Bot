# 📅 FRAUD MONITORING SCHEDULER - Complete Usage Guide

**Comprehensive guide for using `fraud_monitoring_scheduler.py` - the automated fraud detection scheduling system**

---

## 🎯 Quick Start

### Basic Commands
```bash
# Start the scheduler (interactive mode)
python fraud_monitoring_scheduler.py start

# Start in background/daemon mode
python fraud_monitoring_scheduler.py start --daemon

# List all scheduled tasks
python fraud_monitoring_scheduler.py list

# Run a specific task immediately
python fraud_monitoring_scheduler.py run --task daily_report

# Get help
python fraud_monitoring_scheduler.py --help
```

---

## 📋 Overview

The Fraud Monitoring Scheduler is a comprehensive automation system that:

- **Schedules Regular Fraud Detection** - Automatically runs fraud analysis scripts
- **Email Notifications** - Sends alerts and reports via email
- **Flexible Scheduling** - Supports hourly, daily, weekly, and monthly schedules
- **Error Handling** - Comprehensive logging and error notifications
- **Configuration Management** - JSON-based configuration system

### System Components

| Component | Purpose | File |
|-----------|---------|------|
| **Main Scheduler** | Core scheduling engine | `fraud_monitoring_scheduler.py` |
| **Configuration** | Schedule settings | `fraud_monitoring_schedule.json` |
| **Logging** | System activity log | `fraud_monitoring.log` |
| **Email Config** | Email settings | `email_config.json` |

---

## 🚀 Getting Started

### 1. Initial Setup

#### Check Prerequisites
```bash
# Verify Python and required packages
python -c "import schedule; print('Schedule package available')"

# Check for fraud detection scripts
ls *.py | grep fraud
```

#### First Run
```bash
# Start scheduler for the first time (creates default config)
python fraud_monitoring_scheduler.py start
```

This creates `fraud_monitoring_schedule.json` with default settings.

### 2. Default Schedule Configuration

The system comes with these pre-configured schedules:

| Schedule | Frequency | Script | Time | Purpose |
|----------|-----------|--------|------|---------|
| **hourly_monitoring** | Every hour | `quick_fraud_check.py` | - | Real-time monitoring |
| **daily_report** | Daily | `email_fraud_report.py` | 09:00 | Daily summary |
| **weekly_analysis** | Weekly | `detailed_fraud_report.py` | Monday 08:00 | Trend analysis |
| **monthly_summary** | Monthly | `complete_fraud_automation.py` | 1st @ 07:00 | Comprehensive report |

---

## ⚙️ Configuration Management

### Configuration File: `fraud_monitoring_schedule.json`

#### Basic Structure
```json
{
  "schedules": {
    "schedule_name": {
      "enabled": true,
      "interval": "daily",
      "script": "script_name.py",
      "time": "09:00",
      "email_alerts": true,
      "files": ["data_file.csv"],
      "threshold_fraud_rate": 2.0
    }
  },
  "email_settings": {
    "admin_email": "sah706178@gmail.com",
    "config_file": "email_config.json"
  },
  "working_directory": "C:/Users/sah70/anaconda3/envs/transaction_reconciliation_bot",
  "python_executable": "python"
}
```

#### Schedule Types

##### Hourly Monitoring
```json
{
  "hourly_monitoring": {
    "enabled": true,
    "interval": "hourly",
    "script": "quick_fraud_check.py",
    "email_alerts": true,
    "threshold_fraud_rate": 2.0
  }
}
```

##### Daily Reports
```json
{
  "daily_report": {
    "enabled": true,
    "interval": "daily",
    "time": "09:00",
    "script": "email_fraud_report.py",
    "email_alerts": true
  }
}
```

##### Weekly Analysis
```json
{
  "weekly_analysis": {
    "enabled": true,
    "interval": "weekly",
    "day": "monday",
    "time": "08:00",
    "script": "detailed_fraud_report.py",
    "email_alerts": true
  }
}
```

##### Monthly Summary
```json
{
  "monthly_summary": {
    "enabled": true,
    "interval": "monthly",
    "day": 1,
    "time": "07:00",
    "script": "complete_fraud_automation.py",
    "email_alerts": true
  }
}
```

### Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `enabled` | boolean | Enable/disable schedule | `true` |
| `interval` | string | Frequency: hourly/daily/weekly/monthly | `"daily"` |
| `script` | string | Python script to execute | `"fraud_check.py"` |
| `time` | string | Time to run (HH:MM format) | `"09:00"` |
| `day` | string/int | Day for weekly (name) or monthly (number) | `"monday"` or `1` |
| `email_alerts` | boolean | Send email notifications | `true` |
| `files` | array | Specific files to process | `["data.csv"]` |
| `threshold_fraud_rate` | float | Alert threshold percentage | `2.0` |

---

## 🎮 Command Line Usage

### Start Scheduler

#### Interactive Mode
```bash
python fraud_monitoring_scheduler.py start
```
- Runs in foreground
- Shows real-time logs
- Stop with Ctrl+C

#### Background/Daemon Mode
```bash
python fraud_monitoring_scheduler.py start --daemon
```
- Runs in background
- Returns control to terminal
- Continues running until manually stopped

### List Schedules

```bash
python fraud_monitoring_scheduler.py list
```

**Example Output:**
```
🔍 FRAUD MONITORING SCHEDULES
========================================

📋 HOURLY_MONITORING
   Status: ✅ ENABLED
   Interval: hourly
   Script: quick_fraud_check.py
   Email alerts: ✅

📋 DAILY_REPORT
   Status: ✅ ENABLED
   Interval: daily
   Script: email_fraud_report.py
   Time: 09:00
   Email alerts: ✅
```

### Run Tasks Manually

#### Run Specific Task
```bash
python fraud_monitoring_scheduler.py run --task daily_report
```

#### Available Tasks (default configuration)
- `hourly_monitoring`
- `daily_report` 
- `weekly_analysis`
- `monthly_summary`

### Get Help
```bash
python fraud_monitoring_scheduler.py --help
```

---

## 📧 Email Integration

### Email Notifications

The scheduler sends email alerts for:

1. **Task Completion** - Successful task execution
2. **Task Failures** - Script errors or timeouts
3. **System Events** - Scheduler start/stop
4. **Fraud Alerts** - High fraud rate detection

### Email Configuration

#### Setup Email Settings
Create `email_config.json`:
```json
{
  "email": "sah567123890@gmail.com",
  "password": "your_app_password",
  "smtp_server": "smtp.gmail.com",
  "smtp_port": 587,
  "recipient": "sah706178@gmail.com"
}
```

#### Email Types

##### Success Notification
```
Subject: 🔍 Fraud Monitoring Alert: Task Completed - daily_report

Scheduled task completed successfully!

Task: daily_report
Script: email_fraud_report.py
Duration: 0:02:15
Files processed: bs140513_032310.csv

Output:
[Last 1000 characters of script output]
```

##### Error Notification
```
Subject: 🔍 Fraud Monitoring Alert: Task Failed - daily_report

Scheduled task failed!

Task: daily_report
Script: email_fraud_report.py
Return code: 1

Error output:
[Error details]
```

---

## 📊 Monitoring and Logging

### Log Files

#### Main Log: `fraud_monitoring.log`
```
2025-11-06 09:00:00,123 - INFO - Starting Fraud Monitoring Scheduler
2025-11-06 09:00:01,456 - INFO - Scheduled daily task: daily_report at 09:00
2025-11-06 09:00:00,789 - INFO - Task daily_report completed successfully in 0:02:15
```

#### Log Levels
- **INFO** - Normal operations
- **WARNING** - Non-critical issues
- **ERROR** - Task failures and system errors

### System Status

#### Check Running Status
```bash
# Check if scheduler is running
ps aux | grep fraud_monitoring_scheduler

# Check recent logs
tail -f fraud_monitoring.log

# Check scheduled tasks
python fraud_monitoring_scheduler.py list
```

#### Performance Monitoring

The scheduler tracks:
- **Task Duration** - How long each script takes
- **Success Rate** - Percentage of successful executions
- **Error Frequency** - Number of failures per period
- **Memory Usage** - System resource consumption

---

## 🔧 Advanced Configuration

### Custom Schedules

#### High-Frequency Monitoring
```json
{
  "real_time_monitoring": {
    "enabled": false,
    "interval": "hourly",
    "script": "quick_fraud_check.py",
    "email_alerts": false,
    "run_every_minutes": 15
  }
}
```

#### Business Hours Only
```json
{
  "business_hours_check": {
    "enabled": true,
    "interval": "hourly",
    "script": "fraud_check.py",
    "time_range": ["09:00", "17:00"],
    "weekdays_only": true
  }
}
```

#### Multiple Recipients
```json
{
  "email_settings": {
    "admin_email": "sah706178@gmail.com",
    "cc_recipients": [
      "backup@company.com",
      "manager@company.com"
    ],
    "config_file": "email_config.json"
  }
}
```

### Environment Configuration

#### Different Python Environments
```json
{
  "python_executable": "C:/Users/sah70/anaconda3/envs/transaction_reconciliation_bot/python.exe",
  "working_directory": "C:/Users/sah70/anaconda3/envs/transaction_reconciliation_bot"
}
```

#### Script Parameters
```json
{
  "detailed_analysis": {
    "enabled": true,
    "interval": "daily",
    "script": "detailed_fraud_report.py",
    "script_args": ["--verbose", "--output-format", "html"],
    "timeout": 3600
  }
}
```

---

## 🛠️ Troubleshooting

### Common Issues

#### 1. Script Not Found Error
```
ERROR - Script not found: /path/to/script.py
```

**Solution:**
```bash
# Check script exists
ls -la script_name.py

# Update configuration with correct path
# Edit fraud_monitoring_schedule.json
```

#### 2. Email Sending Failures
```
ERROR - Failed to send alert email: Authentication failed
```

**Solutions:**
```bash
# Check email configuration
cat email_config.json

# Test email manually
python test_email_reports.py

# Verify Gmail app password
# Enable 2FA and create app-specific password
```

#### 3. Schedule Not Running
```bash
# Check if scheduler is active
python fraud_monitoring_scheduler.py list

# Verify time settings
# Check system timezone matches schedule times

# Restart scheduler
python fraud_monitoring_scheduler.py start
```

#### 4. Memory Issues
```
ERROR - Process killed due to memory usage
```

**Solutions:**
```bash
# Increase timeout
# Reduce data file size
# Add memory monitoring to scripts
# Use batch processing for large files
```

### Debug Mode

#### Verbose Logging
```python
# Add to script for detailed debugging
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### Test Configuration
```bash
# Validate configuration syntax
python -c "import json; print(json.load(open('fraud_monitoring_schedule.json')))"

# Test individual scripts
python quick_fraud_check.py

# Dry run scheduler
python fraud_monitoring_scheduler.py run --task hourly_monitoring
```

---

## 📈 Performance Optimization

### Script Optimization

#### Fast Mode for Real-time Monitoring
```json
{
  "real_time_check": {
    "script": "quick_fraud_check.py",
    "script_args": ["--fast-mode", "--limit", "1000"],
    "timeout": 300
  }
}
```

#### Batch Processing
```json
{
  "batch_analysis": {
    "script": "detailed_fraud_report.py",
    "script_args": ["--batch-size", "5000"],
    "timeout": 7200
  }
}
```

### System Resource Management

#### Memory Limits
```json
{
  "system_settings": {
    "max_memory_mb": 512,
    "max_execution_time": 1800,
    "concurrent_tasks": 1
  }
}
```

#### Cleanup Settings
```json
{
  "cleanup": {
    "delete_temp_files": true,
    "archive_logs_days": 30,
    "max_log_size_mb": 100
  }
}
```

---

## 🔐 Security Best Practices

### Configuration Security

#### Secure Email Credentials
```bash
# Use app-specific passwords
# Never commit email_config.json to version control
echo "email_config.json" >> .gitignore

# Encrypt sensitive configuration
# Use environment variables for passwords
```

#### File Permissions
```bash
# Restrict access to configuration files
chmod 600 fraud_monitoring_schedule.json
chmod 600 email_config.json

# Secure log files
chmod 644 fraud_monitoring.log
```

### Network Security

#### SMTP Security
```json
{
  "email_config": {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "use_tls": true,
    "verify_certificates": true
  }
}
```

---

## 🚀 Integration Examples

### Windows Task Scheduler Integration

#### Create System Service
```bash
# Use Windows Task Scheduler for system-level automation
python windows_task_setup.py setup

# View Windows tasks
schtasks /query /tn "FraudMonitoring*"
```

#### Startup Scripts
```batch
REM start_fraud_monitoring.bat
@echo off
cd /d "C:\Users\sah70\anaconda3\envs\transaction_reconciliation_bot"
python fraud_monitoring_scheduler.py start --daemon
```

### API Integration

#### REST API Endpoints (future enhancement)
```python
# Example API integration
import requests

# Start monitoring
response = requests.post("http://localhost:8080/scheduler/start")

# Get status
status = requests.get("http://localhost:8080/scheduler/status")

# Run task
task_result = requests.post("http://localhost:8080/scheduler/run", 
                           json={"task": "daily_report"})
```

### Database Logging

#### Enhanced Logging to Database
```json
{
  "logging": {
    "database": {
      "enabled": true,
      "connection_string": "sqlite:///fraud_monitoring.db",
      "table": "scheduler_logs"
    }
  }
}
```

---

## 📞 Support and Maintenance

### Regular Maintenance Tasks

#### Weekly Maintenance
```bash
# Check log file size
ls -lh fraud_monitoring.log

# Archive old logs
mv fraud_monitoring.log fraud_monitoring_$(date +%Y%m%d).log

# Test email system
python test_email_reports.py

# Verify all scripts are working
python fraud_monitoring_scheduler.py run --task hourly_monitoring
```

#### Monthly Maintenance
```bash
# Update fraud detection models
# Review and optimize schedules
# Check system performance
# Update documentation
```

### Health Monitoring

#### System Health Check
```bash
# Create health check script
cat > health_check.py << EOF
import subprocess
import json

def check_scheduler_health():
    try:
        result = subprocess.run(['python', 'fraud_monitoring_scheduler.py', 'list'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

if __name__ == "__main__":
    healthy = check_scheduler_health()
    print("Scheduler Health:", "✅ OK" if healthy else "❌ FAILED")
EOF

python health_check.py
```

### Support Resources

#### Getting Help
- **Configuration Issues:** Check `fraud_monitoring_schedule.json` syntax
- **Email Problems:** Run `python test_email_reports.py`
- **Script Errors:** Check `fraud_monitoring.log`
- **Performance Issues:** Monitor system resources

#### Documentation
- **Full System Guide:** `FRAUD_MONITORING_README.md`
- **Setup Guide:** `fraud_monitoring_quick_start.py --help`
- **Power BI Integration:** `POWER_BI_COMPLETE_SETUP_GUIDE.md`

---

## 📚 Example Use Cases

### 1. Real-time Fraud Monitoring
```json
{
  "real_time_alerts": {
    "enabled": true,
    "interval": "hourly",
    "script": "quick_fraud_check.py",
    "email_alerts": true,
    "threshold_fraud_rate": 1.0,
    "priority": "high"
  }
}
```

### 2. Business Intelligence Reports
```json
{
  "bi_reporting": {
    "enabled": true,
    "interval": "daily",
    "time": "06:00",
    "script": "powerbi_fraud_scoring.py",
    "email_alerts": true,
    "export_format": "powerbi"
  }
}
```

### 3. Compliance Reporting
```json
{
  "compliance_monthly": {
    "enabled": true,
    "interval": "monthly",
    "day": 1,
    "time": "05:00",
    "script": "compliance_fraud_report.py",
    "email_alerts": true,
    "retention_days": 2555
  }
}
```

---

**🎯 The Fraud Monitoring Scheduler provides comprehensive automation for your fraud detection system with flexible scheduling, robust error handling, and seamless email integration!**

---

*📧 For support: sah706178@gmail.com*  
*🔄 Last Updated: November 6, 2025*  
*📜 Version: 2.0.0*