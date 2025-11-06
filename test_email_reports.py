"""
Quick Email Report Test
======================
Test fraud detection email functionality
"""

import json
import os
from datetime import datetime

def test_email_fraud_report():
    """Test the email fraud report functionality"""
    print("📧 TESTING EMAIL FRAUD REPORT FUNCTIONALITY")
    print("=" * 50)
    
    # Check configuration
    if not os.path.exists('email_config.json'):
        print("❌ email_config.json not found")
        return False
    
    with open('email_config.json', 'r') as f:
        config = json.load(f)
    
    print(f"✅ Configuration loaded")
    print(f"   From: {config['email']}")
    print(f"   To: {config['recipient']}")
    
    # Import and test email fraud report
    try:
        from email_fraud_report import send_fraud_report_email
        
        print(f"\n📊 Sending fraud report...")
        
        # Send report with default CSV file
        success = send_fraud_report_email('bs140513_032310.csv')
        
        if success:
            print(f"\n🎉 SUCCESS!")
            print(f"✅ Fraud report email sent to {config['recipient']}")
            print(f"📧 Check your email for the report")
            return True
        else:
            print(f"\n❌ FAILED!")
            print(f"❌ Could not send fraud report email")
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        return False

def test_complete_automation():
    """Test the complete fraud automation system"""
    print(f"\n🚀 TESTING COMPLETE FRAUD AUTOMATION")
    print("=" * 45)
    
    try:
        from complete_fraud_automation import CompleteFraudAutomation
        
        # Initialize automation with email enabled
        automation = CompleteFraudAutomation(
            files=['bs140513_032310.csv'],
            enable_email=True,
            enable_powerbi=True
        )
        
        print(f"✅ Automation system initialized")
        print(f"📊 Testing with bs140513_032310.csv")
        
        # Run analysis (this should send email)
        results = automation.run_complete_analysis()
        
        if results.get('email_sent', False):
            print(f"🎉 SUCCESS! Complete automation email sent")
            return True
        else:
            print(f"⚠️  Automation ran but email status unclear")
            return False
            
    except Exception as e:
        print(f"❌ Automation test error: {str(e)}")
        return False

if __name__ == "__main__":
    print(f"🔧 EMAIL REPORT TESTING SUITE")
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Test 1: Direct email fraud report
    test1_success = test_email_fraud_report()
    
    # Test 2: Complete automation system
    test2_success = test_complete_automation()
    
    print(f"\n" + "=" * 50)
    print(f"TEST SUMMARY")
    print("=" * 50)
    print(f"📧 Email Fraud Report: {'✅ PASS' if test1_success else '❌ FAIL'}")
    print(f"🚀 Complete Automation: {'✅ PASS' if test2_success else '❌ FAIL'}")
    
    if test1_success and test2_success:
        print(f"\n🎉 ALL TESTS PASSED!")
        print(f"✅ Email reporting is fully functional")
        print(f"📧 Check sah706178@gmail.com for reports")
    elif test1_success:
        print(f"\n✅ BASIC EMAIL WORKING")
        print(f"📧 Direct fraud reports are functional")
    else:
        print(f"\n❌ EMAIL ISSUES DETECTED")
        print(f"🔧 Run email_troubleshooter.py for diagnosis")