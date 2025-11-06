"""
Fraud Monitoring Quick Start
============================
Easy setup and management of fraud monitoring automation
"""

import os
import sys
import subprocess
import json
from datetime import datetime

def check_requirements():
    """Check if all required components are available"""
    print("🔍 Checking Fraud Monitoring Requirements")
    print("=" * 45)
    
    checks = {
        'Python': sys.executable,
        'Email Config': 'email_config.json',
        'Fraud Scripts': ['quick_fraud_check.py', 'email_fraud_report.py', 'detailed_fraud_report.py'],
        'Data Files': ['bs140513_032310.csv', 'bsNET140513_032310.csv'],
        'Scheduler Script': 'fraud_monitoring_scheduler.py',
        'Windows Tasks': 'windows_task_setup.py'
    }
    
    passed = 0
    total = 0
    
    for check_name, requirement in checks.items():
        total += 1
        
        if check_name == 'Python':
            if os.path.exists(requirement):
                print(f"✅ {check_name}: {requirement}")
                passed += 1
            else:
                print(f"❌ {check_name}: Not found")
                
        elif check_name == 'Email Config':
            if os.path.exists(requirement):
                try:
                    with open(requirement, 'r') as f:
                        config = json.load(f)
                    if all(key in config for key in ['email', 'password', 'recipient']):
                        print(f"✅ {check_name}: Configured")
                        passed += 1
                    else:
                        print(f"❌ {check_name}: Incomplete configuration")
                except:
                    print(f"❌ {check_name}: Invalid configuration")
            else:
                print(f"❌ {check_name}: Not found")
                
        elif check_name in ['Fraud Scripts', 'Data Files']:
            missing = [f for f in requirement if not os.path.exists(f)]
            if not missing:
                print(f"✅ {check_name}: All files present")
                passed += 1
            else:
                print(f"❌ {check_name}: Missing {missing}")
                
        elif isinstance(requirement, str):
            if os.path.exists(requirement):
                print(f"✅ {check_name}: Available")
                passed += 1
            else:
                print(f"❌ {check_name}: Not found")
    
    print(f"\n📊 Requirements Check: {passed}/{total} PASSED")
    
    if passed == total:
        print("🎉 All requirements met!")
        return True
    else:
        print("⚠️  Some requirements missing - setup may fail")
        return False

def setup_python_scheduler():
    """Setup Python-based scheduler"""
    print("\n🐍 Setting up Python Scheduler")
    print("-" * 35)
    
    try:
        # Install required package
        print("📦 Installing schedule package...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'schedule'], 
                      capture_output=True, check=True)
        
        # Test import
        import schedule
        print("✅ Schedule package available")
        
        # Create configuration if it doesn't exist
        config_file = 'fraud_monitoring_schedule.json'
        if not os.path.exists(config_file):
            print("📝 Creating default configuration...")
            from fraud_monitoring_scheduler import FraudMonitoringScheduler
            scheduler = FraudMonitoringScheduler()
            # Configuration is created automatically
            print(f"✅ Configuration created: {config_file}")
        
        print("✅ Python scheduler ready")
        return True
        
    except Exception as e:
        print(f"❌ Python scheduler setup failed: {e}")
        return False

def setup_windows_tasks():
    """Setup Windows Task Scheduler"""
    print("\n🪟 Setting up Windows Task Scheduler")
    print("-" * 40)
    
    try:
        from windows_task_setup import WindowsTaskScheduler
        
        scheduler = WindowsTaskScheduler()
        success = scheduler.setup_default_tasks()
        
        if success:
            print("✅ Windows tasks created successfully")
            return True
        else:
            print("⚠️  Some Windows tasks may have failed")
            return False
            
    except Exception as e:
        print(f"❌ Windows task setup failed: {e}")
        return False

def show_management_options():
    """Show management options for the user"""
    print("\n🎛️  FRAUD MONITORING MANAGEMENT OPTIONS")
    print("=" * 50)
    
    print("\n📋 Available Commands:")
    
    print("\n🐍 Python Scheduler:")
    print("   python fraud_monitoring_scheduler.py start    # Start scheduler")
    print("   python fraud_monitoring_scheduler.py list     # List schedules")
    print("   python fraud_monitoring_scheduler.py run --task daily_report")
    
    print("\n🪟 Windows Task Scheduler:")
    print("   python windows_task_setup.py list             # List Windows tasks")
    print("   python windows_task_setup.py delete-all       # Remove all tasks")
    print("   taskschd.msc                                   # Open Task Scheduler GUI")
    
    print("\n📧 Manual Testing:")
    print("   python email_fraud_report.py                  # Send fraud report now")
    print("   python test_email_reports.py                  # Test email system")
    print("   python email_troubleshooter.py               # Diagnose email issues")
    
    print("\n📊 Direct Analysis:")
    print("   python quick_fraud_check.py                   # Quick analysis")
    print("   python detailed_fraud_report.py              # Detailed analysis")
    print("   python complete_fraud_automation.py          # Full automation")

def create_startup_batch_file():
    """Create a batch file for easy startup"""
    batch_content = f"""@echo off
echo Starting Fraud Monitoring System...
echo.

cd /d "{os.getcwd()}"

echo Checking system status...
python fraud_monitoring_quick_start.py status

echo.
echo Starting Python scheduler...
python fraud_monitoring_scheduler.py start

pause
"""
    
    batch_file = 'start_fraud_monitoring.bat'
    with open(batch_file, 'w') as f:
        f.write(batch_content)
    
    print(f"✅ Created startup batch file: {batch_file}")
    return batch_file

def show_status():
    """Show current status of fraud monitoring system"""
    print("📊 FRAUD MONITORING SYSTEM STATUS")
    print("=" * 40)
    
    # Check email system
    try:
        subprocess.run([sys.executable, 'email_status_check.py'], 
                      capture_output=True, check=True)
        print("✅ Email System: Operational")
    except:
        print("❌ Email System: Issues detected")
    
    # Check Python scheduler
    if os.path.exists('fraud_monitoring_schedule.json'):
        print("✅ Python Scheduler: Configured")
    else:
        print("❌ Python Scheduler: Not configured")
    
    # Check Windows tasks
    try:
        from windows_task_setup import WindowsTaskScheduler
        scheduler = WindowsTaskScheduler()
        # This will show if tasks exist
        scheduler.list_fraud_tasks()
    except:
        print("⚠️  Windows Tasks: Unknown status")
    
    # Check data files
    data_files = ['bs140513_032310.csv', 'bsNET140513_032310.csv']
    available_files = [f for f in data_files if os.path.exists(f)]
    
    if available_files:
        print(f"✅ Data Files: {len(available_files)} available")
    else:
        print("❌ Data Files: No data files found")

def main():
    """Main quick start function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Fraud Monitoring Quick Start')
    parser.add_argument('action', choices=['setup', 'status', 'help'], 
                       help='Action to perform')
    parser.add_argument('--python-only', action='store_true',
                       help='Setup Python scheduler only (skip Windows tasks)')
    parser.add_argument('--windows-only', action='store_true',
                       help='Setup Windows tasks only (skip Python scheduler)')
    
    args = parser.parse_args()
    
    print("🔍 FRAUD MONITORING QUICK START")
    print("=" * 35)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if args.action == 'setup':
        print("\n🚀 Setting up Fraud Monitoring Automation")
        
        # Check requirements
        if not check_requirements():
            print("\n❌ Requirements check failed. Please fix issues before continuing.")
            return False
        
        success = True
        
        # Setup Python scheduler
        if not args.windows_only:
            if not setup_python_scheduler():
                success = False
        
        # Setup Windows tasks
        if not args.python_only:
            if not setup_windows_tasks():
                success = False
        
        # Create batch file
        if success:
            batch_file = create_startup_batch_file()
            
            print(f"\n🎉 SETUP COMPLETE!")
            print(f"✅ Fraud monitoring automation is ready")
            
            show_management_options()
            
            print(f"\n🚀 QUICK START:")
            print(f"   Double-click: {batch_file}")
            print(f"   Or run: python fraud_monitoring_scheduler.py start")
            
        else:
            print(f"\n⚠️  SETUP INCOMPLETE")
            print(f"Some components failed to setup. Check errors above.")
    
    elif args.action == 'status':
        show_status()
        
    elif args.action == 'help':
        show_management_options()

if __name__ == "__main__":
    main()