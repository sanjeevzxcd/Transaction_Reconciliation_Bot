"""
Automated Fraud Monitoring Scheduler
====================================
Comprehensive scheduling system for regular fraud detection monitoring
"""

import schedule
import time
import subprocess
import os
import json
import logging
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import sys

class FraudMonitoringScheduler:
    def __init__(self, config_file='fraud_monitoring_schedule.json'):
        self.config_file = config_file
        self.setup_logging()
        self.config = self.load_configuration()
        self.running = False
        
    def setup_logging(self):
        """Setup logging for scheduler activities"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('fraud_monitoring.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_configuration(self):
        """Load scheduling configuration"""
        default_config = {
            "schedules": {
                "hourly_monitoring": {
                    "enabled": True,
                    "interval": "hourly",
                    "script": "quick_fraud_check.py",
                    "files": ["bs140513_032310.csv"],
                    "email_alerts": True,
                    "threshold_fraud_rate": 2.0
                },
                "daily_report": {
                    "enabled": True,
                    "interval": "daily",
                    "time": "09:00",
                    "script": "email_fraud_report.py",
                    "files": ["bs140513_032310.csv", "bsNET140513_032310.csv"],
                    "email_alerts": True
                },
                "weekly_analysis": {
                    "enabled": True,
                    "interval": "weekly",
                    "day": "monday",
                    "time": "08:00",
                    "script": "detailed_fraud_report.py",
                    "files": ["bs140513_032310.csv"],
                    "email_alerts": True,
                    "generate_powerbi": True
                },
                "monthly_summary": {
                    "enabled": True,
                    "interval": "monthly",
                    "day": 1,
                    "time": "07:00",
                    "script": "complete_fraud_automation.py",
                    "files": ["bs140513_032310.csv"],
                    "email_alerts": True,
                    "generate_powerbi": True,
                    "generate_executive_report": True
                }
            },
            "email_settings": {
                "config_file": "email_config.json",
                "admin_email": "sah706178@gmail.com",
                "alert_on_errors": True
            },
            "working_directory": os.getcwd(),
            "python_executable": sys.executable
        }
        
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                # Merge with defaults
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
            else:
                config = default_config
                self.save_configuration(config)
            
            return config
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
            return default_config
    
    def save_configuration(self, config=None):
        """Save configuration to file"""
        if config is None:
            config = self.config
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
            self.logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            self.logger.error(f"Error saving configuration: {e}")
    
    def send_alert_email(self, subject, message, is_error=False):
        """Send alert email to admin"""
        try:
            # Load email configuration
            email_config_file = self.config.get('email_settings', {}).get('config_file', 'email_config.json')
            
            if not os.path.exists(email_config_file):
                self.logger.warning(f"Email config file not found: {email_config_file}")
                return False
            
            with open(email_config_file, 'r') as f:
                email_config = json.load(f)
            
            # Create message
            msg = MIMEMultipart()
            msg['Subject'] = f"🔍 Fraud Monitoring Alert: {subject}"
            msg['From'] = email_config['email']
            msg['To'] = self.config['email_settings']['admin_email']
            
            # HTML body
            alert_type = "ERROR" if is_error else "INFO"
            color = "#dc3545" if is_error else "#007bff"
            
            html_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px;">
                    <h2 style="color: {color};">🔍 Fraud Monitoring System Alert</h2>
                    <p><strong>Alert Type:</strong> {alert_type}</p>
                    <p><strong>Timestamp:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><strong>Subject:</strong> {subject}</p>
                </div>
                
                <div style="margin: 20px 0; padding: 15px; background-color: #ffffff; border-left: 4px solid {color};">
                    <h3>Message:</h3>
                    <pre style="white-space: pre-wrap;">{message}</pre>
                </div>
                
                <div style="margin-top: 20px; padding: 10px; background-color: #f1f3f4; border-radius: 4px;">
                    <small>Automated Fraud Monitoring System - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html_body, 'html'))
            
            # Send email
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['email'], email_config['password'])
                server.send_message(msg)
            
            self.logger.info(f"Alert email sent: {subject}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send alert email: {e}")
            return False
    
    def run_fraud_script(self, schedule_name, schedule_config):
        """Run a fraud detection script"""
        try:
            self.logger.info(f"Starting scheduled task: {schedule_name}")
            
            script = schedule_config['script']
            files = schedule_config.get('files', [])
            working_dir = self.config['working_directory']
            python_exe = self.config['python_executable']
            
            # Prepare command
            script_path = os.path.join(working_dir, script)
            
            if not os.path.exists(script_path):
                error_msg = f"Script not found: {script_path}"
                self.logger.error(error_msg)
                if schedule_config.get('email_alerts', False):
                    self.send_alert_email(f"Script Error - {schedule_name}", error_msg, is_error=True)
                return False
            
            # Run script
            start_time = datetime.now()
            
            # Change to working directory
            original_dir = os.getcwd()
            os.chdir(working_dir)
            
            try:
                # Run the Python script
                result = subprocess.run(
                    [python_exe, script],
                    capture_output=True,
                    text=True,
                    timeout=1800  # 30 minutes timeout
                )
                
                end_time = datetime.now()
                duration = end_time - start_time
                
                if result.returncode == 0:
                    success_msg = f"""
Scheduled task completed successfully!

Task: {schedule_name}
Script: {script}
Duration: {duration}
Files processed: {', '.join(files) if files else 'Default'}

Output:
{result.stdout[-1000:] if result.stdout else 'No output'}
"""
                    self.logger.info(f"Task {schedule_name} completed successfully in {duration}")
                    
                    if schedule_config.get('email_alerts', False):
                        self.send_alert_email(f"Task Completed - {schedule_name}", success_msg)
                    
                    return True
                else:
                    error_msg = f"""
Scheduled task failed!

Task: {schedule_name}
Script: {script}
Duration: {duration}
Return code: {result.returncode}

Error output:
{result.stderr[-1000:] if result.stderr else 'No error output'}

Standard output:
{result.stdout[-500:] if result.stdout else 'No output'}
"""
                    self.logger.error(f"Task {schedule_name} failed with return code {result.returncode}")
                    
                    if schedule_config.get('email_alerts', False):
                        self.send_alert_email(f"Task Failed - {schedule_name}", error_msg, is_error=True)
                    
                    return False
                    
            finally:
                os.chdir(original_dir)
                
        except subprocess.TimeoutExpired:
            error_msg = f"Task {schedule_name} timed out after 30 minutes"
            self.logger.error(error_msg)
            if schedule_config.get('email_alerts', False):
                self.send_alert_email(f"Task Timeout - {schedule_name}", error_msg, is_error=True)
            return False
            
        except Exception as e:
            error_msg = f"Unexpected error in task {schedule_name}: {str(e)}"
            self.logger.error(error_msg)
            if schedule_config.get('email_alerts', False):
                self.send_alert_email(f"Task Error - {schedule_name}", error_msg, is_error=True)
            return False
    
    def setup_schedules(self):
        """Setup all scheduled tasks"""
        self.logger.info("Setting up fraud monitoring schedules...")
        
        for schedule_name, schedule_config in self.config['schedules'].items():
            if not schedule_config.get('enabled', False):
                self.logger.info(f"Skipping disabled schedule: {schedule_name}")
                continue
            
            interval = schedule_config['interval']
            
            if interval == 'hourly':
                schedule.every().hour.do(self.run_fraud_script, schedule_name, schedule_config)
                self.logger.info(f"Scheduled hourly task: {schedule_name}")
                
            elif interval == 'daily':
                time_str = schedule_config.get('time', '09:00')
                schedule.every().day.at(time_str).do(self.run_fraud_script, schedule_name, schedule_config)
                self.logger.info(f"Scheduled daily task: {schedule_name} at {time_str}")
                
            elif interval == 'weekly':
                day = schedule_config.get('day', 'monday')
                time_str = schedule_config.get('time', '08:00')
                getattr(schedule.every(), day).at(time_str).do(self.run_fraud_script, schedule_name, schedule_config)
                self.logger.info(f"Scheduled weekly task: {schedule_name} on {day} at {time_str}")
                
            elif interval == 'monthly':
                # For monthly, we'll check daily and run on the specified day
                day = schedule_config.get('day', 1)
                time_str = schedule_config.get('time', '07:00')
                schedule.every().day.at(time_str).do(self.check_monthly_task, schedule_name, schedule_config, day)
                self.logger.info(f"Scheduled monthly task: {schedule_name} on day {day} at {time_str}")
    
    def check_monthly_task(self, schedule_name, schedule_config, target_day):
        """Check if it's time to run the monthly task"""
        if datetime.now().day == target_day:
            return self.run_fraud_script(schedule_name, schedule_config)
        return True  # Don't log as error when not the right day
    
    def start_scheduler(self):
        """Start the fraud monitoring scheduler"""
        self.logger.info("Starting Fraud Monitoring Scheduler")
        
        # Setup schedules
        self.setup_schedules()
        
        # Send startup notification
        startup_msg = f"""
Fraud Monitoring Scheduler Started

Active Schedules:
{chr(10).join([f"• {name}: {config['interval']} ({config['script']})" 
               for name, config in self.config['schedules'].items() 
               if config.get('enabled', False)])}

Working Directory: {self.config['working_directory']}
Python Executable: {self.config['python_executable']}
"""
        
        self.send_alert_email("Scheduler Started", startup_msg)
        
        # Mark as running
        self.running = True
        
        # Main scheduler loop
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
                
        except KeyboardInterrupt:
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler error: {e}")
            self.send_alert_email("Scheduler Error", str(e), is_error=True)
        finally:
            self.running = False
            self.logger.info("Fraud Monitoring Scheduler stopped")
    
    def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        self.logger.info("Scheduler stop requested")
    
    def run_task_now(self, schedule_name):
        """Run a specific task immediately"""
        if schedule_name in self.config['schedules']:
            schedule_config = self.config['schedules'][schedule_name]
            self.logger.info(f"Running task immediately: {schedule_name}")
            return self.run_fraud_script(schedule_name, schedule_config)
        else:
            self.logger.error(f"Task not found: {schedule_name}")
            return False
    
    def list_schedules(self):
        """List all configured schedules"""
        print("\n🔍 FRAUD MONITORING SCHEDULES")
        print("=" * 40)
        
        for name, config in self.config['schedules'].items():
            status = "✅ ENABLED" if config.get('enabled', False) else "❌ DISABLED"
            interval = config['interval']
            script = config['script']
            
            print(f"\n📋 {name.upper()}")
            print(f"   Status: {status}")
            print(f"   Interval: {interval}")
            print(f"   Script: {script}")
            
            if interval == 'daily' or interval == 'weekly':
                print(f"   Time: {config.get('time', 'Not set')}")
            if interval == 'weekly':
                print(f"   Day: {config.get('day', 'Not set')}")
            if interval == 'monthly':
                print(f"   Day of month: {config.get('day', 'Not set')}")
                print(f"   Time: {config.get('time', 'Not set')}")
            
            print(f"   Email alerts: {'✅' if config.get('email_alerts', False) else '❌'}")

def main():
    """Main function for scheduler"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Fraud Monitoring Scheduler')
    parser.add_argument('action', choices=['start', 'stop', 'list', 'run'], 
                       help='Action to perform')
    parser.add_argument('--task', help='Task name to run (for run action)')
    parser.add_argument('--daemon', action='store_true', 
                       help='Run as daemon process')
    
    args = parser.parse_args()
    
    scheduler = FraudMonitoringScheduler()
    
    if args.action == 'start':
        if args.daemon:
            # Run in background thread
            thread = threading.Thread(target=scheduler.start_scheduler, daemon=True)
            thread.start()
            print("🔍 Fraud Monitoring Scheduler started in background")
            print("Press Ctrl+C to stop")
            try:
                while thread.is_alive():
                    time.sleep(1)
            except KeyboardInterrupt:
                scheduler.stop_scheduler()
        else:
            scheduler.start_scheduler()
            
    elif args.action == 'stop':
        print("🛑 Stopping scheduler...")
        scheduler.stop_scheduler()
        
    elif args.action == 'list':
        scheduler.list_schedules()
        
    elif args.action == 'run':
        if args.task:
            success = scheduler.run_task_now(args.task)
            if success:
                print(f"✅ Task {args.task} completed successfully")
            else:
                print(f"❌ Task {args.task} failed")
        else:
            print("❌ Please specify --task name")

if __name__ == "__main__":
    main()