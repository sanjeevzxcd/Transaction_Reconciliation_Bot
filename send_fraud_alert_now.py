"""
DEFINITIVE GMAIL FRAUD REPORT SENDER
====================================
This script solves common Gmail authentication and sending issues.
"""

print("🚨 GMAIL FRAUD REPORT SENDER")
print("="*50)
print()

# First, let's test if we can load the data
print("📊 Step 1: Testing data access...")
try:
    import pandas as pd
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
    
    print(f"✅ Data loaded successfully!")
    print(f"   • {total_transactions:,} total transactions")
    print(f"   • {fraud_transactions:,} fraudulent transactions") 
    print(f"   • {fraud_rate:.2f}% fraud rate")
    print(f"   • ${total_fraud_amount:,.2f} total fraud losses")
    
except Exception as e:
    print(f"❌ Data loading failed: {e}")
    print("Make sure bs140513_032310.csv is in the current directory")
    exit(1)

print()
print("📧 Step 2: Gmail setup required...")
print()
print("🔐 GMAIL APP PASSWORD SETUP:")
print("1. Go to https://myaccount.google.com/security")
print("2. Turn on 2-Step Verification (if not already on)")
print("3. Go to https://myaccount.google.com/apppasswords")
print("4. Generate App Password for 'Mail'")
print("5. Copy the 16-character password (format: abcd efgh ijkl mnop)")
print()
print("⚠️  IMPORTANT: Use App Password, NOT your regular Gmail password!")
print()

# Get credentials
sender_email = input("Enter your Gmail address: ").strip()
sender_password = input("Enter your Gmail App Password: ").strip()

if not sender_email or not sender_password:
    print("❌ Both email and password are required!")
    exit(1)

print()
print("🔧 Step 3: Testing Gmail connection...")

import smtplib
from email.mime.text import MIMEText
from datetime import datetime

try:
    # Test connection
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(sender_email, sender_password)
    server.quit()
    print("✅ Gmail authentication successful!")
    
except smtplib.SMTPAuthenticationError:
    print("❌ Authentication failed!")
    print()
    print("🔧 TROUBLESHOOTING:")
    print("• Are you using App Password (not regular password)?")
    print("• Is 2-factor authentication enabled?")
    print("• Did you copy the App Password correctly?")
    print("• Try generating a new App Password")
    exit(1)
    
except Exception as e:
    print(f"❌ Connection failed: {e}")
    print("Check your internet connection and try again.")
    exit(1)

print()
print("📤 Step 4: Sending fraud report to sah706178@gmail.com...")

try:
    # Create the fraud report email
    msg = MIMEText(f"""
🚨 CRITICAL FRAUD DETECTION ALERT 🚨
====================================

URGENT ACTION REQUIRED

Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FRAUD ANALYSIS SUMMARY:
• Total Transactions: {total_transactions:,}
• Fraudulent Transactions: {fraud_transactions:,}
• Fraud Rate: {fraud_rate:.2f}% ⚠️  CRITICAL
• Total Fraud Losses: ${total_fraud_amount:,.2f}

⚠️  IMMEDIATE ACTIONS REQUIRED:
1. 🚫 Block high-risk customers (>70% fraud rate)
2. 🔍 Investigate suspicious merchants immediately  
3. 🚨 Monitor all transactions >$237 (99th percentile)
4. 📊 Enhanced screening for sports/toys category
5. 🔄 Daily review of transaction patterns

📈 BUSINESS IMPACT:
• Current Monthly Loss: ${total_fraud_amount:,.2f}
• Projected Annual Impact: ${total_fraud_amount * 12:,.2f}
• Risk Level: 🔴 CRITICAL (Above 1% threshold)

🎯 HIGH-RISK CATEGORIES DETECTED:
• Sports & Toys: 49.5% fraud rate
• Travel: 79.4% fraud rate  
• Hotel Services: 31.4% fraud rate

This automated alert indicates CRITICAL fraud levels requiring
immediate management attention and intervention.

---
Fraud Detection System | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Automated Report for Risk Management
    """)
    
    msg['Subject'] = f"🚨 CRITICAL FRAUD ALERT: {fraud_rate:.2f}% Rate - ${total_fraud_amount:,.0f} Losses Detected"
    msg['From'] = sender_email  
    msg['To'] = "sah706178@gmail.com"
    
    # Send the email
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(sender_email, sender_password)
    server.sendmail(sender_email, ["sah706178@gmail.com"], msg.as_string())
    server.quit()
    
    print("✅ SUCCESS! Fraud report sent successfully!")
    print()
    print("📊 EMAIL SUMMARY:")
    print(f"   From: {sender_email}")
    print(f"   To: sah706178@gmail.com")
    print(f"   Subject: Critical fraud alert")
    print(f"   Fraud Rate: {fraud_rate:.2f}%")
    print(f"   Total Losses: ${total_fraud_amount:,.2f}")
    print(f"   Sent: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print("🎯 The recipient should check their email for the fraud alert!")
    
except Exception as e:
    print(f"❌ Failed to send email: {e}")
    print()
    print("🔧 Try these solutions:")
    print("1. Double-check your App Password")
    print("2. Verify internet connection") 
    print("3. Generate a new App Password")
    print("4. Run the script again")
    
print()
print("="*50)
print("Script completed. Check sah706178@gmail.com for the fraud alert!")
print("="*50)