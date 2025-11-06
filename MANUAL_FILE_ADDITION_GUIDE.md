# 📁 MANUAL FILE ADDITION - Complete Guide

**Add any CSV file manually and get automatic fraud analysis with structure detection**

---

## 🎯 Quick Start

### **Option 1: Interactive Menu (Easiest)**
```bash
# Double-click this file or run:
add_file_manually.bat
```

### **Option 2: Command Line**
```bash
# Add a single file
python manual_file_processor.py add --file "path/to/your/file.csv"

# Scan input folder for new files
python manual_file_processor.py scan

# Watch folder for automatic processing
python manual_file_processor.py scan --watch
```

### **Option 3: Drag & Drop**
1. Open the `manual_files/` folder
2. Drag your CSV files into it
3. Run scan command

---

## 🎮 How It Works

### **Automatic Process Flow**
```
📄 CSV File Added
      ↓
🔍 Structure Detection (columns, data types)
      ↓
🎯 Column Mapping (amount, fraud, customer, etc.)
      ↓
🚀 Fraud Analysis (multiple scripts)
      ↓
📊 Generate Report (JSON format)
      ↓
📦 Archive File (with timestamp)
```

### **What You Get**
✅ **Automatic Column Detection** - No manual mapping needed  
✅ **Multiple Analysis Scripts** - Comprehensive fraud detection  
✅ **Detailed Reports** - JSON analysis reports  
✅ **File Archiving** - Processed files safely stored  
✅ **Error Handling** - Robust processing with logs  

---

## 📋 System Features

### **Universal CSV Compatibility**
- **Any Structure** - Works with any CSV column layout
- **Smart Mapping** - Automatically detects fraud, amount, customer columns
- **Flexible Names** - Recognizes variations like "Amount", "Value", "Total"
- **Data Type Detection** - Analyzes numeric, text, and date columns

### **Detected Column Types**
| Purpose | Detected Keywords |
|---------|-------------------|
| **Amount** | amount, value, sum, total, price, cost, debit, credit |
| **Fraud** | fraud, fraudulent, is_fraud, flag, status, label |
| **Customer** | customer, client, user, account, holder, name |
| **Merchant** | merchant, vendor, shop, store, business, company |
| **Category** | category, type, class, group, sector |
| **Transaction ID** | id, transaction_id, trans_id, reference, ref |
| **Date** | date, time, timestamp, created, transaction_date |
| **Description** | description, memo, note, details, comment |

### **Analysis Scripts Run**
1. `adaptive_fraud_detection.py` - Core adaptive analysis
2. `quick_fraud_check.py` - Fast fraud scanning
3. `detailed_fraud_report.py` - Comprehensive analysis
4. `complete_fraud_automation.py` - Full automation pipeline

---

## 🛠️ Setup & Installation

### **Initial Setup**
```bash
# One-time setup (creates folders)
python manual_file_processor.py setup
```

### **Folder Structure Created**
```
📁 manual_files/          ← Drop CSV files here
📁 processed_files/       ← Temporary processing
📁 archived_files/        ← Processed files stored here
📄 manual_analysis_report_*.json  ← Analysis results
```

---

## 🎮 Usage Examples

### **Example 1: Single File Addition**
```bash
# Add a bank statement
python manual_file_processor.py add --file "C:/Downloads/bank_statement.csv"
```

**Output:**
```
✅ File added to processing queue: bank_statement.csv

🚀 Processing File: manual_files\bank_statement.csv
📊 File Structure Analysis: bank_statement.csv
📁 Rows: 1000
📄 Columns: 8
📋 Column Names: ['Date', 'Description', 'Amount', 'Balance', 'Category', 'Reference']

🔍 Detected Column Mappings:
   amount: Amount (✅ Found)
   date: Date (✅ Found)
   category: Category (✅ Found)
   description: Description (✅ Found)
   fraud: None (❌ Not found)

🔍 Running Fraud Analysis...
✅ Analysis complete!
📄 Analysis report saved: manual_analysis_report_20251106_123456.json
📦 File archived: archived_files\20251106_123456_bank_statement.csv
```

### **Example 2: Batch Processing**
```bash
# Copy multiple files to manual_files/ folder
copy *.csv manual_files/

# Process all files
python manual_file_processor.py scan
```

### **Example 3: Automatic Watching**
```bash
# Start automatic file watching
python manual_file_processor.py scan --watch

# Now any CSV file dropped in manual_files/ gets processed automatically
```

---

## 📊 Analysis Reports

### **Report Structure**
Each processed file generates a detailed JSON report:

```json
{
  "file_info": {
    "file_path": "manual_files\\transaction_data.csv",
    "rows": 10000,
    "columns": 12,
    "column_names": ["date", "amount", "merchant", "fraud"],
    "column_mapping": {
      "amount": "amount",
      "fraud": "fraud",
      "customer": "customer_id",
      "merchant": "merchant"
    },
    "data_types": {
      "amount": "float64",
      "fraud": "int64"
    },
    "detected_at": "2025-11-06T12:31:12"
  },
  "analysis_results": [
    {
      "script": "quick_fraud_check.py",
      "success": true,
      "output": "Fraud detection complete...",
      "runtime": "2025-11-06T12:31:15"
    }
  ],
  "processed_at": "2025-11-06T12:31:20"
}
```

### **Report Contents**
- **File Information** - Structure, columns, data types
- **Column Mapping** - Detected fraud-relevant columns
- **Analysis Results** - Output from each fraud detection script
- **Processing Statistics** - Success rates, timing, errors

---

## 🎛️ Interactive Menu Guide

### **Using add_file_manually.bat**

When you run the batch file, you get this menu:

```
MANUAL FILE ADDITION MENU
========================

[1] Add Single CSV File
[2] Scan Input Folder for New Files  
[3] Open Input Folder (Drop files here)
[4] View Recent Analysis Reports
[5] Watch Folder for Auto-Processing
[6] System Status
[7] Exit
```

#### **Option 1: Add Single CSV File**
- Enter full path to any CSV file
- File gets copied and processed immediately
- Shows real-time processing status

#### **Option 2: Scan Input Folder**
- Processes all CSV files in `manual_files/` folder
- Batch processing mode
- Shows summary of all processed files

#### **Option 3: Open Input Folder**
- Opens Windows Explorer to `manual_files/` folder
- Drag and drop CSV files directly
- Return to menu and use Option 2 to process

#### **Option 4: View Recent Reports**
- Lists recent analysis reports
- Option to view detailed JSON output
- Shows processing history

#### **Option 5: Watch Folder**
- Automatic processing mode
- Monitors `manual_files/` folder continuously
- Processes new files as they appear

#### **Option 6: System Status**
- Checks fraud monitoring system health
- Shows folder structure status
- Displays archive file count

---

## 🔧 Advanced Features

### **Custom Script Integration**
Add your own fraud detection scripts to the analysis pipeline:

```python
# In manual_file_processor.py, modify analysis_scripts list:
analysis_scripts = [
    'adaptive_fraud_detection.py',
    'quick_fraud_check.py',
    'detailed_fraud_report.py',
    'complete_fraud_automation.py',
    'your_custom_script.py'  # Add your script here
]
```

### **File Format Support**
Currently supports:
- **CSV files** - Primary format
- **Various encodings** - UTF-8, ASCII, Latin-1
- **Different separators** - Comma, semicolon (auto-detected)

### **Processing Limits**
- **Max file size** - 500MB (configurable)
- **Timeout** - 5 minutes per script
- **Memory usage** - Monitored and logged

---

## 🛠️ Troubleshooting

### **Common Issues**

#### **File Not Found**
```
❌ File not found: path/to/file.csv
```
**Solution:** Check file path, use forward slashes or escape backslashes

#### **CSV Parse Error**
```
❌ Error analyzing file: Expected delimiter ','
```
**Solution:** Ensure file is valid CSV format, check for encoding issues

#### **Script Timeout**
```
⏱️ script_name.py timed out
```
**Solution:** File too large or complex, try smaller files first

#### **No Fraud Analysis Scripts**
```
⚠️ adaptive_fraud_detection.py not found, skipping...
```
**Solution:** Ensure fraud detection scripts are in the same folder

### **Debug Mode**
Add debug logging for troubleshooting:

```python
# Add to any script for detailed debugging
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📈 Best Practices

### **File Preparation**
1. **Clean Data** - Remove empty rows, fix encoding
2. **Reasonable Size** - Keep files under 100MB for best performance
3. **Clear Headers** - Use descriptive column names
4. **Date Format** - Use standard date formats (YYYY-MM-DD)

### **Workflow Tips**
1. **Test Small** - Try small files first to verify structure
2. **Batch Similar** - Process similar file types together
3. **Monitor Reports** - Check analysis reports for insights
4. **Archive Management** - Regularly clean up archived files

### **Performance Optimization**
- Use `--watch` mode for continuous processing
- Process during off-peak hours for large files
- Monitor system resources during batch processing

---

## 🔐 Security & Privacy

### **Data Handling**
- Files are processed locally (no external sending)
- Processed files archived with timestamps
- Analysis reports contain no raw transaction data
- Temporary files cleaned up automatically

### **File Security**
- Original files preserved in archive
- Processing logs for audit trail
- No permanent data storage unless configured

---

## 🚀 Integration with Fraud Monitoring

### **Automatic Scheduling Integration**
The manual file processor works seamlessly with the fraud monitoring scheduler:

```json
{
  "manual_file_check": {
    "enabled": true,
    "interval": "hourly",
    "script": "manual_file_processor.py",
    "script_args": ["scan"],
    "email_alerts": true
  }
}
```

### **Email Integration**
Results can be automatically emailed by integrating with the email system:

```python
# Add to processing workflow
from email_fraud_report import send_fraud_email
send_fraud_email(analysis_results)
```

---

## 📞 Support

### **Getting Help**
- **System Status:** Run `add_file_manually.bat` → Option 6
- **Recent Reports:** Use Option 4 in the interactive menu
- **Error Logs:** Check console output during processing

### **File Support**
- **Supported:** CSV files with any column structure
- **Recommended:** UTF-8 encoding, comma-separated
- **Size Limit:** 500MB per file

---

## 📚 Examples & Templates

### **Supported CSV Formats**

#### **Bank Statement Format**
```csv
Date,Description,Amount,Balance,Category
2025-01-01,Purchase at Store,25.50,1000.00,Shopping
2025-01-02,ATM Withdrawal,100.00,900.00,Cash
```

#### **Transaction Log Format**
```csv
TransactionID,CustomerID,MerchantID,Amount,FraudFlag,Category
TXN001,CUST001,MERCH001,150.00,0,retail
TXN002,CUST002,MERCH002,2500.00,1,online
```

#### **Generic Format**
```csv
ID,User,Vendor,Value,Status,Type
1,User123,Shop456,75.25,normal,purchase
2,User789,Shop123,500.00,flagged,transfer
```

**All formats work automatically - no configuration needed!**

---

**🎯 Your manual file addition system is ready! Drop any CSV file and get instant fraud analysis with automatic structure detection.**

---

*📧 For support: sah706178@gmail.com*  
*🔄 Last Updated: November 6, 2025*  
*📜 Version: 1.0.0*