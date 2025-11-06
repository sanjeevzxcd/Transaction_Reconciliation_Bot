# Email Configuration - DEMO MODE
# ===============================

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Demo Mode - Email Disabled
SENDER_EMAIL = "demo_mode_disabled"
SENDER_PASSWORD = "demo_mode_disabled"
RECIPIENT_EMAIL = "sah706178@gmail.com"

# File Paths for Transaction Data
FILE1_PATH = "bs140513_032310.csv"
FILE2_PATH = "bsNET140513_032310.csv"

# Fraud Detection Parameters
FRAUD_AMOUNT_THRESHOLD_PERCENTILE = 95
FRAUD_ZSCORE_THRESHOLD = 3
ISOLATION_FOREST_CONTAMINATION = 0.1

# Power BI Integration
GENERATE_POWERBI_FILES = True
CREATE_VISUALIZATIONS = True
SEND_EMAIL_ALERTS = False  # DISABLED FOR DEMO

# Advanced Settings
HIGH_RISK_CUSTOMER_THRESHOLD = 50
TOP_RISK_CATEGORIES_COUNT = 5
CHART_DPI = 300

# DEMO MODE: Email sending is disabled
# To enable email alerts:
# 1. Run: python email_setup_helper.py
# 2. Or manually update email settings above
