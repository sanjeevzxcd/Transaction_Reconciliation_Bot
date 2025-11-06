"""
QUICK FIX: Gmail Fraud Report Sender
====================================
This script provides immediate solutions for common Gmail sending issues.
"""

import smtplib
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

def diagnose_email_issues():
    """Diagnose common email sending issues"""
    print("🔍 DIAGNOSING EMAIL ISSUES...")
    print("="*40)
    
    # Check 1: CSV file exists
    try:
        df = pd.read_csv('bs140513_032310.csv')
        print("✅ CSV file found and readable")
    except FileNotFoundError:
        print("❌ bs140513_032310.csv not found!")
        print("   Solution: Make sure you're in the correct directory")
        return False
    except Exception as e:
        print(f"❌ CSV reading error: {e}")
        return False
    
    # Check 2: Required libraries
    try:
        import smtplib
        from email.mime.text import MIMEText
        print("✅ Email libraries available")
    except ImportError as e:
        print(f"❌ Missing email libraries: {e}")
        return False
    
    print("✅ All checks passed - ready to send email")
    return True

def send_fraud_alert_simple():
    """Send a simple fraud alert with manual credentials"""
    
    if not diagnose_email_issues():
        return False
    
    print("\\n📧 GMAIL CREDENTIALS NEEDED")
    print("IMPORTANT: Use App Password, NOT regular password!")
    print("Get App Password: https://myaccount.google.com/apppasswords")
    print()
    
    sender_email = input("Your Gmail address: ").strip()
    sender_password = input("Your Gmail App Password: ").strip()
    
    if not sender_email or not sender_password:
        print("❌ Both email and password required!")
        return False
    
    try:
        print("\\n📊 Loading fraud data...")
        df = pd.read_csv('bs140513_032310.csv')
        
        # Clean data
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            if col in df.columns:
                df[col] = df[col].str.strip("'")
        
        # Calculate statistics
        total_transactions = len(df)
        fraud_transactions = df['fraud'].sum()
        fraud_rate = (fraud_transactions / total_transactions) * 100
        total_fraud_amount = df[df['fraud'] == 1]['amount'].sum()
        
        print(f"📈 Fraud Analysis Complete:")
        print(f"   • {fraud_transactions:,} fraudulent transactions")
        print(f"   • {fraud_rate:.2f}% fraud rate")
        print(f"   • ${total_fraud_amount:,.2f} total losses")
        
        print("\\n🔧 Testing Gmail connection...")
        
        # Test connection first
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.quit()
        print("✅ Gmail connection successful!")
        
        print("\\n📧 Creating fraud alert email...")
        
        # Create message
        msg = MIMEText(f"""
CRITICAL FRAUD DETECTION ALERT
==============================

🚨 URGENT ACTION REQUIRED 🚨

Fraud Analysis Results:
• Total Transactions: {total_transactions:,}
• Fraudulent Transactions: {fraud_transactions:,}
• Fraud Rate: {fraud_rate:.2f}% (CRITICAL)
• Total Fraud Losses: ${total_fraud_amount:,.2f}

⚠️  IMMEDIATE ACTIONS:
1. Review high-risk customers immediately
2. Investigate suspicious merchant activity  
3. Implement enhanced monitoring
4. Block accounts with >70% fraud rate

📈 Business Impact:
• Monthly Loss Estimate: ${total_fraud_amount:,.2f}
• Risk Level: {'🔴 CRITICAL' if fraud_rate > 1 else '🟡 HIGH'}

Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This is an automated fraud detection alert.
Please take immediate action to prevent further losses.

---
Fraud Detection System
        """)
        
        msg['Subject'] = f"🚨 CRITICAL: {fraud_rate:.2f}% Fraud Rate Detected - Immediate Action Required"
        msg['From'] = sender_email
        msg['To'] = "sah706178@gmail.com"
        
        print("📤 Sending fraud alert to sah706178@gmail.com...")
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, ["sah706178@gmail.com"], msg.as_string())
        server.quit()
        
        print("✅ SUCCESS! Fraud alert sent successfully!")
        print(f"\\n📊 Email Summary:")
        print(f"   • From: {sender_email}")
        print(f"   • To: sah706178@gmail.com")
        print(f"   • Subject: Critical fraud alert")
        print(f"   • Fraud Rate: {fraud_rate:.2f}%")
        print(f"   • Total Losses: ${total_fraud_amount:,.2f}")
        
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print("\\n❌ AUTHENTICATION FAILED!")
        print("🔧 Solutions:")
        print("1. Enable 2-factor authentication on Gmail")
        print("2. Generate App Password: https://myaccount.google.com/apppasswords")
        print("3. Use App Password instead of regular password")
        print("4. Make sure email address is correct")
        print(f"\\nError details: {e}")
        return False
        
    except smtplib.SMTPException as e:
        print(f"\\n❌ SMTP ERROR: {e}")
        print("🔧 Solutions:")
        print("1. Check internet connection")
        print("2. Verify Gmail SMTP settings")
        print("3. Try again in a few minutes")
        return False
        
    except Exception as e:
        print(f"\\n❌ UNEXPECTED ERROR: {e}")
        print("🔧 Solutions:")
        print("1. Check all file paths")
        print("2. Verify CSV data format")
        print("3. Restart the script")
        return False

def quick_troubleshoot():
    """Quick troubleshooting for common issues"""
    print("🔧 QUICK TROUBLESHOOTING GUIDE")
    print("="*40)
    print()
    print("❌ AUTHENTICATION FAILED?")
    print("   • Using regular password instead of App Password")
    print("   • Solution: Generate App Password at https://myaccount.google.com/apppasswords")
    print()
    print("❌ FILE NOT FOUND?")
    print("   • Wrong directory or missing CSV file")
    print("   • Solution: Run script from fraud detection folder")
    print()
    print("❌ CONNECTION FAILED?")
    print("   • Network or firewall issues")
    print("   • Solution: Check internet connection")
    print()
    print("❌ STILL NOT WORKING?")
    print("   • Try the interactive setup: python gmail_setup_guide.py")
    print("   • Use the troubleshooting script: python email_troubleshoot.py")

if __name__ == "__main__":
    print("\\n" + "="*60)
    print("FRAUD REPORT EMAIL - QUICK FIX")
    print("="*60)
    
    print("\\nWhat would you like to do?")
    print("1. Send fraud report now (with guidance)")
    print("2. Show troubleshooting guide")
    print("3. Test basic email functionality")
    
    choice = input("\\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        send_fraud_alert_simple()
    elif choice == '2':
        quick_troubleshoot()
    elif choice == '3':
        diagnose_email_issues()
    else:
        print("Invalid choice. Running fraud report sender...")
        send_fraud_alert_simple()