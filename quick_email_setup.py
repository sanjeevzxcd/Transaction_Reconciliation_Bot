"""
Quick Email Configuration for Fraud Detection System
===================================================
Run this script to quickly configure email settings
"""

import json
import getpass

def quick_email_setup():
    """Quick email setup with hardcoded sender/recipient"""
    print("🚀 QUICK EMAIL SETUP FOR FRAUD DETECTION")
    print("=" * 45)
    print("📧 Sender: sah567123890@gmail.com")
    print("📬 Recipient: sah706178@gmail.com")
    print()
    
    print("🔐 GMAIL APP PASSWORD REQUIRED")
    print("To get your App Password:")
    print("1. Go to myaccount.google.com")
    print("2. Security → 2-Step Verification (enable if not done)")
    print("3. Security → App passwords")
    print("4. Select 'Mail' and 'Other (custom name)'")
    print("5. Enter 'Fraud Detection' as name")
    print("6. Copy the 16-character password")
    print()
    
    # Get app password
    app_password = getpass.getpass("Enter Gmail App Password for sah567123890@gmail.com: ").strip().replace(' ', '')
    
    if not app_password:
        print("❌ App password is required!")
        return False
    
    # Create configuration
    config = {
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "email": "sah567123890@gmail.com",
        "password": app_password,
        "recipient": "sah706178@gmail.com"
    }
    
    # Save configuration
    try:
        with open('email_config.json', 'w') as f:
            json.dump(config, f, indent=2)
        
        print("✅ Email configuration saved!")
        print("🎉 Fraud detection system can now send emails!")
        
        # Test the configuration
        test_choice = input("\nTest email configuration now? (y/n): ").lower().strip()
        if test_choice == 'y':
            test_email_config(config)
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving configuration: {str(e)}")
        return False

def test_email_config(config):
    """Test email configuration"""
    try:
        import smtplib
        import ssl
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        print("🔍 Testing email configuration...")
        
        # Test connection
        context = ssl.create_default_context()
        with smtplib.SMTP(config['smtp_server'], config['smtp_port']) as server:
            server.starttls(context=context)
            server.login(config['email'], config['password'])
            
            # Send test email
            msg = MIMEMultipart()
            msg['Subject'] = "🔍 Fraud Detection System - Email Test"
            msg['From'] = config['email']
            msg['To'] = config['recipient']
            
            body = """
            <html>
            <body>
                <h2>✅ Email Configuration Successful!</h2>
                <p>Your fraud detection system is now configured to send automated reports.</p>
                <p><strong>Configuration:</strong></p>
                <ul>
                    <li>Sender: {}</li>
                    <li>Recipient: {}</li>
                    <li>Server: {} (Port {})</li>
                </ul>
                <p>🎉 You will now receive automated fraud detection reports!</p>
            </body>
            </html>
            """.format(config['email'], config['recipient'], config['smtp_server'], config['smtp_port'])
            
            msg.attach(MIMEText(body, 'html'))
            server.send_message(msg)
        
        print(f"✅ Test email sent successfully to {config['recipient']}")
        print("📧 Check your inbox for the test email!")
        return True
        
    except Exception as e:
        print(f"❌ Email test failed: {str(e)}")
        print("🔧 Common issues:")
        print("   • Wrong app password")
        print("   • 2FA not enabled")
        print("   • Network/firewall issues")
        return False

if __name__ == "__main__":
    quick_email_setup()