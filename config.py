# Email Configuration for Automated Fraud Detection System
# ========================================================

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Your Email Credentials (UPDATE THESE WITH YOUR DETAILS)
# IMPORTANT: Use your actual Gmail address and App Password
SENDER_EMAIL = "sah567123890@gmail.com"           # Fraud detection sender
SENDER_PASSWORD = "jifsftffdjmhwjus"              # Gmail App Password
RECIPIENT_EMAIL = "sah706178@gmail.com"           # Fraud alerts recipient

# File Paths for Transaction Data
FILE1_PATH = "bs140513_032310.csv"
FILE2_PATH = "bsNET140513_032310.csv"

# Fraud Detection Parameters
FRAUD_AMOUNT_THRESHOLD_PERCENTILE = 95  # Top 5% of amounts flagged
FRAUD_ZSCORE_THRESHOLD = 3             # Z-score threshold for anomaly detection
ISOLATION_FOREST_CONTAMINATION = 0.1   # Expected fraud rate for anomaly detection

# Power BI Integration
GENERATE_POWERBI_FILES = True
CREATE_VISUALIZATIONS = True
SEND_EMAIL_ALERTS = True

# Advanced Settings
HIGH_RISK_CUSTOMER_THRESHOLD = 50      # Fraud rate % to flag customers as high-risk
TOP_RISK_CATEGORIES_COUNT = 5          # Number of top risk categories to report
CHART_DPI = 300                        # Chart resolution for email attachments

# GMAIL APP PASSWORD SETUP INSTRUCTIONS:
# =====================================
# 1. Go to: https://myaccount.google.com/security
# 2. Enable "2-Step Verification" (required)
# 3. Click "App passwords" 
# 4. Select "Mail" and generate password
# 5. Copy the 16-character password (ignore spaces)
# 6. Update SENDER_PASSWORD above with this password
# 7. Update SENDER_EMAIL with your Gmail address
# 8. Save this file and run: python run_fraud_detection.py

# TEST EMAIL CONFIGURATION:
# =========================
# Run: python email_diagnostics.py (to test your setup)
# Run: python email_setup_helper.py (for guided setup)
