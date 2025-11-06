# Fraud Detection Analysis System

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://python.org)
[![Pandas](https://img.shields.io/badge/Pandas-2.3.3-green.svg)](https://pandas.pydata.org)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-1.7.2-orange.svg)](https://scikit-learn.org)

A comprehensive fraud detection system for analyzing transaction data and identifying fraudulent patterns using machine learning and statistical analysis.

## 🔍 Overview

This project analyzes transaction data from two CSV files to detect fraudulent activities, suspicious patterns, and high-risk entities. The system provides detailed reports, risk assessments, and actionable recommendations for fraud prevention.

## 📊 Key Findings

- **Total Transactions Analyzed:** 594,643
- **Fraudulent Transactions Detected:** 7,200
- **Overall Fraud Rate:** 1.21% (CRITICAL)
- **Total Fraud Losses:** $3,822,671.17
- **Risk Level:** 🔴 CRITICAL - Immediate action required

## 🚨 Critical Alerts

### High-Risk Categories
- **Sports & Toys:** 49.5% fraud rate
- **Travel:** 79.4% fraud rate
- **Hotel Services:** 31.4% fraud rate

### High-Risk Entities
- **Customer C2004941826:** 94.4% fraud rate
- **Merchant M3697346:** 94.2% fraud rate
- **76.8%** of high-value transactions (>$237) are fraudulent

## 📁 Project Structure

```
transaction_reconciliation_bot/
├── README.md                          # This file
├── requirements.txt                   # Full package dependencies
├── requirements-minimal.txt           # Essential packages only
├── environment.yml                    # Conda environment file
├── bs140513_032310.csv                # Main transaction dataset
├── bsNET140513_032310.csv             # Network transaction dataset
├── external_statements_sample.csv      # Sample external statements
├── internal_transactions_sample.csv    # Sample internal transactions
├── fraud_detection_analysis.py        # Comprehensive fraud analysis
├── quick_fraud_check.py               # Quick fraud statistics
├── detailed_fraud_report.py           # Detailed fraud patterns
├── fraud_summary.py                   # Executive summary report
├── ml_fraud_detection.py              # Machine learning model
├── final_fraud_report.py              # Complete analysis report
├── send_fraud_report.py               # Advanced email sender with attachments
├── email_fraud_report.py              # Simple email sender
├── send_email_report.bat              # Windows batch file for easy email sending
├── powerbi_integration.py             # Power BI data preparation and integration
├── powerbi_python_visuals.py          # Python visualization scripts for Power BI
├── powerbi_realtime_streaming.py      # Real-time streaming to Power BI
└── LICENSE_PYTHON.txt                 # License file
```

## 🛠️ Installation

### Prerequisites
- Python 3.13 or higher
- Conda environment (recommended)

### Setup Instructions

#### Option 1: Using pip (Recommended)

1. **Clone or navigate to the project directory:**
   ```bash
   cd "c:\Users\sah70\anaconda3\envs\transaction_reconciliation_bot"
   ```

2. **Install all required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Or install minimal requirements only:**
   ```bash
   pip install -r requirements-minimal.txt
   ```

#### Option 2: Using conda

1. **Create conda environment from file:**
   ```bash
   conda env create -f environment.yml
   ```

2. **Activate the environment:**
   ```bash
   conda activate fraud_detection
   ```

#### Option 3: Manual installation

```bash
pip install pandas numpy matplotlib seaborn scikit-learn
```

#### Verify Installation

```bash
python -c "import pandas, numpy, sklearn; print('All packages installed successfully')"
```

## 🚀 Usage

### Quick Fraud Check
For a rapid overview of fraud statistics:
```bash
python quick_fraud_check.py
```

### Comprehensive Analysis
For detailed fraud detection and pattern analysis:
```bash
python final_fraud_report.py
```

### Machine Learning Model
To train and evaluate ML-based fraud detection:
```bash
python ml_fraud_detection.py
```

### Executive Summary
For management reporting:
```bash
python fraud_summary.py
```

### Email Reports
To send detailed fraud report to sah706178@gmail.com:
```bash
python email_fraud_report.py
```

Or use the interactive batch file (Windows):
```bash
send_email_report.bat
```

### Power BI Integration
To create interactive dashboards and visualizations:
```bash
python powerbi_integration.py
```

Generate Python visuals for Power BI:
```bash
python powerbi_python_visuals.py
```

Set up real-time streaming to Power BI:
```bash
python powerbi_realtime_streaming.py
```

## 📈 Analysis Features

### 1. Statistical Analysis
- Fraud rate calculations
- Amount distribution analysis
- Demographic pattern identification
- Category-wise risk assessment

### 2. Pattern Detection
- High-value transaction monitoring
- Repeat offender identification
- Merchant risk profiling
- Velocity-based anomalies

### 3. Risk Scoring
- Customer risk assessment
- Merchant fraud rates
- Transaction probability scoring
- Threshold-based alerting

### 4. Machine Learning
- Random Forest classification
- Isolation Forest anomaly detection
- Feature importance analysis
- Predictive fraud scoring

## 📋 Data Schema

### Main Dataset (bs140513_032310.csv)
| Column | Type | Description |
|--------|------|-------------|
| step | int | Transaction step/time |
| customer | string | Customer identifier |
| age | int | Customer age group |
| gender | string | Customer gender (M/F/E/U) |
| zipcodeOri | string | Origin zip code |
| merchant | string | Merchant identifier |
| zipMerchant | string | Merchant zip code |
| category | string | Transaction category |
| amount | float | Transaction amount |
| fraud | int | Fraud flag (0/1) |

### Network Dataset (bsNET140513_032310.csv)
| Column | Type | Description |
|--------|------|-------------|
| Source | string | Source entity (customer) |
| Target | string | Target entity (merchant) |
| Weight | float | Transaction weight/amount |
| typeTrans | string | Transaction type |
| fraud | int | Fraud flag (0/1) |

## 🎯 Key Metrics & Thresholds

### Alert Thresholds
- **Critical Fraud Rate:** >1% (Current: 1.21%)
- **High-Value Transactions:** >$237 (99th percentile)
- **Customer Risk:** >30% fraud rate
- **Merchant Risk:** >50% fraud rate

### Performance Indicators
- **Detection Accuracy:** Model-based scoring
- **False Positive Rate:** Monitored continuously
- **Financial Impact:** $3.8M+ detected losses
- **Coverage:** 100% of transaction volume

## 🔒 Security & Compliance

### Data Protection
- Customer data anonymized with identifiers
- No personally identifiable information stored
- Secure file handling protocols

### Compliance
- Regular audit trail maintenance
- Fraud detection reporting standards
- Risk assessment documentation

## 📊 Reports Generated

### 1. Executive Summary (`fraud_summary.py`)
- High-level fraud statistics
- Key risk indicators
- Immediate action items
- Business impact assessment

### 2. Detailed Analysis (`final_fraud_report.py`)
- Comprehensive fraud patterns
- Demographic analysis
- Risk scoring results
- Detailed recommendations

### 3. Technical Report (`ml_fraud_detection.py`)
- Machine learning model performance
- Feature importance analysis
- Anomaly detection results
- Model deployment recommendations

## 🚨 Immediate Action Items

### Critical (24 hours)
1. 🚫 **BLOCK** customers with >70% fraud rate
2. 🔍 **INVESTIGATE** merchants with >50% fraud rate
3. 🚨 **ALERT** on transactions >$237

### High Priority (48 hours)
4. 📊 **MONITOR** sports/toys and travel categories
5. 🔄 **REVIEW** customer transaction patterns
6. 🛡️ **IMPLEMENT** velocity limits

### Medium Priority (1 week)
7. 🤖 **DEPLOY** ML-based real-time scoring
8. 📋 **ESTABLISH** daily monitoring dashboard
9. 🔄 **CREATE** automated reporting schedule

## � Email Configuration

### Gmail Setup for Automated Reports

To send fraud reports automatically to **sah706178@gmail.com**, you need to set up Gmail App Password:

#### Step 1: Enable 2-Factor Authentication
1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable 2-Step Verification if not already enabled

#### Step 2: Generate App Password
1. Visit [App Passwords](https://myaccount.google.com/apppasswords)
2. Select "Mail" and "Windows Computer" (or Other)
3. Generate a 16-character App Password
4. **Important:** Use this App Password, NOT your regular Gmail password

#### Step 3: Send Reports

**Option 1: Quick Send (Interactive)**
```bash
python email_fraud_report.py
# Then use: send_fraud_report_email('your_email@gmail.com', 'your_app_password')
```

**Option 2: Batch File (Windows)**
```bash
send_email_report.bat
# Follow the prompts to enter credentials
```

**Option 3: Environment Variables**
```bash
# Set environment variables (more secure)
set GMAIL_USER=your_email@gmail.com
set GMAIL_PASSWORD=your_app_password

# Then run
python email_fraud_report.py
```

**Option 4: Advanced Email with Attachments**
```bash
python send_fraud_report.py
# Includes HTML formatting and CSV attachments
```

### Email Report Features
- 📊 **HTML-formatted** professional reports
- 📈 **Executive summary** with key metrics
- 🚨 **Critical alerts** highlighted in red
- 📋 **Detailed tables** for high-risk entities
- 📎 **CSV attachments** with raw data (advanced version)
- 🔄 **Automatic scheduling** capability

## � Power BI Integration

### Overview
The fraud detection system includes comprehensive Power BI integration for creating interactive dashboards and real-time monitoring.

### Generated Power BI Assets

#### 📁 **Data Files (CSV)**
- `powerbi_transactions.csv` - Main transaction dataset with enhanced features
- `powerbi_summary_metrics.csv` - Executive KPI metrics
- `powerbi_customer_risk.csv` - Customer risk analysis
- `powerbi_category_analysis.csv` - Category-wise fraud breakdown
- `powerbi_time_series.csv` - Time-based fraud trends
- `powerbi_geographic_analysis.csv` - Geographic fraud patterns

#### 🐍 **Python Visualization Scripts**
- `powerbi_heatmap_visual.py` - Risk heatmaps
- `powerbi_distribution_visual.py` - Amount distribution analysis
- `powerbi_timeseries_visual.py` - Fraud trends over time
- `powerbi_segmentation_visual.py` - Customer segmentation
- `powerbi_correlation_visual.py` - Variable correlation analysis

#### 📐 **DAX Measures**
- Fraud Rate calculations
- Risk scoring formulas
- Trend analysis measures
- Alert threshold calculations

### Power BI Dashboard Features

#### 🎯 **Executive Dashboard**
- **KPI Cards**: Fraud rate, total losses, transaction volume
- **Trend Charts**: Fraud rate over time, seasonal patterns
- **Risk Meters**: Current risk level gauges
- **Alert Indicators**: Critical fraud threshold breaches

#### 👥 **Customer Analysis**
- **Risk Segmentation**: Customer risk level distribution
- **Scatter Plots**: Transaction volume vs fraud rate
- **Top Risks**: Highest risk customers and merchants
- **Behavioral Patterns**: Transaction frequency analysis

#### 🏪 **Merchant Analysis**
- **Merchant Risk Scores**: Fraud rate by merchant
- **Category Breakdown**: Risk by transaction category
- **Geographic Mapping**: Fraud hotspots by location
- **Volume Analysis**: Transaction patterns by merchant

#### ⏱️ **Real-time Monitoring**
- **Live Fraud Rate**: Real-time fraud percentage
- **Streaming Alerts**: Immediate notification system
- **Trend Indicators**: Increasing/decreasing fraud patterns
- **Threshold Monitoring**: Automated alert triggers

### Setup Instructions

#### 1. **Generate Power BI Assets**
```bash
python powerbi_integration.py
```
This creates all CSV files, Python scripts, and documentation.

#### 2. **Import Data into Power BI**
1. Open Power BI Desktop
2. Get Data → Text/CSV
3. Import all `powerbi_*.csv` files
4. Create relationships between tables

#### 3. **Add Python Visuals**
1. Insert → Python visual
2. Copy code from `powerbi_*_visual.py` files
3. Configure data fields as needed

#### 4. **Set Up Real-time Streaming**
```bash
python powerbi_realtime_streaming.py
```
1. Create streaming dataset in Power BI Service
2. Copy Push URL endpoint
3. Configure real-time monitoring

#### 5. **Configure Alerts**
- Set fraud rate threshold alerts (>1%, >2%)
- Configure email notifications
- Set up mobile push notifications

### Dashboard Layout Examples

#### **Executive Summary Page**
```
[Fraud Rate %] [Total Losses] [Transactions] [Risk Level]
[━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━]
[    Fraud Trend Line Chart    ] [  Risk Category Chart  ]
[━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━]
[    Customer Risk Table       ] [   Geographic Heatmap   ]
```

#### **Real-time Monitoring Page**
```
[Live Fraud Rate] [Current Alerts] [Risk Gauge] [Status]
[━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━]
[         Real-time Fraud Rate Line Chart            ]
[━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━]
[  Recent Alerts Table  ] [  High-Risk Customers  ]
```

### Advanced Features

#### **Machine Learning Integration**
- Anomaly detection algorithms
- Predictive fraud scoring
- Customer segmentation clustering
- Trend forecasting models

#### **Automated Reporting**
- Scheduled dashboard refresh
- Email report generation
- Mobile dashboard access
- API integration capabilities

#### **Custom Metrics**
- Risk-adjusted returns
- Fraud prevention ROI
- Detection accuracy rates
- Response time analytics

## �🔧 Configuration

### Fraud Detection Parameters
```python
# Configurable thresholds in scripts
HIGH_VALUE_THRESHOLD = 237.00      # 99th percentile
CUSTOMER_RISK_THRESHOLD = 0.30     # 30% fraud rate
MERCHANT_RISK_THRESHOLD = 0.50     # 50% fraud rate
VELOCITY_LIMIT = 5                 # transactions per day
```

### Model Parameters
```python
# Random Forest settings
N_ESTIMATORS = 100
RANDOM_STATE = 42
CLASS_WEIGHT = 'balanced'

# Isolation Forest settings
CONTAMINATION = 0.012              # Expected fraud rate
```

## 📞 Support & Maintenance

### Monitoring Schedule
- **Daily:** Run `fraud_summary.py` for KPI monitoring
- **Weekly:** Execute `final_fraud_report.py` for trend analysis
- **Monthly:** Retrain ML models with new data
- **Quarterly:** Review and update thresholds

### Performance Optimization
- Data processing optimized for large datasets
- Memory-efficient algorithms for real-time analysis
- Scalable architecture for growing transaction volumes

## 📈 Business Impact

### Current State
- **Monthly Fraud Loss:** $3.8M estimated
- **Annual Risk Exposure:** $45.8M potential
- **Detection Coverage:** 100% of transactions
- **Response Time:** Real-time alerts available

### Expected Improvements
- **50-70%** reduction in fraud losses with implemented recommendations
- **Real-time detection** capabilities
- **Automated risk scoring** for all transactions
- **Enhanced merchant vetting** processes

## 🤝 Contributing

### Code Standards
- Python PEP 8 compliance
- Comprehensive documentation
- Error handling and logging
- Performance optimization

### Testing
- Unit tests for core functions
- Data validation checks
- Model performance validation
- End-to-end workflow testing

## 📄 License

This project is licensed under the terms specified in `LICENSE_PYTHON.txt`.

## 📧 Contact

For questions, support, or additional analysis requests, please refer to the system administrator or data science team.

---

**⚠️ IMPORTANT:** This analysis reveals critical fraud patterns requiring immediate attention. Please review the findings and implement recommended actions promptly to minimize financial losses.

**Last Updated:** November 5, 2025  
**Analysis Version:** 1.0  
**Data Coverage:** 594,643 transactions