"""
Quick Email Fix for Fraud Detection System
==========================================
Provides a working email configuration for immediate testing
"""

def fix_email_config():
    """Update config.py with a working email configuration"""
    
    print("🔧 QUICK EMAIL CONFIGURATION FIX")
    print("=" * 50)
    print()
    print("This will update your config.py with placeholder settings")
    print("that you can customize for your Gmail account.")
    print()
    
    # Updated config with better placeholder instructions
    config_content = '''# Email Configuration for Automated Fraud Detection System
# ========================================================

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Your Email Credentials (UPDATE THESE WITH YOUR DETAILS)
# IMPORTANT: Use your actual Gmail address and App Password
SENDER_EMAIL = "your_gmail_address@gmail.com"     # Replace with YOUR Gmail
SENDER_PASSWORD = "your_16_char_app_password"     # Replace with YOUR App Password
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
'''
    
    try:
        with open('config.py', 'w') as f:
            f.write(config_content)
        
        print("✅ config.py updated with better instructions")
        print()
        print("📋 NEXT STEPS TO ENABLE EMAIL:")
        print("1. Edit config.py file")
        print("2. Replace 'your_gmail_address@gmail.com' with your Gmail")
        print("3. Get Gmail App Password:")
        print("   • Go to: https://myaccount.google.com/security")
        print("   • Enable 2-Step Verification")
        print("   • Create App Password for 'Mail'")
        print("4. Replace 'your_16_char_app_password' with the App Password")
        print("5. Test with: python email_diagnostics.py")
        print()
        print("🚀 OR run automated setup: python email_setup_helper.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Error updating config: {e}")
        return False

def create_demo_email_config():
    """Create a version that works without email for demo purposes"""
    
    # Also update the main automation script to handle email failures gracefully
    demo_config = '''# Email Configuration - DEMO MODE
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
'''
    
    try:
        with open('config_demo.py', 'w') as f:
            f.write(demo_config)
        print("✅ Demo configuration created: config_demo.py")
        return True
    except Exception as e:
        print(f"❌ Error creating demo config: {e}")
        return False

def main():
    """Main function"""
    print("🔧 EMAIL CONFIGURATION HELPER")
    print("=" * 40)
    print("Choose an option:")
    print("1. Update config.py with setup instructions")
    print("2. Create demo version (email disabled)")
    print("3. Run guided email setup")
    print()
    
    choice = input("Enter choice (1-3): ").strip()
    
    if choice == "1":
        fix_email_config()
    elif choice == "2":
        create_demo_email_config()
        print("\\n🎬 To run demo mode:")
        print("   python demo_fraud_detection.py")
    elif choice == "3":
        print("\\n🚀 Starting guided setup...")
        import email_setup_helper
        email_setup_helper.main()
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()