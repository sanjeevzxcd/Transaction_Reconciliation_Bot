"""
Automated Fraud Detection System - Quick Start Version
======================================================
Simplified version that uses config.py for easy configuration
Just update your email settings in config.py and run this script!
"""

from automated_fraud_detection_system import AutomatedFraudDetectionSystem
import config

def main():
    """Quick start version using config file"""
    
    print("🚀 Starting Automated Fraud Detection System...")
    print("=" * 60)
    
    # Email configuration from config file
    email_config = {
        'smtp_server': config.SMTP_SERVER,
        'smtp_port': config.SMTP_PORT,
        'email': config.SENDER_EMAIL,
        'password': config.SENDER_PASSWORD,
        'recipient': config.RECIPIENT_EMAIL
    }
    
    # Check if email is configured
    if email_config['email'] == "your_email@gmail.com":
        print("⚠️  WARNING: Please update your email configuration in config.py")
        print("   1. Edit config.py")
        print("   2. Update SENDER_EMAIL with your Gmail address")
        print("   3. Update SENDER_PASSWORD with your Gmail App Password")
        print("   4. Run this script again")
        return
    
    # Initialize the fraud detection system
    fraud_system = AutomatedFraudDetectionSystem(email_config)
    
    # File paths from config
    file1_path = config.FILE1_PATH
    file2_path = config.FILE2_PATH
    
    # Check if files exist
    import os
    if not os.path.exists(file1_path):
        print(f"❌ Error: File not found - {file1_path}")
        return
    
    if not os.path.exists(file2_path):
        print(f"❌ Error: File not found - {file2_path}")
        return
    
    print(f"📁 Input files:")
    print(f"   • {file1_path}")
    print(f"   • {file2_path}")
    print(f"📧 Email alerts will be sent to: {email_config['recipient']}")
    print()
    
    # Run the complete automated analysis
    success = fraud_system.run_complete_analysis(
        file1_path, 
        file2_path, 
        send_email=config.SEND_EMAIL_ALERTS
    )
    
    if success:
        print("\\n" + "=" * 60)
        print("🎉 SUCCESS! Automated fraud detection completed!")
        print("=" * 60)
        print("✅ What was accomplished:")
        print("   • Fraud detection analysis completed")
        print("   • Power BI CSV datasets generated")
        print("   • Email report sent with fraud alerts")
        print("   • Visualization charts created")
        print()
        print("📊 Power BI Integration:")
        print("   • Import the generated CSV files into Power BI")
        print("   • Create interactive fraud monitoring dashboards")
        print("   • Set up real-time fraud alerts")
        print()
        print("📧 Email Report:")
        print("   • Check your email for detailed fraud analysis")
        print("   • Review high-risk customers and categories")
        print("   • Download attached Power BI datasets")
        print("=" * 60)
    else:
        print("\\n❌ Automated fraud detection encountered errors")
        print("💡 Please check the error messages above and configuration")

if __name__ == "__main__":
    main()