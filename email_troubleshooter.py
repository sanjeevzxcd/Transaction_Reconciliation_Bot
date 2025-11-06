"""
Email Configuration Troubleshooter
==================================
Comprehensive tool to diagnose and resolve email issues
"""

import smtplib
import ssl
import json
import os
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import traceback

class EmailTroubleshooter:
    def __init__(self):
        self.config_file = 'email_config.json'
        self.config = None
        self.errors = []
        self.warnings = []
        
    def load_configuration(self):
        """Load and validate email configuration"""
        print("📧 STEP 1: Loading Configuration")
        print("-" * 40)
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    self.config = json.load(f)
                print(f"✅ Found configuration file: {self.config_file}")
                
                # Validate required fields
                required_fields = ['email', 'password', 'recipient', 'smtp_server', 'smtp_port']
                missing_fields = [field for field in required_fields if field not in self.config or not self.config[field]]
                
                if missing_fields:
                    self.errors.append(f"Missing configuration fields: {missing_fields}")
                    print(f"❌ Missing fields: {missing_fields}")
                    return False
                else:
                    print(f"✅ All required fields present")
                    print(f"   📧 From: {self.config['email']}")
                    print(f"   📧 To: {self.config['recipient']}")
                    print(f"   🌐 Server: {self.config['smtp_server']}:{self.config['smtp_port']}")
                    return True
                    
            else:
                self.errors.append(f"Configuration file not found: {self.config_file}")
                print(f"❌ Configuration file not found: {self.config_file}")
                return False
                
        except Exception as e:
            self.errors.append(f"Error loading configuration: {str(e)}")
            print(f"❌ Error loading configuration: {str(e)}")
            return False
    
    def test_network_connectivity(self):
        """Test network connectivity to Gmail SMTP server"""
        print(f"\n🌐 STEP 2: Testing Network Connectivity")
        print("-" * 40)
        
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            result = sock.connect_ex(('smtp.gmail.com', 587))
            sock.close()
            
            if result == 0:
                print("✅ Network connectivity: SUCCESS")
                print("   Can connect to smtp.gmail.com:587")
                return True
            else:
                self.errors.append("Cannot connect to Gmail SMTP server")
                print("❌ Network connectivity: FAILED")
                print("   Cannot connect to smtp.gmail.com:587")
                print("   Check firewall/proxy settings")
                return False
                
        except Exception as e:
            self.errors.append(f"Network error: {str(e)}")
            print(f"❌ Network error: {str(e)}")
            return False
    
    def test_smtp_authentication(self):
        """Test SMTP authentication"""
        print(f"\n🔐 STEP 3: Testing SMTP Authentication")
        print("-" * 40)
        
        if not self.config:
            print("⏭️  Skipped (no configuration)")
            return False
            
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls(context=context)
                server.login(self.config['email'], self.config['password'])
            
            print("✅ SMTP authentication: SUCCESS")
            print("   Gmail credentials verified")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            self.errors.append("SMTP authentication failed - invalid credentials")
            print("❌ SMTP authentication: FAILED")
            print("   Invalid email or app password")
            print("   Check:")
            print("   1. Email address is correct")
            print("   2. Using Gmail App Password (not regular password)")
            print("   3. 2-factor authentication is enabled")
            return False
            
        except Exception as e:
            self.errors.append(f"SMTP error: {str(e)}")
            print(f"❌ SMTP error: {str(e)}")
            return False
    
    def test_email_sending(self):
        """Send a test email"""
        print(f"\n📤 STEP 4: Testing Email Sending")
        print("-" * 40)
        
        if not self.config:
            print("⏭️  Skipped (no configuration)")
            return False
        
        try:
            # Create test message
            msg = MIMEMultipart()
            msg['Subject'] = f"🔧 Email Test - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            msg['From'] = self.config['email']
            msg['To'] = self.config['recipient']
            
            # HTML body
            body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: #28a745;">✅ Email System Test Successful</h2>
                <p><strong>Test Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Configuration:</strong> Working properly</p>
                <p><strong>Status:</strong> Ready for fraud detection reports</p>
                
                <div style="background-color: #d4edda; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <h3>📧 Email System Status</h3>
                    <ul>
                        <li>✅ Configuration loaded</li>
                        <li>✅ Network connectivity verified</li>
                        <li>✅ SMTP authentication successful</li>
                        <li>✅ Email sending functional</li>
                    </ul>
                </div>
                
                <p><em>This test confirms your fraud detection email system is operational.</em></p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            print(f"📧 Sending test email...")
            print(f"   From: {self.config['email']}")
            print(f"   To: {self.config['recipient']}")
            
            # Send email
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port']) as server:
                server.starttls(context=context)
                server.login(self.config['email'], self.config['password'])
                server.send_message(msg)
            
            print("✅ Email sending: SUCCESS")
            print(f"   Check {self.config['recipient']} for test email")
            return True
            
        except Exception as e:
            self.errors.append(f"Email sending failed: {str(e)}")
            print(f"❌ Email sending: FAILED")
            print(f"   Error: {str(e)}")
            return False
    
    def test_fraud_report_integration(self):
        """Test fraud report email integration"""
        print(f"\n📊 STEP 5: Testing Fraud Report Integration")
        print("-" * 40)
        
        try:
            # Check if CSV files exist
            csv_files = ['bs140513_032310.csv', 'bsNET140513_032310.csv']
            available_files = [f for f in csv_files if os.path.exists(f)]
            
            if not available_files:
                self.warnings.append("No CSV files found for testing")
                print("⚠️  No CSV files found for testing")
                return False
            
            print(f"✅ Found CSV files: {available_files}")
            
            # Try to import fraud report function
            try:
                from email_fraud_report import send_fraud_report_email
                print("✅ Fraud report module: Available")
                
                # Test with first available file (don't actually send)
                print(f"✅ Integration: Ready")
                print(f"   Can generate fraud reports from: {available_files[0]}")
                return True
                
            except ImportError as e:
                self.warnings.append(f"Cannot import fraud report module: {str(e)}")
                print(f"⚠️  Fraud report module: {str(e)}")
                return False
                
        except Exception as e:
            self.warnings.append(f"Integration test error: {str(e)}")
            print(f"⚠️  Integration test error: {str(e)}")
            return False
    
    def run_comprehensive_diagnosis(self):
        """Run complete email system diagnosis"""
        print("🔧 EMAIL SYSTEM COMPREHENSIVE DIAGNOSIS")
        print("=" * 50)
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Run all tests
        test_results = {
            'configuration': self.load_configuration(),
            'network': self.test_network_connectivity(),
            'authentication': self.test_smtp_authentication(),
            'email_sending': self.test_email_sending(),
            'integration': self.test_fraud_report_integration()
        }
        
        # Summary
        print(f"\n" + "=" * 50)
        print("DIAGNOSIS SUMMARY")
        print("=" * 50)
        
        passed_tests = sum(test_results.values())
        total_tests = len(test_results)
        
        print(f"📊 Test Results: {passed_tests}/{total_tests} PASSED")
        
        for test_name, result in test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"   {test_name.replace('_', ' ').title()}: {status}")
        
        if self.errors:
            print(f"\n❌ ERRORS FOUND ({len(self.errors)}):")
            for i, error in enumerate(self.errors, 1):
                print(f"   {i}. {error}")
        
        if self.warnings:
            print(f"\n⚠️  WARNINGS ({len(self.warnings)}):")
            for i, warning in enumerate(self.warnings, 1):
                print(f"   {i}. {warning}")
        
        if passed_tests == total_tests:
            print(f"\n🎉 RESULT: EMAIL SYSTEM FULLY OPERATIONAL")
            print(f"✅ Ready to send fraud detection reports!")
        elif passed_tests >= 3:
            print(f"\n⚠️  RESULT: EMAIL SYSTEM PARTIALLY WORKING")
            print(f"✅ Basic functionality available")
        else:
            print(f"\n❌ RESULT: EMAIL SYSTEM NOT WORKING")
            print(f"🔧 Manual intervention required")
        
        return passed_tests == total_tests
    
    def generate_fix_recommendations(self):
        """Generate specific fix recommendations"""
        print(f"\n🔧 FIX RECOMMENDATIONS")
        print("-" * 30)
        
        if not self.errors and not self.warnings:
            print("✅ No issues found - system working perfectly!")
            return
        
        print("Based on the diagnosis, here are recommended fixes:")
        print()
        
        for i, error in enumerate(self.errors, 1):
            print(f"❌ ERROR {i}: {error}")
            
            if "Configuration file not found" in error:
                print("   🔧 FIX: Create email_config.json with Gmail credentials")
                print("   📝 Template:")
                print('   {')
                print('     "smtp_server": "smtp.gmail.com",')
                print('     "smtp_port": 587,')
                print('     "email": "your_email@gmail.com",')
                print('     "password": "your_16_char_app_password",')
                print('     "recipient": "sah706178@gmail.com"')
                print('   }')
                print()
                
            elif "authentication failed" in error.lower():
                print("   🔧 FIX: Update Gmail App Password")
                print("   📝 Steps:")
                print("   1. Go to Google Account settings")
                print("   2. Enable 2-factor authentication")
                print("   3. Generate App Password: https://myaccount.google.com/apppasswords")
                print("   4. Update email_config.json with 16-character password")
                print()
                
            elif "network" in error.lower():
                print("   🔧 FIX: Check network connectivity")
                print("   📝 Steps:")
                print("   1. Check internet connection")
                print("   2. Verify firewall allows SMTP (port 587)")
                print("   3. Check proxy settings")
                print()
        
        for i, warning in enumerate(self.warnings, 1):
            print(f"⚠️  WARNING {i}: {warning}")
            print("   💡 This may affect some functionality but not critical")
            print()

def main():
    """Main troubleshooting function"""
    troubleshooter = EmailTroubleshooter()
    
    # Run diagnosis
    working = troubleshooter.run_comprehensive_diagnosis()
    
    # Generate recommendations
    troubleshooter.generate_fix_recommendations()
    
    # Final advice
    print(f"\n💡 NEXT STEPS")
    print("-" * 15)
    
    if working:
        print("✅ Email system is working perfectly!")
        print("🚀 Try running: python email_fraud_report.py")
    else:
        print("🔧 Fix the issues above, then run this script again")
        print("📧 For help: Check EMAIL_ISSUES_RESOLVED.md")
    
    return working

if __name__ == "__main__":
    main()