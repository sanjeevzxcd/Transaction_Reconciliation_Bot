"""
Email Issue Resolver for Fraud Detection System
===============================================
Comprehensive tool to diagnose and fix email issues
"""

import smtplib
import ssl
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

class EmailIssueFixer:
    def __init__(self):
        self.config_file = 'email_config.json'
        self.config = None
        self.load_configuration()
    
    def load_configuration(self):
        """Load email configuration"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
                print(f"✅ Configuration loaded from {self.config_file}")
            else:
                print(f"❌ Configuration file not found: {self.config_file}")
                self.config = None
        except Exception as e:
            print(f"❌ Error loading configuration: {str(e)}")
            self.config = None
    
    def diagnose_all_issues(self):
        """Comprehensive diagnosis of email issues"""
        print("🔍 COMPREHENSIVE EMAIL DIAGNOSIS")
        print("=" * 45)
        
        issues_found = []
        
        # 1. Check configuration file
        print("\n1. 📁 Configuration File Check:")
        if not self.config:
            issues_found.append("No email configuration file")
            print("   ❌ email_config.json not found or corrupted")
        else:
            print("   ✅ Configuration file exists and loaded")
            
            # Check required fields
            required_fields = ['email', 'password', 'recipient', 'smtp_server', 'smtp_port']
            missing_fields = [field for field in required_fields if field not in self.config]
            
            if missing_fields:
                issues_found.append(f"Missing configuration fields: {missing_fields}")
                print(f"   ❌ Missing fields: {missing_fields}")
            else:
                print("   ✅ All required configuration fields present")
        
        # 2. Check email credentials
        print("\n2. 🔐 Email Credentials Check:")
        if self.config:
            email = self.config.get('email', '')
            password = self.config.get('password', '')
            
            # Check email format
            if not email or '@gmail.com' not in email:
                issues_found.append("Invalid email address")
                print(f"   ❌ Email: {email} (should be Gmail)")
            else:
                print(f"   ✅ Email: {email}")
            
            # Check password
            if not password or len(password) < 10:
                issues_found.append("Invalid app password")
                print("   ❌ App password missing or too short")
            else:
                print("   ✅ App password configured")
        
        # 3. Test network connectivity
        print("\n3. 🌐 Network Connectivity Check:")
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            result = sock.connect_ex(('smtp.gmail.com', 587))
            sock.close()
            
            if result == 0:
                print("   ✅ Can connect to Gmail SMTP server")
            else:
                issues_found.append("Cannot connect to Gmail SMTP server")
                print("   ❌ Cannot connect to smtp.gmail.com:587")
        except Exception as e:
            issues_found.append(f"Network error: {str(e)}")
            print(f"   ❌ Network error: {str(e)}")
        
        # 4. Test SMTP authentication
        print("\n4. 🔓 SMTP Authentication Test:")
        if self.config and self.config.get('email') and self.config.get('password'):
            try:
                context = ssl.create_default_context()
                with smtplib.SMTP('smtp.gmail.com', 587) as server:
                    server.starttls(context=context)
                    server.login(self.config['email'], self.config['password'])
                print("   ✅ SMTP authentication successful")
            except smtplib.SMTPAuthenticationError:
                issues_found.append("SMTP authentication failed")
                print("   ❌ Authentication failed - check app password")
            except Exception as e:
                issues_found.append(f"SMTP error: {str(e)}")
                print(f"   ❌ SMTP error: {str(e)}")
        else:
            print("   ⏭️  Skipped (no credentials)")
        
        # 5. Summary
        print("\n" + "=" * 45)
        if issues_found:
            print(f"❌ {len(issues_found)} ISSUES FOUND:")
            for i, issue in enumerate(issues_found, 1):
                print(f"   {i}. {issue}")
        else:
            print("✅ NO ISSUES FOUND - Email system ready!")
        
        return issues_found
    
    def fix_common_issues(self):
        """Attempt to fix common email issues"""
        print("\n🔧 ATTEMPTING TO FIX COMMON ISSUES")
        print("=" * 40)
        
        issues = self.diagnose_all_issues()
        
        if not issues:
            print("✅ No issues to fix!")
            return True
        
        fixes_applied = []
        
        # Fix 1: Create configuration if missing
        if "No email configuration file" in str(issues):
            print("\n🔨 Fix 1: Creating email configuration...")
            try:
                config = {
                    "smtp_server": "smtp.gmail.com",
                    "smtp_port": 587,
                    "email": "sah567123890@gmail.com",
                    "password": "jifsftffdjmhwjus",
                    "recipient": "sah706178@gmail.com"
                }
                
                with open(self.config_file, 'w') as f:
                    json.dump(config, f, indent=2)
                
                self.config = config
                fixes_applied.append("Created email configuration file")
                print("   ✅ Configuration file created")
                
            except Exception as e:
                print(f"   ❌ Failed to create configuration: {str(e)}")
        
        # Fix 2: Update config.py to match JSON
        print("\n🔨 Fix 2: Updating config.py...")
        try:
            config_py_content = '''# Email Configuration for Automated Fraud Detection System
# ========================================================

# Gmail SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Your Email Credentials (CONFIGURED)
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

# EMAIL CONFIGURATION STATUS
EMAIL_CONFIGURED = True
EMAIL_TESTING_ENABLED = True
'''
            
            with open('config.py', 'w') as f:
                f.write(config_py_content)
            
            fixes_applied.append("Updated config.py with correct credentials")
            print("   ✅ config.py updated")
            
        except Exception as e:
            print(f"   ❌ Failed to update config.py: {str(e)}")
        
        print(f"\n✅ Applied {len(fixes_applied)} fixes:")
        for fix in fixes_applied:
            print(f"   • {fix}")
        
        return len(fixes_applied) > 0
    
    def send_test_email(self):
        """Send a comprehensive test email"""
        print("\n📧 SENDING TEST EMAIL")
        print("=" * 25)
        
        if not self.config:
            print("❌ No configuration available for testing")
            return False
        
        try:
            # Create test message
            msg = MIMEMultipart()
            msg['Subject'] = f"✅ Fraud Detection System - Email Test Successful - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            msg['From'] = self.config['email']
            msg['To'] = self.config['recipient']
            
            # HTML body
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h1 style="color: #28a745; text-align: center;">🎉 Email System Working!</h1>
                    
                    <div style="background-color: #d4edda; border: 1px solid #c3e6cb; border-radius: 5px; padding: 15px; margin: 20px 0;">
                        <h3 style="color: #155724; margin-top: 0;">✅ Email Configuration Successful</h3>
                        <p>Your fraud detection system email is now properly configured and working!</p>
                    </div>
                    
                    <h3>📊 Configuration Details:</h3>
                    <ul>
                        <li><strong>Sender:</strong> {self.config['email']}</li>
                        <li><strong>Recipient:</strong> {self.config['recipient']}</li>
                        <li><strong>SMTP Server:</strong> {self.config['smtp_server']}:{self.config['smtp_port']}</li>
                        <li><strong>Test Date:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                    </ul>
                    
                    <h3>🚀 What's Next:</h3>
                    <ol>
                        <li>✅ Email system is ready for fraud alerts</li>
                        <li>✅ Run fraud detection scripts to get reports</li>
                        <li>✅ Automated reports will be sent to this email</li>
                        <li>✅ Power BI datasets will be attached to reports</li>
                    </ol>
                    
                    <div style="background-color: #fff3cd; border: 1px solid #ffeaa7; border-radius: 5px; padding: 15px; margin: 20px 0;">
                        <h4 style="color: #856404; margin-top: 0;">🔍 Fraud Detection Features:</h4>
                        <ul>
                            <li>Adaptive CSV analysis (works with any file structure)</li>
                            <li>Machine learning anomaly detection</li>
                            <li>Power BI ready datasets</li>
                            <li>Professional HTML reports</li>
                            <li>Real-time fraud alerts</li>
                        </ul>
                    </div>
                    
                    <p style="text-align: center; margin-top: 30px;">
                        <em>Generated by Fraud Detection Email System</em><br>
                        <small>If you received this email, your fraud detection system is ready! 🎉</small>
                    </p>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            print(f"📤 Sending test email...")
            print(f"   From: {self.config['email']}")
            print(f"   To: {self.config['recipient']}")
            
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls(context=context)
                server.login(self.config['email'], self.config['password'])
                server.send_message(msg)
            
            print("✅ Test email sent successfully!")
            print(f"📬 Check {self.config['recipient']} for the test email")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send test email: {str(e)}")
            return False
    
    def run_complete_fix(self):
        """Run complete email issue resolution"""
        print("🛠️  EMAIL ISSUE RESOLVER")
        print("=" * 30)
        print("This tool will diagnose and fix email configuration issues.")
        print()
        
        # Step 1: Diagnose
        print("STEP 1: Diagnosing issues...")
        issues = self.diagnose_all_issues()
        
        if not issues:
            print("\n🎉 No issues found! Email system is working.")
            
            # Offer to send test email
            test_choice = input("\nSend test email to verify? (y/n): ").lower().strip()
            if test_choice == 'y':
                self.send_test_email()
            return True
        
        # Step 2: Fix issues
        print("\nSTEP 2: Fixing issues...")
        if self.fix_common_issues():
            print("\n✅ Issues fixed! Re-testing...")
            
            # Re-load configuration after fixes
            self.load_configuration()
            
            # Re-diagnose
            new_issues = self.diagnose_all_issues()
            
            if not new_issues:
                print("\n🎉 All issues resolved!")
                
                # Send test email
                test_choice = input("\nSend test email to confirm? (y/n): ").lower().strip()
                if test_choice == 'y':
                    return self.send_test_email()
                return True
            else:
                print(f"\n⚠️  {len(new_issues)} issues remain:")
                for issue in new_issues:
                    print(f"   • {issue}")
                print("\n💡 Manual intervention may be required.")
                return False
        else:
            print("\n❌ Could not automatically fix issues.")
            print("💡 Manual configuration may be required.")
            return False

def main():
    """Main function to run email issue resolver"""
    fixer = EmailIssueFixer()
    success = fixer.run_complete_fix()
    
    if success:
        print("\n🎉 EMAIL SYSTEM READY!")
        print("Your fraud detection system can now send automated reports.")
    else:
        print("\n❌ EMAIL ISSUES REMAIN")
        print("Please check the diagnostics above and fix manually.")
        print("💡 Try running: python quick_email_setup.py")

if __name__ == "__main__":
    main()