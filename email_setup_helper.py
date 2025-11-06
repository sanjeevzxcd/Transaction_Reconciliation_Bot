"""
Email Setup and Troubleshooting Tool for Fraud Detection System
===============================================================
This script helps you configure and test email sending for the fraud detection system
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import getpass
import sys

class EmailSetupHelper:
    def __init__(self):
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        self.email = None
        self.password = None
        self.recipient = "sah706178@gmail.com"
    
    def get_email_credentials(self):
        """Interactive email credential collection"""
        print("=" * 60)
        print("📧 EMAIL SETUP FOR FRAUD DETECTION SYSTEM")
        print("=" * 60)
        print()
        print("🔐 Gmail App Password Setup Required:")
        print("   1. Go to Google Account Security Settings")
        print("   2. Enable 2-Factor Authentication (required)")
        print("   3. Generate an 'App Password' for 'Mail'")
        print("   4. Use the 16-character app password (not your regular password)")
        print()
        
        # Get email address
        while True:
            email = input("📧 Enter your Gmail address: ").strip()
            if "@gmail.com" in email:
                self.email = email
                break
            else:
                print("❌ Please enter a valid Gmail address (must contain @gmail.com)")
        
        # Get app password
        while True:
            print("\\n🔑 Enter your Gmail App Password:")
            print("   (16 characters, looks like: abcd efgh ijkl mnop)")
            password = getpass.getpass("App Password: ").strip().replace(" ", "")
            
            if len(password) >= 10:  # App passwords are usually 16 chars but allow some flexibility
                self.password = password
                break
            else:
                print("❌ App password seems too short. Please check and try again.")
        
        print(f"\\n✅ Email configured: {self.email}")
        print(f"✅ Recipient: {self.recipient}")
        
    def test_connection(self):
        """Test SMTP connection and authentication"""
        try:
            print("\\n🔍 Testing SMTP connection...")
            
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                print("✅ SMTP connection established")
                
                server.login(self.email, self.password)
                print("✅ Authentication successful")
                
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"❌ Authentication failed: {e}")
            print("💡 Troubleshooting steps:")
            print("   1. Verify you're using an App Password (not regular password)")
            print("   2. Check that 2-Factor Authentication is enabled")
            print("   3. Generate a new App Password if needed")
            return False
            
        except smtplib.SMTPException as e:
            print(f"❌ SMTP error: {e}")
            print("💡 Check your internet connection and Gmail settings")
            return False
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            print("💡 Check your internet connection")
            return False
    
    def send_test_email(self):
        """Send a test email to verify everything works"""
        try:
            print("\\n📤 Sending test email...")
            
            # Create test message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = "🧪 Fraud Detection System - Email Test"
            msg['From'] = self.email
            msg['To'] = self.recipient
            
            html_content = """
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
                <title>Email Test</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .success { background-color: #e8f5e8; border-left: 4px solid #4caf50; padding: 15px; }
                    .header { background-color: #4caf50; color: white; padding: 15px; text-align: center; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h2>✅ EMAIL CONFIGURATION SUCCESSFUL</h2>
                </div>
                <div class="success">
                    <h3>🎉 Congratulations!</h3>
                    <p>Your fraud detection system email configuration is working correctly.</p>
                    <ul>
                        <li><strong>Sender:</strong> """ + self.email + """</li>
                        <li><strong>Recipient:</strong> """ + self.recipient + """</li>
                        <li><strong>SMTP Server:</strong> """ + self.smtp_server + """</li>
                        <li><strong>Status:</strong> Ready for fraud alerts</li>
                    </ul>
                    <p><strong>Next Steps:</strong></p>
                    <ol>
                        <li>Update config.py with your email credentials</li>
                        <li>Run the fraud detection system</li>
                        <li>You'll receive professional fraud reports via email</li>
                    </ol>
                </div>
            </body>
            </html>
            """
            
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
                server.send_message(msg)
            
            print(f"✅ Test email sent successfully to {self.recipient}")
            print("📧 Check your inbox for the test message")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send test email: {e}")
            return False
    
    def update_config_file(self):
        """Update the config.py file with working credentials"""
        try:
            print("\\n📝 Updating config.py with your email settings...")
            
            config_content = f'''# Email Configuration for Automated Fraud Detection System
# ========================================================

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Your Email Credentials (CONFIGURED)
SENDER_EMAIL = "{self.email}"
SENDER_PASSWORD = "{self.password}"
RECIPIENT_EMAIL = "{self.recipient}"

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

# Status: EMAIL CONFIGURED AND TESTED ✅
# Ready to run: python run_fraud_detection.py
'''
            
            with open('config.py', 'w') as f:
                f.write(config_content)
            
            print("✅ config.py updated successfully")
            print("🚀 Your fraud detection system is now ready!")
            return True
            
        except Exception as e:
            print(f"❌ Error updating config.py: {e}")
            return False
    
    def run_setup(self):
        """Run the complete email setup process"""
        print("🚀 Starting email setup for fraud detection system...")
        
        # Step 1: Get credentials
        self.get_email_credentials()
        
        # Step 2: Test connection
        if not self.test_connection():
            print("\\n❌ Email setup failed at connection test")
            return False
        
        # Step 3: Send test email
        if not self.send_test_email():
            print("\\n❌ Email setup failed at test email")
            return False
        
        # Step 4: Update config
        if not self.update_config_file():
            print("\\n❌ Email setup failed at config update")
            return False
        
        print("\\n" + "=" * 60)
        print("🎉 EMAIL SETUP COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("✅ What was accomplished:")
        print("   • Gmail SMTP connection tested and working")
        print("   • Authentication verified with App Password")
        print("   • Test email sent successfully")
        print("   • config.py updated with working credentials")
        print()
        print("🚀 Next Steps:")
        print("   1. Run: python run_fraud_detection.py")
        print("   2. Your system will automatically send fraud alerts")
        print("   3. Check your email for professional fraud reports")
        print("=" * 60)
        
        return True

def main():
    """Main function to run email setup"""
    helper = EmailSetupHelper()
    success = helper.run_setup()
    
    if not success:
        print("\\n💡 Troubleshooting Tips:")
        print("   • Ensure 2-Factor Authentication is enabled on Gmail")
        print("   • Use App Password, not your regular Gmail password")
        print("   • Check your internet connection")
        print("   • Try generating a new App Password")
        print("\\n📖 For detailed Gmail App Password setup:")
        print("   https://support.google.com/accounts/answer/185833")

if __name__ == "__main__":
    main()