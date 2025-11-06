"""
Email Status Check - Quick verification of email system
=======================================================
"""

import json
import os
import smtplib
import ssl
from datetime import datetime

def check_email_status():
    """Quick check of email system status"""
    print("📧 EMAIL SYSTEM STATUS CHECK")
    print("=" * 35)
    
    status = {
        'config_file': False,
        'credentials': False,
        'smtp_connection': False,
        'authentication': False
    }
    
    # Check 1: Configuration file
    config_file = 'email_config.json'
    if os.path.exists(config_file):
        status['config_file'] = True
        print("✅ Configuration file: EXISTS")
        
        # Load and check credentials
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            if all(key in config for key in ['email', 'password', 'recipient']):
                status['credentials'] = True
                print("✅ Email credentials: CONFIGURED")
                print(f"   📧 From: {config['email']}")
                print(f"   📧 To: {config['recipient']}")
                
                # Test SMTP connection
                try:
                    context = ssl.create_default_context()
                    with smtplib.SMTP('smtp.gmail.com', 587) as server:
                        server.starttls(context=context)
                        status['smtp_connection'] = True
                        print("✅ SMTP connection: SUCCESS")
                        
                        # Test authentication
                        server.login(config['email'], config['password'])
                        status['authentication'] = True
                        print("✅ Authentication: SUCCESS")
                        
                except smtplib.SMTPAuthenticationError:
                    print("❌ Authentication: FAILED")
                except Exception as e:
                    print(f"❌ SMTP connection: FAILED ({str(e)})")
            else:
                print("❌ Email credentials: INCOMPLETE")
        except Exception as e:
            print(f"❌ Configuration loading: FAILED ({str(e)})")
    else:
        print("❌ Configuration file: MISSING")
    
    # Summary
    print("\n" + "=" * 35)
    working_components = sum(status.values())
    total_components = len(status)
    
    if working_components == total_components:
        print("🎉 EMAIL SYSTEM: FULLY OPERATIONAL")
        print("✅ Ready to send fraud detection reports!")
    else:
        print(f"⚠️  EMAIL SYSTEM: {working_components}/{total_components} WORKING")
        print("❌ Some issues remain - check diagnostics above")
    
    return working_components == total_components

if __name__ == "__main__":
    check_email_status()