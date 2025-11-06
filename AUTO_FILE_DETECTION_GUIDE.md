# 🤖 AUTOMATIC FILE DETECTION SYSTEM - Complete Guide

**Monitors your environment for new CSV files and automatically sends detailed fraud analysis reports**

---

## 🎯 Quick Start

### **Option 1: Interactive Menu (Recommended)**
```bash
# Double-click this file:
start_auto_detection.bat
```

### **Option 2: Start Background Monitoring**
```bash
# Start monitoring in background
python auto_file_detector.py start --daemon

# Monitor will send you email reports automatically
```

### **Option 3: One-Time Scan**
```bash
# Scan for new files once
python auto_file_detector.py scan
```

---

## 🎮 How It Works

### **🔍 Automatic Detection Process**
```
⏱️ Every 30 seconds
     ↓
🔍 Scan monitored directories
     ↓
📄 Detect new CSV files
     ↓
📊 Analyze file structure (columns, data types)
     ↓
🎯 Map fraud-related columns
     ↓
🚀 Run multiple fraud analysis scripts
     ↓
📧 Send detailed HTML email report
     ↓
📦 Archive processing information
```

### **✨ What You Get Automatically**
✅ **Instant Detection** - New files detected within 30 seconds  
✅ **Structure Analysis** - Complete column mapping and data types  
✅ **Fraud Analysis** - Multiple scripts run automatically  
✅ **Email Reports** - Beautiful HTML reports sent to sah706178@gmail.com  
✅ **Quality Assessment** - Data quality scoring and issue detection  
✅ **File Tracking** - Prevents duplicate processing  

---

## 📊 System Features

### **Monitoring Capabilities**
| Feature | Description | Default Setting |
|---------|-------------|----------------|
| **Watch Directories** | Folders to monitor | Current folder, manual_files, data, input |
| **File Types** | Supported extensions | .csv, .CSV |
| **Scan Frequency** | How often to check | Every 30 seconds |
| **File Size Limits** | Processing constraints | 1KB minimum, 500MB maximum |
| **Exclusions** | Ignored patterns | temp files, backups, archives |

### **Analysis Features**
| Component | Purpose | Scripts Used |
|-----------|---------|--------------|
| **Structure Detection** | Column mapping, data types | Built-in analyzer |
| **Fraud Analysis** | Multi-script processing | quick_fraud_check.py, detailed_fraud_report.py, complete_fraud_automation.py |
| **Quality Assessment** | Data quality scoring | Missing values, duplicates, type consistency |
| **Report Generation** | HTML email reports | Comprehensive analysis summary |

### **Email Integration**
- **Automatic Reports** - Sent immediately after file detection
- **Beautiful HTML Format** - Professional email layout
- **Analysis Attachments** - JSON reports included
- **Success/Failure Notifications** - Complete processing status

---

## 🛠️ Configuration

### **Default Configuration**
The system creates `auto_detection_config.json` with these settings:

```json
{
  "monitoring": {
    "enabled": true,
    "watch_directories": [".", "manual_files", "data", "input"],
    "file_extensions": [".csv", ".CSV"],
    "scan_interval_seconds": 30,
    "exclude_patterns": ["*temp*", "*backup*", "*archive*", "archived_files/*"]
  },
  "analysis": {
    "auto_analyze": true,
    "scripts_to_run": [
      "adaptive_fraud_detection.py",
      "quick_fraud_check.py", 
      "detailed_fraud_report.py",
      "complete_fraud_automation.py"
    ],
    "timeout_seconds": 600,
    "min_file_size_kb": 1,
    "max_file_size_mb": 500
  },
  "email_reporting": {
    "enabled": true,
    "send_on_detection": true,
    "recipient": "sah706178@gmail.com",
    "sender_config_file": "email_config.json",
    "include_attachments": true,
    "report_format": "html"
  }
}
```

### **Customization Options**

#### **Change Monitoring Frequency**
```json
{
  "monitoring": {
    "scan_interval_seconds": 10  // Check every 10 seconds
  }
}
```

#### **Add More Directories**
```json
{
  "monitoring": {
    "watch_directories": [".", "manual_files", "Downloads", "Documents/Data"]
  }
}
```

#### **Modify Analysis Scripts**
```json
{
  "analysis": {
    "scripts_to_run": [
      "quick_fraud_check.py",
      "your_custom_analysis.py"
    ]
  }
}
```

---

## 📧 Email Reports

### **Sample Email Report Structure**
When a file is detected, you receive an HTML email with:

#### **📊 File Structure Analysis**
- Total rows and columns
- File size and quality score
- Column data types
- Sample data preview

#### **🎯 Column Mapping**
- Automatic detection of fraud-related columns
- Amount, fraud flag, customer, merchant identification
- Data type analysis for each column

#### **🔍 Analysis Results**
- Results from each fraud detection script
- Success/failure status for each analysis
- Processing time and error details
- Output previews from successful analyses

#### **📈 Data Quality Assessment**
- Missing value analysis
- Duplicate row detection
- Data consistency checks
- Quality score (0-10 scale)

### **Email Subject Examples**
- `🔍 Auto-Detected File Analysis: transaction_data.csv`
- `🔍 Auto-Detected File Analysis: bank_statement.csv`
- `🔍 Auto-Detected File Analysis: fraud_data.csv`

---

## 🎮 Usage Examples

### **Example 1: Monitoring Setup**
```bash
# Start monitoring your environment
start_auto_detection.bat

# Select option 1: Start Auto Detection (Background)
# System now watches for new CSV files automatically
```

**Result:** You'll receive startup notification email, then automatic reports for any new CSV files.

### **Example 2: Drop File & Get Report**
```bash
# Copy any CSV file to monitored directory
copy "C:\Downloads\transaction_data.csv" .

# Within 30 seconds, you receive:
# ✅ File detection notification
# 📊 Complete structure analysis
# 🔍 Fraud analysis results
# 📧 HTML email report
```

### **Example 3: Batch File Processing**
```bash
# Copy multiple CSV files
copy "*.csv" manual_files\

# System automatically:
# 1. Detects all new files
# 2. Analyzes each file individually  
# 3. Sends separate email report for each
# 4. Tracks processing to avoid duplicates
```

### **Example 4: Manual One-Time Scan**
```bash
# Check for new files without starting monitoring
python auto_file_detector.py scan

# Processes any new files found since last scan
# Sends email reports for newly detected files
```

---

## 📊 System Status & Monitoring

### **Check System Status**
```bash
python auto_file_detector.py status
```

**Output:**
```
📊 Auto File Detection Status
========================================
Configuration file: auto_detection_config.json
Monitoring enabled: True
Auto analysis: True
Email reports: True
Watch directories: ['.', 'manual_files', 'data', 'input']
Scan interval: 30 seconds
Processed files: 5
```

### **View Configuration**
```bash
python auto_file_detector.py config
```

Shows complete current configuration in JSON format.

### **Monitor Log Files**
- **Main Log:** `auto_file_detection.log` - All system activity
- **File Registry:** `processed_files_registry.json` - Tracking of processed files
- **Configuration:** `auto_detection_config.json` - System settings

---

## 🛠️ Advanced Features

### **File Registry System**
The system maintains a registry of processed files to prevent duplicates:

```json
{
  "C:\\path\\to\\file.csv": {
    "hash": "md5_hash_of_content",
    "size": 1024000,
    "mtime": 1699275600.0,
    "detected_at": "2025-11-06T13:00:00",
    "processed": true,
    "processed_at": "2025-11-06T13:01:30"
  }
}
```

### **Quality Scoring Algorithm**
Data quality score (0-10) based on:
- **Duplicate rows** (-3 points max)
- **Missing values** (-2 points max)  
- **Fraud columns found** (+1 point bonus)
- **Structure consistency** (baseline 10 points)

### **Smart Column Detection**
Enhanced column mapping with fuzzy matching:

| Purpose | Keywords Detected |
|---------|-------------------|
| **Amount** | amount, value, sum, total, price, cost, transaction_amount, payment |
| **Fraud** | fraud, fraudulent, is_fraud, flag, status, label, class, target, anomaly |
| **Customer** | customer, client, user, account, holder, customer_id, user_id |
| **Merchant** | merchant, vendor, shop, store, business, merchant_id, vendor_id |
| **Category** | category, type, class, group, sector, merchant_category |
| **Transaction ID** | id, transaction_id, trans_id, reference, ref, transaction_ref |
| **Date** | date, time, timestamp, created, transaction_date, datetime |
| **Description** | description, memo, note, details, comment, narrative |

---

## 🔧 Troubleshooting

### **Common Issues**

#### **Email Not Sending**
```bash
# Check email configuration
cat email_config.json

# Test email system
python test_email_reports.py

# Verify Gmail settings (app password, 2FA)
```

#### **Files Not Detected**
```bash
# Check if monitoring is running
python auto_file_detector.py status

# Verify file is in monitored directory
# Check exclude patterns in config
# Ensure file has .csv extension
```

#### **Analysis Scripts Failing**
```bash
# Check if scripts exist
ls *fraud*.py

# Test scripts individually
python quick_fraud_check.py test_file.csv

# Check script permissions and dependencies
```

#### **High CPU Usage**
```bash
# Increase scan interval in config
# Reduce number of monitored directories
# Add more exclude patterns
# Limit file size processing
```

### **Debug Mode**
Enable detailed logging by editing the script:

```python
# In auto_file_detector.py
logging.basicConfig(level=logging.DEBUG)
```

---

## 🔐 Security & Privacy

### **Data Protection**
- **Local Processing** - All analysis done locally
- **No External Uploads** - Files never leave your system
- **Secure Email** - Uses encrypted SMTP
- **Hash-based Tracking** - File content hashing for duplicate detection

### **File Handling**
- **Original Files Preserved** - Never modified or deleted
- **Temporary Processing** - Safe processing in memory
- **Registry Cleanup** - Periodic cleanup of old entries
- **Log Rotation** - Automatic log file management

---

## 🚀 Integration Options

### **Scheduler Integration**
Add auto-detection to fraud monitoring scheduler:

```json
{
  "auto_file_scan": {
    "enabled": true,
    "interval": "hourly", 
    "script": "auto_file_detector.py",
    "script_args": ["scan"],
    "email_alerts": true
  }
}
```

### **Custom Analysis Scripts**
Add your own fraud detection scripts:

1. Create your script (e.g., `my_analysis.py`)
2. Add to configuration:
```json
{
  "analysis": {
    "scripts_to_run": [
      "quick_fraud_check.py",
      "my_analysis.py"
    ]
  }
}
```

### **API Integration** (Future Enhancement)
```python
# Example API endpoint for file submission
POST /api/analyze_file
{
  "file_path": "/path/to/file.csv",
  "notify_email": "user@example.com"
}
```

---

## 📈 Performance Optimization

### **System Resource Management**
- **Memory Efficient** - Processes files in chunks
- **CPU Optimized** - Configurable scan intervals
- **Storage Aware** - File size limits and cleanup
- **Network Minimal** - Only email reports sent

### **Optimization Tips**
1. **Large Files** - Increase timeout settings
2. **Many Files** - Reduce scan frequency
3. **Network Issues** - Configure email retry logic
4. **Storage Space** - Enable automatic log rotation

### **Performance Metrics**
- **Detection Latency** - < 30 seconds (configurable)
- **Analysis Time** - 1-5 minutes per file (depends on size)
- **Email Delivery** - < 2 minutes
- **Memory Usage** - < 200MB during processing

---

## 📞 Support & Maintenance

### **Health Monitoring**
```bash
# Daily health check
python auto_file_detector.py status

# View recent activity
tail -f auto_file_detection.log

# Check email system
python test_email_reports.py
```

### **Regular Maintenance**
- **Weekly** - Review detection logs
- **Monthly** - Clean up old registry entries
- **Quarterly** - Update fraud detection scripts
- **As Needed** - Adjust configuration based on usage

### **Getting Help**
- **Configuration Issues** - Check `auto_detection_config.json`
- **Email Problems** - Verify `email_config.json`
- **Script Errors** - Check individual fraud detection scripts
- **Performance Issues** - Monitor system resources

---

## 🎯 Success Indicators

### **System Working Properly**
✅ **Startup notification** received via email  
✅ **New files detected** within scan interval  
✅ **Analysis reports** sent automatically  
✅ **No duplicate processing** of same files  
✅ **Quality scores** calculated correctly  

### **Expected Email Volume**
- **Startup:** 1 notification email
- **Per New File:** 1 detailed analysis report
- **Error Conditions:** Additional error notifications
- **Daily Average:** Depends on file addition frequency

---

## 📚 Example Use Cases

### **1. Banking Transaction Monitoring**
```bash
# Drop daily transaction files in folder
# Get automatic fraud analysis reports
# Monitor for suspicious patterns
```

### **2. Credit Card Processing**
```bash
# Process batch credit card transactions
# Receive real-time fraud alerts
# Track fraud trends over time
```

### **3. E-commerce Transaction Analysis**
```bash
# Monitor online store transactions
# Detect payment fraud patterns
# Generate compliance reports
```

### **4. Research Data Analysis**
```bash
# Process research datasets
# Get structure analysis reports
# Validate data quality automatically
```

---

**🎯 Your automatic file detection system is now monitoring your environment and will send you detailed fraud analysis reports whenever new CSV files are added!**

---

*📧 Reports sent to: sah706178@gmail.com*  
*🔄 Last Updated: November 6, 2025*  
*📜 Version: 1.0.0*