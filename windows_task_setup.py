"""
Windows Task Scheduler Setup for Fraud Monitoring
=================================================
Creates Windows Task Scheduler jobs for automated fraud detection
"""

import os
import subprocess
import sys
from datetime import datetime, timedelta

class WindowsTaskScheduler:
    def __init__(self):
        self.python_path = sys.executable
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        self.task_prefix = "FraudMonitoring"
        
    def create_task_xml(self, task_name, script_name, schedule_type, **kwargs):
        """Create XML configuration for Windows Task Scheduler"""
        
        # Base XML template
        xml_template = f"""<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>{datetime.now().isoformat()}</Date>
    <Author>Fraud Detection System</Author>
    <Description>Automated fraud monitoring task: {task_name}</Description>
  </RegistrationInfo>
  <Triggers>
    {self.get_trigger_xml(schedule_type, **kwargs)}
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <IdleSettings>
      <StopOnIdleEnd>false</StopOnIdleEnd>
      <RestartOnIdle>false</RestartOnIdle>
    </IdleSettings>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT30M</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>"{self.python_path}"</Command>
      <Arguments>"{os.path.join(self.script_dir, script_name)}"</Arguments>
      <WorkingDirectory>{self.script_dir}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>"""
        
        return xml_template
    
    def get_trigger_xml(self, schedule_type, **kwargs):
        """Generate trigger XML based on schedule type"""
        
        if schedule_type == "hourly":
            return """<TimeTrigger>
      <Repetition>
        <Interval>PT1H</Interval>
      </Repetition>
      <StartBoundary>2025-01-01T00:00:00</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>"""
        
        elif schedule_type == "daily":
            time_str = kwargs.get('time', '09:00')
            hour, minute = time_str.split(':')
            return f"""<CalendarTrigger>
      <StartBoundary>2025-01-01T{hour}:{minute}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>"""
        
        elif schedule_type == "weekly":
            time_str = kwargs.get('time', '08:00')
            day = kwargs.get('day', 'monday')
            hour, minute = time_str.split(':')
            
            day_map = {
                'monday': 'Monday', 'tuesday': 'Tuesday', 'wednesday': 'Wednesday',
                'thursday': 'Thursday', 'friday': 'Friday', 'saturday': 'Saturday', 'sunday': 'Sunday'
            }
            
            return f"""<CalendarTrigger>
      <StartBoundary>2025-01-01T{hour}:{minute}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByWeek>
        <DaysOfWeek>
          <{day_map.get(day.lower(), 'Monday')} />
        </DaysOfWeek>
        <WeeksInterval>1</WeeksInterval>
      </ScheduleByWeek>
    </CalendarTrigger>"""
        
        elif schedule_type == "monthly":
            time_str = kwargs.get('time', '07:00')
            day = kwargs.get('day', 1)
            hour, minute = time_str.split(':')
            
            return f"""<CalendarTrigger>
      <StartBoundary>2025-01-01T{hour}:{minute}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByMonth>
        <DaysOfMonth>
          <Day>{day}</Day>
        </DaysOfMonth>
        <Months>
          <January /><February /><March /><April /><May /><June />
          <July /><August /><September /><October /><November /><December />
        </Months>
      </ScheduleByMonth>
    </CalendarTrigger>"""
        
        else:
            # Default to daily at 9 AM
            return """<CalendarTrigger>
      <StartBoundary>2025-01-01T09:00:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>"""
    
    def create_task(self, task_name, script_name, schedule_type, **kwargs):
        """Create a Windows Task Scheduler task"""
        try:
            full_task_name = f"{self.task_prefix}_{task_name}"
            
            # Generate XML
            xml_content = self.create_task_xml(task_name, script_name, schedule_type, **kwargs)
            
            # Save XML to temporary file
            xml_file = f"{full_task_name}.xml"
            with open(xml_file, 'w', encoding='utf-16') as f:
                f.write(xml_content)
            
            # Create task using schtasks command
            cmd = [
                'schtasks', '/create',
                '/tn', full_task_name,
                '/xml', xml_file,
                '/f'  # Force create (overwrite if exists)
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            # Clean up XML file
            if os.path.exists(xml_file):
                os.remove(xml_file)
            
            if result.returncode == 0:
                print(f"✅ Created task: {full_task_name}")
                return True
            else:
                print(f"❌ Failed to create task: {full_task_name}")
                print(f"Error: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"❌ Error creating task {task_name}: {str(e)}")
            return False
    
    def delete_task(self, task_name):
        """Delete a Windows Task Scheduler task"""
        try:
            full_task_name = f"{self.task_prefix}_{task_name}"
            
            cmd = ['schtasks', '/delete', '/tn', full_task_name, '/f']
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                print(f"✅ Deleted task: {full_task_name}")
                return True
            else:
                print(f"❌ Failed to delete task: {full_task_name}")
                return False
                
        except Exception as e:
            print(f"❌ Error deleting task {task_name}: {str(e)}")
            return False
    
    def list_fraud_tasks(self):
        """List all fraud monitoring tasks"""
        try:
            cmd = ['schtasks', '/query', '/fo', 'csv']
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                fraud_tasks = [line for line in lines if self.task_prefix in line]
                
                if fraud_tasks:
                    print(f"\n📋 FRAUD MONITORING TASKS")
                    print("=" * 40)
                    for task in fraud_tasks:
                        parts = task.split(',')
                        if len(parts) >= 3:
                            task_name = parts[0].strip('"')
                            status = parts[2].strip('"')
                            print(f"• {task_name}: {status}")
                else:
                    print("No fraud monitoring tasks found")
                    
            return True
            
        except Exception as e:
            print(f"❌ Error listing tasks: {str(e)}")
            return False
    
    def setup_default_tasks(self):
        """Setup default fraud monitoring tasks"""
        print("🔍 SETTING UP DEFAULT FRAUD MONITORING TASKS")
        print("=" * 50)
        
        tasks = [
            {
                'name': 'HourlyMonitoring',
                'script': 'quick_fraud_check.py',
                'schedule': 'hourly',
                'description': 'Quick fraud check every hour'
            },
            {
                'name': 'DailyReport',
                'script': 'email_fraud_report.py',
                'schedule': 'daily',
                'time': '09:00',
                'description': 'Daily fraud report at 9 AM'
            },
            {
                'name': 'WeeklyAnalysis',
                'script': 'detailed_fraud_report.py',
                'schedule': 'weekly',
                'day': 'monday',
                'time': '08:00',
                'description': 'Weekly detailed analysis on Monday at 8 AM'
            },
            {
                'name': 'MonthlyReport',
                'script': 'complete_fraud_automation.py',
                'schedule': 'monthly',
                'day': 1,
                'time': '07:00',
                'description': 'Monthly comprehensive report on 1st at 7 AM'
            }
        ]
        
        created_count = 0
        for task_info in tasks:
            print(f"\n📅 Creating task: {task_info['name']}")
            print(f"   Script: {task_info['script']}")
            print(f"   Schedule: {task_info['schedule']}")
            print(f"   Description: {task_info['description']}")
            
            kwargs = {}
            if 'time' in task_info:
                kwargs['time'] = task_info['time']
            if 'day' in task_info:
                kwargs['day'] = task_info['day']
            
            success = self.create_task(
                task_info['name'],
                task_info['script'],
                task_info['schedule'],
                **kwargs
            )
            
            if success:
                created_count += 1
        
        print(f"\n✅ Created {created_count}/{len(tasks)} tasks successfully")
        
        if created_count > 0:
            print(f"\n🎯 NEXT STEPS:")
            print(f"1. Open Task Scheduler (taskschd.msc)")
            print(f"2. Navigate to Task Scheduler Library")
            print(f"3. Look for tasks starting with '{self.task_prefix}_'")
            print(f"4. Right-click any task to run immediately or modify")
            
        return created_count == len(tasks)
    
    def delete_all_fraud_tasks(self):
        """Delete all fraud monitoring tasks"""
        try:
            cmd = ['schtasks', '/query', '/fo', 'csv']
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                fraud_tasks = []
                
                for line in lines[1:]:  # Skip header
                    if self.task_prefix in line:
                        parts = line.split(',')
                        if len(parts) >= 1:
                            task_name = parts[0].strip('"')
                            fraud_tasks.append(task_name)
                
                deleted_count = 0
                for task_name in fraud_tasks:
                    cmd = ['schtasks', '/delete', '/tn', task_name, '/f']
                    result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
                    
                    if result.returncode == 0:
                        print(f"✅ Deleted: {task_name}")
                        deleted_count += 1
                    else:
                        print(f"❌ Failed to delete: {task_name}")
                
                print(f"\n🗑️  Deleted {deleted_count}/{len(fraud_tasks)} tasks")
                return deleted_count == len(fraud_tasks)
            
            return False
            
        except Exception as e:
            print(f"❌ Error deleting tasks: {str(e)}")
            return False

def main():
    """Main function for Windows Task Scheduler setup"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Windows Task Scheduler Setup for Fraud Monitoring')
    parser.add_argument('action', choices=['setup', 'list', 'delete-all', 'delete'], 
                       help='Action to perform')
    parser.add_argument('--task', help='Specific task name (for delete action)')
    
    args = parser.parse_args()
    
    scheduler = WindowsTaskScheduler()
    
    if args.action == 'setup':
        print("🔍 Setting up Windows Task Scheduler for Fraud Monitoring")
        success = scheduler.setup_default_tasks()
        if success:
            print("\n🎉 All tasks created successfully!")
        else:
            print("\n⚠️  Some tasks may have failed to create")
            
    elif args.action == 'list':
        scheduler.list_fraud_tasks()
        
    elif args.action == 'delete-all':
        print("🗑️  Deleting all fraud monitoring tasks...")
        success = scheduler.delete_all_fraud_tasks()
        if success:
            print("✅ All tasks deleted successfully")
        else:
            print("⚠️  Some tasks may have failed to delete")
            
    elif args.action == 'delete':
        if args.task:
            scheduler.delete_task(args.task)
        else:
            print("❌ Please specify --task name")

if __name__ == "__main__":
    main()