"""
GMAIL SETUP AND TROUBLESHOOTING GUIDE
=====================================

This script helps you set up and test Gmail email sending for fraud reports.
"""

def show_setup_instructions():
    print("🔐 GMAIL SETUP INSTRUCTIONS")
    print("="*50)
    print()
    print("Step 1: Enable 2-Factor Authentication")
    print("   • Go to: https://myaccount.google.com/security")
    print("   • Click '2-Step Verification' and follow setup")
    print()
    print("Step 2: Generate App Password")
    print("   • Go to: https://myaccount.google.com/apppasswords")
    print("   • Select 'Mail' and 'Windows Computer'")
    print("   • Copy the 16-character password (e.g., 'abcd efgh ijkl mnop')")
    print()
    print("Step 3: Use App Password")
    print("   • DO NOT use your regular Gmail password")
    print("   • USE the 16-character App Password instead")
    print()
    print("⚠️  COMMON MISTAKES:")
    print("   ❌ Using regular password instead of App Password")
    print("   ❌ Not enabling 2-factor authentication first")
    print("   ❌ Copying App Password incorrectly")
    print()

def test_credentials():
    """Interactive credential testing"""
    import smtplib
    
    print("🧪 CREDENTIAL TESTING")
    print("="*30)
    
    email = input("Enter your Gmail address: ").strip()
    password = input("Enter your App Password: ").strip()
    
    if not email or not password:
        print("❌ Both email and password are required!")
        return False
    
    print(f"\\n🔧 Testing connection for: {email}")
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email, password)
        server.quit()
        print("✅ SUCCESS! Credentials are working!")
        return True, email, password
    except smtplib.SMTPAuthenticationError:
        print("❌ AUTHENTICATION FAILED!")
        print("\\n🔧 Troubleshooting:")
        print("   1. Double-check your App Password")
        print("   2. Make sure 2FA is enabled")
        print("   3. Generate a new App Password if needed")
        return False, None, None
    except Exception as e:
        print(f"❌ CONNECTION ERROR: {e}")
        return False, None, None

def send_fraud_report_now(email, password):
    """Send fraud report immediately"""
    try:
        # Import required modules
        import pandas as pd
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        from datetime import datetime
        import smtplib
        
        print("📊 Loading fraud data...")
        df = pd.read_csv('bs140513_032310.csv')
        
        # Clean data
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            if col in df.columns:
                df[col] = df[col].str.strip("'")
        
        # Calculate key metrics
        total_transactions = len(df)
        fraud_transactions = df['fraud'].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        total_fraud_amount = df[df['fraud'] == 1]['amount'].sum()
        
        print("📧 Creating email...")
        
        # Create email
        msg = MIMEMultipart()
        msg['From'] = email
        msg['To'] = "sah706178@gmail.com"
        msg['Subject'] = f"🚨 URGENT: Fraud Alert - {fraud_rate:.2f}% Fraud Rate Detected"
        
        # Email body
        body = f"""
CRITICAL FRAUD DETECTION ALERT
==============================

Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🚨 IMMEDIATE ATTENTION REQUIRED 🚨

FRAUD SUMMARY:
• Total Transactions: {total_transactions:,}
• Fraudulent Transactions: {fraud_transactions:,}  
• Fraud Rate: {fraud_rate:.2f}% (CRITICAL - Above 1%)
• Total Fraud Losses: ${total_fraud_amount:,.2f}

⚠️  IMMEDIATE ACTIONS REQUIRED:
1. Block high-risk customers (>70% fraud rate)
2. Investigate suspicious merchants
3. Monitor high-value transactions (>$237)
4. Enhanced screening for sports/toys category

📈 BUSINESS IMPACT:
• Monthly Loss Estimate: ${total_fraud_amount:,.2f}
• Annual Risk Exposure: ${total_fraud_amount * 12:,.2f}
• Risk Level: {'🔴 CRITICAL' if fraud_rate > 1 else '🟡 HIGH'}

This is an automated fraud detection alert from your transaction analysis system.
Please take immediate action to prevent further losses.

---
Fraud Detection System v1.0
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        print("📤 Sending email to sah706178@gmail.com...")
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email, password)
        server.sendmail(email, ["sah706178@gmail.com"], msg.as_string())
        server.quit()
        
        print("✅ SUCCESS! Fraud report sent successfully!")
        print(f"📊 Summary: {fraud_rate:.2f}% fraud rate, ${total_fraud_amount:,.2f} losses")
        return True
        
    except FileNotFoundError:
        print("❌ ERROR: bs140513_032310.csv file not found!")
        print("Make sure you're in the correct directory.")
        return False
    except Exception as e:
        print(f"❌ ERROR sending email: {e}")
        return False

def main():
    """Main interactive function"""
    print("\\n" + "="*60)
    print("FRAUD REPORT EMAIL SETUP & TESTING")
    print("="*60)
    
    while True:
        print("\\nWhat would you like to do?")
        print("1. Show Gmail setup instructions")
        print("2. Test my Gmail credentials")
        print("3. Send fraud report now")
        print("4. Exit")
        
        choice = input("\\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            show_setup_instructions()
            
        elif choice == '2':
            success, email, password = test_credentials()
            if success:
                send_now = input("\\nCredentials work! Send fraud report now? (y/n): ").lower()
                if send_now == 'y':
                    send_fraud_report_now(email, password)
                    
        elif choice == '3':
            print("\\n📧 Enter your Gmail credentials:")
            email = input("Gmail address: ").strip()
            password = input("App Password: ").strip()
            send_fraud_report_now(email, password)
            
        elif choice == '4':
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()