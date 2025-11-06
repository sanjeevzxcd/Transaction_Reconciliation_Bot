"""
Email Diagnostic Tool for Fraud Detection System
================================================
Diagnoses and fixes common email sending issues
"""

import smtplib
import ssl
import socket
import json
import os
from email.mime.text import MIMEText
import sys

class EmailDiagnostics:
    def __init__(self):
        self.config = self.load_email_config()
        if self.config:
            self.smtp_server = self.config.get('smtp_server', 'smtp.gmail.com')
            self.smtp_port = self.config.get('smtp_port', 587)
            self.email = self.config.get('email', '')
            self.password = self.config.get('password', '')
            self.recipient = self.config.get('recipient', 'sah706178@gmail.com')
        else:
            print("❌ No email configuration found!")
            self.smtp_server = 'smtp.gmail.com'
            self.smtp_port = 587
            self.email = ''
            self.password = ''
            self.recipient = 'sah706178@gmail.com'
    
    def load_email_config(self):
        """Load email configuration from JSON file"""
        try:
            config_file = 'email_config.json'
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    config = json.load(f)
                print(f"✅ Email configuration loaded from {config_file}")
                return config
            else:
                print(f"❌ Email configuration file not found: {config_file}")
                return None
        except Exception as e:
            print(f"❌ Error loading email config: {str(e)}")
            return None
        
    def check_configuration(self):
        """Check if email configuration is properly set"""
        print("🔍 CHECKING EMAIL CONFIGURATION")
        print("-" * 40)
        
        issues = []
        
        if not self.config:
            issues.append("❌ No email configuration file found")
            print("💡 Run: python quick_email_setup.py to configure")
            return issues
        
        # Check if placeholder values are still being used
        if self.email in ["your_email@gmail.com", "your_gmail_address@gmail.com", ""]:
            issues.append("❌ SENDER_EMAIL still contains placeholder value or is empty")
        else:
            print(f"✅ Sender email: {self.email}")
            
        if self.password in ["your_app_password", "your_16_char_app_password", "your_gmail_app_password_here", ""]:
            issues.append("❌ SENDER_PASSWORD still contains placeholder value or is empty")
        else:
            print("✅ App password configured")
            
        if not self.email.endswith("@gmail.com"):
            issues.append("❌ Email must be a Gmail address")
            
        if len(self.password) < 10:
            issues.append("❌ Password seems too short for an App Password (should be 16 characters)")
            
        print(f"✅ Recipient: {self.recipient}")
        print(f"✅ SMTP Server: {self.smtp_server}:{self.smtp_port}")
        
        if issues:
            print("\n⚠️  CONFIGURATION ISSUES FOUND:")
            for issue in issues:
                print(f"   {issue}")
            return False
        else:
            print("\\n✅ Configuration looks good!")
            return True
    
    def check_internet_connection(self):
        """Check internet connectivity"""
        print("\\n🌐 CHECKING INTERNET CONNECTION")
        print("-" * 40)
        
        try:
            # Test DNS resolution
            socket.gethostbyname('smtp.gmail.com')
            print("✅ DNS resolution working")
            
            # Test socket connection
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            result = sock.connect_ex((self.smtp_server, self.smtp_port))
            sock.close()
            
            if result == 0:
                print("✅ SMTP server reachable")
                return True
            else:
                print("❌ Cannot reach SMTP server")
                return False
                
        except socket.gaierror:
            print("❌ DNS resolution failed")
            return False
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False
    
    def test_smtp_authentication(self):
        """Test SMTP authentication"""
        print("\\n🔐 TESTING SMTP AUTHENTICATION")
        print("-" * 40)
        
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                print("✅ Connected to SMTP server")
                
                server.starttls(context=context)
                print("✅ TLS encryption enabled")
                
                server.login(self.email, self.password)
                print("✅ Authentication successful")
                
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"❌ Authentication failed: {e}")
            print("\\n💡 Common causes:")
            print("   • Using regular password instead of App Password")
            print("   • 2-Factor Authentication not enabled")
            print("   • App Password expired or revoked")
            return False
            
        except smtplib.SMTPException as e:
            print(f"❌ SMTP error: {e}")
            return False
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def test_email_sending(self):
        """Test actual email sending"""
        print("\\n📤 TESTING EMAIL SENDING")
        print("-" * 40)
        
        try:
            # Create simple test message
            msg = MIMEText("Email diagnostic test successful!", 'plain')
            msg['Subject'] = "🔧 Fraud Detection System - Diagnostic Test"
            msg['From'] = self.email
            msg['To'] = self.recipient
            
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email, self.password)
                server.send_message(msg)
            
            print(f"✅ Test email sent to {self.recipient}")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False
    
    def run_full_diagnostics(self):
        """Run complete email diagnostics"""
        print("=" * 60)
        print("🔧 EMAIL DIAGNOSTICS FOR FRAUD DETECTION SYSTEM")
        print("=" * 60)
        
        all_passed = True
        
        # Test 1: Configuration
        if not self.check_configuration():
            all_passed = False
            print("\\n🛠️  FIX: Run 'python email_setup_helper.py' to configure email")
        
        # Test 2: Internet connection
        if not self.check_internet_connection():
            all_passed = False
            print("\\n🛠️  FIX: Check your internet connection and firewall settings")
        
        # Test 3: Authentication (only if config is good)
        if self.email != "your_email@gmail.com":
            if not self.test_smtp_authentication():
                all_passed = False
                print("\\n🛠️  FIX: Verify Gmail App Password and 2FA settings")
        
        # Test 4: Email sending (only if auth works)
        if all_passed and self.email != "your_email@gmail.com":
            if not self.test_email_sending():
                all_passed = False
        
        # Final report
        print("\\n" + "=" * 60)
        if all_passed:
            print("🎉 ALL EMAIL TESTS PASSED!")
            print("✅ Your fraud detection system email is ready to use")
            print("🚀 Run: python run_fraud_detection.py")
        else:
            print("⚠️  EMAIL ISSUES DETECTED")
            print("❌ Please fix the issues above before running fraud detection")
            
            if self.email == "your_email@gmail.com":
                print("\\n🔧 QUICK FIX:")
                print("   Run: python email_setup_helper.py")
        
        print("=" * 60)
        
        return all_passed

def main():
    """Main diagnostic function"""
    try:
        diagnostics = EmailDiagnostics()
        diagnostics.run_full_diagnostics()
    except Exception as e:
        print(f"❌ Diagnostic error: {e}")
        print("💡 This usually means config.py has issues")
        print("🔧 Run: python email_setup_helper.py")

if __name__ == "__main__":
    main()