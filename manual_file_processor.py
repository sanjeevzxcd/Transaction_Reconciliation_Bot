"""
Manual File Addition for Fraud Monitoring
=========================================
Allows manual addition of CSV files with automatic structure detection and analysis
"""

import os
import sys
import json
import pandas as pd
from datetime import datetime
import shutil
import subprocess

class ManualFileProcessor:
    def __init__(self):
        self.input_folder = "manual_files"
        self.processed_folder = "processed_files"
        self.archive_folder = "archived_files"
        self.ensure_folders_exist()
        
    def ensure_folders_exist(self):
        """Create necessary folders if they don't exist"""
        folders = [self.input_folder, self.processed_folder, self.archive_folder]
        for folder in folders:
            if not os.path.exists(folder):
                os.makedirs(folder)
                print(f"✅ Created folder: {folder}")
    
    def detect_file_structure(self, file_path):
        """Automatically detect CSV file structure"""
        try:
            # Try to read the CSV file
            df = pd.read_csv(file_path)
            
            print(f"\n📊 File Structure Analysis: {os.path.basename(file_path)}")
            print("=" * 50)
            print(f"📁 Rows: {len(df)}")
            print(f"📄 Columns: {len(df.columns)}")
            print(f"📋 Column Names: {list(df.columns)}")
            
            # Detect potential column mappings
            column_mapping = self.map_columns(df.columns)
            
            print(f"\n🔍 Detected Column Mappings:")
            for purpose, column in column_mapping.items():
                status = "✅ Found" if column else "❌ Not found"
                print(f"   {purpose}: {column} ({status})")
            
            # Detect data types
            print(f"\n📊 Data Types:")
            for col in df.columns:
                dtype = str(df[col].dtype)
                sample = str(df[col].iloc[0]) if len(df) > 0 else "N/A"
                print(f"   {col}: {dtype} (Sample: {sample})")
            
            return {
                'file_path': file_path,
                'rows': len(df),
                'columns': len(df.columns),
                'column_names': list(df.columns),
                'column_mapping': column_mapping,
                'data_types': df.dtypes.to_dict(),
                'detected_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Error analyzing file {file_path}: {e}")
            return None
    
    def map_columns(self, columns):
        """Map columns to fraud detection purposes"""
        column_mapping = {
            'amount': None,
            'fraud': None,
            'customer': None,
            'merchant': None,
            'category': None,
            'transaction_id': None,
            'date': None,
            'description': None
        }
        
        # Convert columns to lowercase for matching
        lower_columns = [col.lower() for col in columns]
        
        # Mapping rules for different column types
        mapping_rules = {
            'amount': ['amount', 'value', 'sum', 'total', 'price', 'cost', 'debit', 'credit'],
            'fraud': ['fraud', 'fraudulent', 'is_fraud', 'flag', 'status', 'label'],
            'customer': ['customer', 'client', 'user', 'account', 'holder', 'name'],
            'merchant': ['merchant', 'vendor', 'shop', 'store', 'business', 'company'],
            'category': ['category', 'type', 'class', 'group', 'sector'],
            'transaction_id': ['id', 'transaction_id', 'trans_id', 'reference', 'ref'],
            'date': ['date', 'time', 'timestamp', 'created', 'transaction_date'],
            'description': ['description', 'memo', 'note', 'details', 'comment']
        }
        
        for purpose, keywords in mapping_rules.items():
            for keyword in keywords:
                for i, col in enumerate(lower_columns):
                    if keyword in col:
                        column_mapping[purpose] = columns[i]
                        break
                if column_mapping[purpose]:
                    break
        
        return column_mapping
    
    def run_fraud_analysis(self, file_path, file_info):
        """Run fraud analysis on the detected file"""
        print(f"\n🔍 Running Fraud Analysis on: {os.path.basename(file_path)}")
        print("-" * 40)
        
        # List of fraud detection scripts to try (in order of preference)
        analysis_scripts = [
            'adaptive_fraud_detection.py',
            'quick_fraud_check.py', 
            'detailed_fraud_report.py',
            'complete_fraud_automation.py'
        ]
        
        results = []
        
        for script in analysis_scripts:
            if os.path.exists(script):
                try:
                    print(f"📝 Running {script}...")
                    
                    # Run the script with the file
                    result = subprocess.run(
                        [sys.executable, script, file_path],
                        capture_output=True,
                        text=True,
                        timeout=300  # 5 minute timeout
                    )
                    
                    if result.returncode == 0:
                        print(f"✅ {script} completed successfully")
                        results.append({
                            'script': script,
                            'success': True,
                            'output': result.stdout[-500:],  # Last 500 chars
                            'runtime': datetime.now().isoformat()
                        })
                    else:
                        print(f"⚠️  {script} completed with warnings")
                        results.append({
                            'script': script,
                            'success': False,
                            'error': result.stderr[-500:],
                            'runtime': datetime.now().isoformat()
                        })
                        
                except subprocess.TimeoutExpired:
                    print(f"⏱️  {script} timed out")
                    results.append({
                        'script': script,
                        'success': False,
                        'error': 'Script timed out after 5 minutes',
                        'runtime': datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    print(f"❌ Error running {script}: {e}")
                    results.append({
                        'script': script,
                        'success': False,
                        'error': str(e),
                        'runtime': datetime.now().isoformat()
                    })
            else:
                print(f"⚠️  {script} not found, skipping...")
        
        return results
    
    def save_analysis_report(self, file_info, analysis_results):
        """Save analysis report to JSON file"""
        report = {
            'file_info': file_info,
            'analysis_results': analysis_results,
            'processed_at': datetime.now().isoformat()
        }
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"manual_analysis_report_{timestamp}.json"
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 Analysis report saved: {filename}")
        return filename
    
    def process_file(self, file_path):
        """Process a single file through the complete pipeline"""
        print(f"\n🚀 Processing File: {file_path}")
        print("=" * 60)
        
        # Step 1: Detect file structure
        file_info = self.detect_file_structure(file_path)
        if not file_info:
            print("❌ Failed to analyze file structure")
            return False
        
        # Step 2: Run fraud analysis
        analysis_results = self.run_fraud_analysis(file_path, file_info)
        
        # Step 3: Save analysis report
        report_file = self.save_analysis_report(file_info, analysis_results)
        
        # Step 4: Archive the processed file
        self.archive_file(file_path)
        
        # Step 5: Summary
        successful_analyses = sum(1 for result in analysis_results if result['success'])
        print(f"\n📊 Processing Summary:")
        print(f"   File: {os.path.basename(file_path)}")
        print(f"   Rows processed: {file_info['rows']}")
        print(f"   Successful analyses: {successful_analyses}/{len(analysis_results)}")
        print(f"   Report saved: {report_file}")
        
        return True
    
    def archive_file(self, file_path):
        """Move processed file to archive folder"""
        filename = os.path.basename(file_path)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        archived_name = f"{timestamp}_{filename}"
        archived_path = os.path.join(self.archive_folder, archived_name)
        
        try:
            shutil.move(file_path, archived_path)
            print(f"📦 File archived: {archived_path}")
        except Exception as e:
            print(f"⚠️  Could not archive file: {e}")
    
    def scan_and_process(self):
        """Scan input folder and process all CSV files"""
        print(f"\n🔍 Scanning for new files in: {self.input_folder}")
        
        csv_files = []
        if os.path.exists(self.input_folder):
            for file in os.listdir(self.input_folder):
                if file.lower().endswith('.csv'):
                    file_path = os.path.join(self.input_folder, file)
                    csv_files.append(file_path)
        
        if not csv_files:
            print("📁 No CSV files found in input folder")
            return
        
        print(f"📄 Found {len(csv_files)} CSV file(s) to process:")
        for file_path in csv_files:
            print(f"   • {os.path.basename(file_path)}")
        
        # Process each file
        for file_path in csv_files:
            try:
                self.process_file(file_path)
            except Exception as e:
                print(f"❌ Error processing {file_path}: {e}")
        
        print(f"\n🎉 Batch processing complete!")
    
    def add_single_file(self, source_path):
        """Add a single file from anywhere to the processing queue"""
        if not os.path.exists(source_path):
            print(f"❌ File not found: {source_path}")
            return False
        
        if not source_path.lower().endswith('.csv'):
            print(f"❌ File must be a CSV: {source_path}")
            return False
        
        # Copy file to input folder
        filename = os.path.basename(source_path)
        destination = os.path.join(self.input_folder, filename)
        
        try:
            shutil.copy2(source_path, destination)
            print(f"✅ File added to processing queue: {filename}")
            
            # Process immediately
            return self.process_file(destination)
            
        except Exception as e:
            print(f"❌ Error adding file: {e}")
            return False

def main():
    """Main function for manual file processing"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Manual File Addition for Fraud Monitoring')
    parser.add_argument('action', choices=['scan', 'add', 'setup'], 
                       help='Action to perform')
    parser.add_argument('--file', help='File path to add (for add action)')
    parser.add_argument('--watch', action='store_true',
                       help='Watch folder for new files')
    
    args = parser.parse_args()
    
    processor = ManualFileProcessor()
    
    if args.action == 'setup':
        print("🛠️  Setting up Manual File Processing")
        print("=" * 40)
        processor.ensure_folders_exist()
        
        print(f"\n📁 Folder Structure Created:")
        print(f"   📥 Input: {processor.input_folder}/")
        print(f"   📊 Processed: {processor.processed_folder}/")
        print(f"   📦 Archive: {processor.archive_folder}/")
        
        print(f"\n🎯 Usage Instructions:")
        print(f"1. Copy CSV files to: {processor.input_folder}/")
        print(f"2. Run: python manual_file_processor.py scan")
        print(f"3. Or add single file: python manual_file_processor.py add --file path/to/file.csv")
        
    elif args.action == 'scan':
        processor.scan_and_process()
        
    elif args.action == 'add':
        if not args.file:
            print("❌ Please specify --file path")
            return
        
        processor.add_single_file(args.file)
        
    if args.watch:
        print(f"\n👀 Watching {processor.input_folder}/ for new files...")
        print("Press Ctrl+C to stop")
        
        import time
        try:
            while True:
                processor.scan_and_process()
                time.sleep(30)  # Check every 30 seconds
        except KeyboardInterrupt:
            print("\n🛑 File watching stopped")

if __name__ == "__main__":
    main()