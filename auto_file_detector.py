"""
Automatic File Detection & Fraud Analysis System
===============================================
Monitors environment for new CSV files and automatically sends detailed fraud reports
"""

import os
import time
import json
import pandas as pd
import subprocess
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import hashlib
import threading
from pathlib import Path
import logging

class AutoFileDetector:
    def __init__(self, config_file='auto_detection_config.json'):
        self.config_file = config_file
        self.setup_logging()
        self.config = self.load_configuration()
        self.file_registry = self.load_file_registry()
        self.running = False
        
    def setup_logging(self):
        """Setup logging for file detection activities"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('auto_file_detection.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_configuration(self):
        """Load or create configuration for auto detection"""
        default_config = {
            "monitoring": {
                "enabled": True,
                "watch_directories": [
                    ".",
                    "manual_files",
                    "data",
                    "input"
                ],
                "file_extensions": [".csv", ".CSV"],
                "scan_interval_seconds": 30,
                "exclude_patterns": [
                    "*temp*",
                    "*backup*",
                    "*archive*",
                    "archived_files/*"
                ]
            },
            "analysis": {
                "auto_analyze": True,
                "scripts_to_run": [
                    "adaptive_fraud_detection.py",
                    "quick_fraud_check.py",
                    "detailed_fraud_report.py",
                    "complete_fraud_automation.py"
                ],
                "timeout_seconds": 600,
                "min_file_size_kb": 1,
                "max_file_size_mb": 500
            },
            "email_reporting": {
                "enabled": True,
                "send_on_detection": True,
                "send_analysis_results": True,
                "recipient": "sah706178@gmail.com",
                "sender_config_file": "email_config.json",
                "include_attachments": True,
                "report_format": "html"
            },
            "file_management": {
                "track_processed": True,
                "registry_file": "processed_files_registry.json",
                "archive_processed": False,
                "archive_directory": "auto_processed_files"
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                self.logger.info(f"Configuration loaded from {self.config_file}")
                
                # Merge with defaults for missing keys
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict):
                        for subkey, subvalue in value.items():
                            if subkey not in config[key]:
                                config[key][subkey] = subvalue
                
                self.save_configuration(config)
                return config
                
            except Exception as e:
                self.logger.error(f"Error loading configuration: {e}")
                self.save_configuration(default_config)
                return default_config
        else:
            self.save_configuration(default_config)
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
    
    def load_file_registry(self):
        """Load registry of processed files"""
        registry_file = self.config['file_management']['registry_file']
        
        if os.path.exists(registry_file):
            try:
                with open(registry_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading file registry: {e}")
                return {}
        
        return {}
    
    def save_file_registry(self):
        """Save file registry to disk"""
        registry_file = self.config['file_management']['registry_file']
        
        try:
            with open(registry_file, 'w') as f:
                json.dump(self.file_registry, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving file registry: {e}")
    
    def get_file_hash(self, file_path):
        """Calculate MD5 hash of file content"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.logger.error(f"Error calculating hash for {file_path}: {e}")
            return None
    
    def is_file_new(self, file_path):
        """Check if file is new or modified"""
        file_stats = os.stat(file_path)
        file_size = file_stats.st_size
        file_mtime = file_stats.st_mtime
        file_hash = self.get_file_hash(file_path)
        
        if not file_hash:
            return False
        
        file_key = os.path.abspath(file_path)
        
        if file_key in self.file_registry:
            registry_entry = self.file_registry[file_key]
            
            # Check if file has changed
            if (registry_entry.get('hash') == file_hash and
                registry_entry.get('size') == file_size and
                registry_entry.get('mtime') == file_mtime):
                return False
        
        # File is new or modified
        self.file_registry[file_key] = {
            'hash': file_hash,
            'size': file_size,
            'mtime': file_mtime,
            'detected_at': datetime.now().isoformat(),
            'processed': False
        }
        
        return True
    
    def detect_file_structure(self, file_path):
        """Analyze CSV file structure"""
        try:
            # Read first few rows to analyze structure
            df = pd.read_csv(file_path, nrows=1000)
            
            # Convert numpy types to native Python types for JSON serialization
            data_types = {}
            for col, dtype in df.dtypes.items():
                data_types[col] = str(dtype)
            
            structure_info = {
                'file_path': file_path,
                'file_size_mb': float(os.path.getsize(file_path) / (1024 * 1024)),
                'total_rows': int(len(pd.read_csv(file_path))),
                'columns': int(len(df.columns)),
                'column_names': list(df.columns),
                'data_types': data_types,
                'sample_data': df.head(3).to_dict('records') if len(df) > 0 else [],
                'detected_at': datetime.now().isoformat()
            }
            
            # Convert sample data to JSON-serializable format
            for record in structure_info['sample_data']:
                for key, value in record.items():
                    if pd.isna(value):
                        record[key] = None
                    elif hasattr(value, 'item'):  # numpy types
                        record[key] = value.item()
                    else:
                        record[key] = str(value)
            
            # Detect potential fraud-related columns
            structure_info['column_mapping'] = self.map_fraud_columns(df.columns)
            
            # Detect data quality issues
            structure_info['data_quality'] = self.assess_data_quality(df)
            
            return structure_info
            
        except Exception as e:
            self.logger.error(f"Error analyzing file structure {file_path}: {e}")
            return None
    
    def map_fraud_columns(self, columns):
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
        
        # Enhanced mapping rules
        mapping_rules = {
            'amount': ['amount', 'value', 'sum', 'total', 'price', 'cost', 'debit', 'credit', 'transaction_amount', 'payment'],
            'fraud': ['fraud', 'fraudulent', 'is_fraud', 'flag', 'status', 'label', 'class', 'target', 'anomaly'],
            'customer': ['customer', 'client', 'user', 'account', 'holder', 'name', 'customer_id', 'user_id'],
            'merchant': ['merchant', 'vendor', 'shop', 'store', 'business', 'company', 'merchant_id', 'vendor_id'],
            'category': ['category', 'type', 'class', 'group', 'sector', 'merchant_category', 'transaction_type'],
            'transaction_id': ['id', 'transaction_id', 'trans_id', 'reference', 'ref', 'transaction_ref'],
            'date': ['date', 'time', 'timestamp', 'created', 'transaction_date', 'datetime', 'created_at'],
            'description': ['description', 'memo', 'note', 'details', 'comment', 'narrative', 'transaction_desc']
        }
        
        lower_columns = [col.lower() for col in columns]
        
        for purpose, keywords in mapping_rules.items():
            for keyword in keywords:
                for i, col in enumerate(lower_columns):
                    if keyword in col or col in keyword:
                        column_mapping[purpose] = columns[i]
                        break
                if column_mapping[purpose]:
                    break
        
        return column_mapping
    
    def assess_data_quality(self, df):
        """Assess data quality of the CSV file"""
        # Convert numpy types to native Python types
        missing_values = {}
        for col, count in df.isnull().sum().items():
            missing_values[col] = int(count)
        
        quality_info = {
            'missing_values': missing_values,
            'duplicate_rows': int(df.duplicated().sum()),
            'numeric_columns': list(df.select_dtypes(include=['number']).columns),
            'text_columns': list(df.select_dtypes(include=['object']).columns),
            'potential_issues': []
        }
        
        # Check for potential issues
        if quality_info['duplicate_rows'] > 0:
            quality_info['potential_issues'].append(f"Found {quality_info['duplicate_rows']} duplicate rows")
        
        high_missing = [col for col, count in quality_info['missing_values'].items() if count > len(df) * 0.5]
        if high_missing:
            quality_info['potential_issues'].append(f"High missing values in columns: {high_missing}")
        
        return quality_info
    
    def run_fraud_analysis(self, file_path, structure_info):
        """Run fraud analysis scripts on detected file"""
        analysis_results = []
        scripts = self.config['analysis']['scripts_to_run']
        timeout = self.config['analysis']['timeout_seconds']
        
        self.logger.info(f"Running fraud analysis on: {os.path.basename(file_path)}")
        
        for script in scripts:
            if os.path.exists(script):
                try:
                    self.logger.info(f"Executing {script}...")
                    
                    start_time = datetime.now()
                    result = subprocess.run(
                        ['python', script, file_path],
                        capture_output=True,
                        text=True,
                        timeout=timeout
                    )
                    end_time = datetime.now()
                    duration = (end_time - start_time).total_seconds()
                    
                    script_result = {
                        'script': script,
                        'success': result.returncode == 0,
                        'duration_seconds': duration,
                        'return_code': result.returncode,
                        'output': result.stdout[-2000:] if result.stdout else '',
                        'error': result.stderr[-1000:] if result.stderr else '',
                        'executed_at': start_time.isoformat()
                    }
                    
                    analysis_results.append(script_result)
                    
                    if result.returncode == 0:
                        self.logger.info(f"Script {script} completed successfully ({duration:.1f}s)")
                    else:
                        self.logger.warning(f"Script {script} completed with errors ({duration:.1f}s)")
                        
                except subprocess.TimeoutExpired:
                    self.logger.error(f"Script {script} timed out after {timeout} seconds")
                    analysis_results.append({
                        'script': script,
                        'success': False,
                        'error': f'Script timed out after {timeout} seconds',
                        'executed_at': datetime.now().isoformat()
                    })
                    
                except Exception as e:
                    self.logger.error(f"Error running {script}: {e}")
                    analysis_results.append({
                        'script': script,
                        'success': False,
                        'error': str(e),
                        'executed_at': datetime.now().isoformat()
                    })
            else:
                self.logger.warning(f"Script not found: {script}")
        
        return analysis_results
    
    def send_email_report(self, file_path, structure_info, analysis_results):
        """Send detailed email report about detected file and analysis"""
        try:
            # Load email configuration
            email_config_file = self.config['email_reporting']['sender_config_file']
            if not os.path.exists(email_config_file):
                self.logger.error(f"Email config not found: {email_config_file}")
                return False
            
            with open(email_config_file, 'r') as f:
                email_config = json.load(f)
            
            # Create email message
            msg = MIMEMultipart('mixed')
            msg['Subject'] = f"🔍 Auto-Detected File Analysis: {os.path.basename(file_path)}"
            msg['From'] = email_config['email']
            msg['To'] = self.config['email_reporting']['recipient']
            
            # Generate HTML report
            html_report = self.generate_html_report(file_path, structure_info, analysis_results)
            
            # Attach HTML body
            msg.attach(MIMEText(html_report, 'html'))
            
            # Attach analysis report as JSON
            if self.config['email_reporting']['include_attachments']:
                report_data = {
                    'file_info': structure_info,
                    'analysis_results': analysis_results,
                    'detection_timestamp': datetime.now().isoformat()
                }
                
                json_attachment = MIMEBase('application', 'json')
                json_attachment.set_payload(json.dumps(report_data, indent=2))
                encoders.encode_base64(json_attachment)
                json_attachment.add_header(
                    'Content-Disposition',
                    f'attachment; filename="analysis_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json"'
                )
                msg.attach(json_attachment)
            
            # Send email
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['email'], email_config['password'])
                server.send_message(msg)
            
            self.logger.info(f"Email report sent for {os.path.basename(file_path)}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to send email report: {e}")
            return False
    
    def generate_html_report(self, file_path, structure_info, analysis_results):
        """Generate HTML email report"""
        successful_analyses = sum(1 for result in analysis_results if result['success'])
        total_analyses = len(analysis_results)
        
        # Quality assessment
        quality_score = self.calculate_quality_score(structure_info)
        
        html_report = f"""
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ background-color: #f0f8ff; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .section {{ margin: 20px 0; padding: 15px; border-left: 4px solid #007bff; background-color: #f8f9fa; }}
                .success {{ border-left-color: #28a745; }}
                .warning {{ border-left-color: #ffc107; }}
                .error {{ border-left-color: #dc3545; }}
                .data-table {{ border-collapse: collapse; width: 100%; }}
                .data-table th, .data-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                .data-table th {{ background-color: #f2f2f2; }}
                .status-badge {{ padding: 4px 8px; border-radius: 4px; color: white; font-weight: bold; }}
                .success-badge {{ background-color: #28a745; }}
                .error-badge {{ background-color: #dc3545; }}
                .metric {{ display: inline-block; margin: 10px; padding: 10px; background-color: white; border-radius: 4px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🔍 Automatic File Detection Report</h1>
                <h2>File: {os.path.basename(file_path)}</h2>
                <p><strong>Detection Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Analysis Status:</strong> 
                    <span class="status-badge {'success-badge' if successful_analyses == total_analyses else 'error-badge'}">
                        {successful_analyses}/{total_analyses} Scripts Successful
                    </span>
                </p>
            </div>
            
            <div class="section success">
                <h3>📊 File Structure Analysis</h3>
                <div class="metric">
                    <strong>📁 Total Rows:</strong> {structure_info.get('total_rows', 'Unknown'):,}
                </div>
                <div class="metric">
                    <strong>📄 Columns:</strong> {structure_info.get('columns', 'Unknown')}
                </div>
                <div class="metric">
                    <strong>💾 File Size:</strong> {structure_info.get('file_size_mb', 0):.2f} MB
                </div>
                <div class="metric">
                    <strong>⭐ Quality Score:</strong> {quality_score:.1f}/10
                </div>
                
                <h4>Column Structure:</h4>
                <table class="data-table">
                    <tr><th>Column Name</th><th>Data Type</th><th>Fraud Purpose</th></tr>
        """
        
        # Add column information
        column_mapping = structure_info.get('column_mapping', {})
        for col in structure_info.get('column_names', []):
            data_type = structure_info.get('data_types', {}).get(col, 'Unknown')
            purpose = next((k for k, v in column_mapping.items() if v == col), 'General')
            html_report += f"<tr><td>{col}</td><td>{data_type}</td><td>{purpose}</td></tr>"
        
        html_report += """
                </table>
            </div>
            
            <div class="section">
                <h3>🎯 Detected Column Mappings</h3>
                <table class="data-table">
                    <tr><th>Purpose</th><th>Detected Column</th><th>Status</th></tr>
        """
        
        # Add column mappings
        for purpose, column in column_mapping.items():
            status = "✅ Found" if column else "❌ Not Found"
            html_report += f"<tr><td>{purpose.title()}</td><td>{column or 'None'}</td><td>{status}</td></tr>"
        
        html_report += """
                </table>
            </div>
            
            <div class="section">
                <h3>🔍 Fraud Analysis Results</h3>
        """
        
        # Add analysis results
        for result in analysis_results:
            status_class = "success" if result['success'] else "error"
            status_text = "✅ Success" if result['success'] else "❌ Failed"
            duration = result.get('duration_seconds', 0)
            
            html_report += f"""
                <div class="section {status_class}">
                    <h4>{result['script']} - {status_text}</h4>
                    <p><strong>Duration:</strong> {duration:.1f} seconds</p>
            """
            
            if result['success'] and result.get('output'):
                html_report += f"<p><strong>Output Preview:</strong></p><pre>{result['output'][:500]}...</pre>"
            elif not result['success'] and result.get('error'):
                html_report += f"<p><strong>Error:</strong></p><pre>{result['error'][:500]}</pre>"
            
            html_report += "</div>"
        
        # Add data quality section
        quality_info = structure_info.get('data_quality', {})
        html_report += f"""
            <div class="section">
                <h3>📈 Data Quality Assessment</h3>
                <p><strong>Duplicate Rows:</strong> {quality_info.get('duplicate_rows', 0)}</p>
                <p><strong>Numeric Columns:</strong> {len(quality_info.get('numeric_columns', []))}</p>
                <p><strong>Text Columns:</strong> {len(quality_info.get('text_columns', []))}</p>
        """
        
        if quality_info.get('potential_issues'):
            html_report += "<h4>⚠️ Potential Issues:</h4><ul>"
            for issue in quality_info['potential_issues']:
                html_report += f"<li>{issue}</li>"
            html_report += "</ul>"
        
        html_report += f"""
            </div>
            
            <div class="section">
                <h3>📋 Processing Summary</h3>
                <p><strong>File Path:</strong> {file_path}</p>
                <p><strong>Processing Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p><strong>Scripts Executed:</strong> {total_analyses}</p>
                <p><strong>Successful Analyses:</strong> {successful_analyses}</p>
                <p><strong>Data Quality Score:</strong> {quality_score:.1f}/10</p>
            </div>
            
            <footer style="margin-top: 30px; padding: 15px; background-color: #f1f3f4; border-radius: 4px; text-align: center;">
                <small>Automated Fraud Monitoring System - Auto File Detection<br>
                Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small>
            </footer>
        </body>
        </html>
        """
        
        return html_report
    
    def calculate_quality_score(self, structure_info):
        """Calculate data quality score (0-10)"""
        score = 10.0
        
        quality_info = structure_info.get('data_quality', {})
        
        # Penalize for duplicate rows
        duplicate_rows = quality_info.get('duplicate_rows', 0)
        total_rows = structure_info.get('total_rows', 1)
        if duplicate_rows > 0:
            duplicate_ratio = duplicate_rows / total_rows
            score -= min(3.0, duplicate_ratio * 10)
        
        # Penalize for missing values
        missing_values = quality_info.get('missing_values', {})
        if missing_values:
            avg_missing = sum(missing_values.values()) / (len(missing_values) * total_rows)
            score -= min(2.0, avg_missing * 10)
        
        # Bonus for having fraud-related columns
        column_mapping = structure_info.get('column_mapping', {})
        found_columns = sum(1 for v in column_mapping.values() if v is not None)
        if found_columns >= 4:
            score += 1.0
        
        return max(0.0, min(10.0, score))
    
    def process_detected_file(self, file_path):
        """Process a newly detected file"""
        self.logger.info(f"Processing detected file: {file_path}")
        
        try:
            # Check file size constraints
            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
            min_size_kb = self.config['analysis']['min_file_size_kb']
            max_size_mb = self.config['analysis']['max_file_size_mb']
            
            if file_size_mb < (min_size_kb / 1024):
                self.logger.warning(f"File too small: {file_size_mb:.2f}MB < {min_size_kb/1024:.2f}MB")
                return False
            
            if file_size_mb > max_size_mb:
                self.logger.warning(f"File too large: {file_size_mb:.2f}MB > {max_size_mb}MB")
                return False
            
            # Analyze file structure
            structure_info = self.detect_file_structure(file_path)
            if not structure_info:
                self.logger.error(f"Failed to analyze file structure: {file_path}")
                return False
            
            # Run fraud analysis if enabled
            analysis_results = []
            if self.config['analysis']['auto_analyze']:
                analysis_results = self.run_fraud_analysis(file_path, structure_info)
            
            # Send email report if enabled
            if self.config['email_reporting']['enabled']:
                email_sent = self.send_email_report(file_path, structure_info, analysis_results)
                if email_sent:
                    self.logger.info("Email report sent successfully")
                else:
                    self.logger.error("Failed to send email report")
            
            # Mark file as processed
            file_key = os.path.abspath(file_path)
            if file_key in self.file_registry:
                self.file_registry[file_key]['processed'] = True
                self.file_registry[file_key]['processed_at'] = datetime.now().isoformat()
                self.save_file_registry()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            return False
    
    def scan_directories(self):
        """Scan monitored directories for new CSV files"""
        new_files_found = []
        
        for directory in self.config['monitoring']['watch_directories']:
            if not os.path.exists(directory):
                continue
            
            try:
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        # Check file extension
                        if any(file.endswith(ext) for ext in self.config['monitoring']['file_extensions']):
                            file_path = os.path.join(root, file)
                            
                            # Check exclude patterns
                            exclude = False
                            for pattern in self.config['monitoring']['exclude_patterns']:
                                if pattern.replace('*', '') in file_path:
                                    exclude = True
                                    break
                            
                            if exclude:
                                continue
                            
                            # Check if file is new
                            if self.is_file_new(file_path):
                                new_files_found.append(file_path)
                                self.logger.info(f"New file detected: {file_path}")
                                
            except Exception as e:
                self.logger.error(f"Error scanning directory {directory}: {e}")
        
        return new_files_found
    
    def start_monitoring(self):
        """Start the automatic file monitoring system"""
        self.logger.info("Starting automatic file detection system")
        self.running = True
        
        scan_interval = self.config['monitoring']['scan_interval_seconds']
        
        # Send startup notification
        if self.config['email_reporting']['enabled']:
            self.send_startup_notification()
        
        try:
            while self.running:
                # Scan for new files
                new_files = self.scan_directories()
                
                # Process each new file
                for file_path in new_files:
                    if self.config['analysis']['auto_analyze']:
                        self.process_detected_file(file_path)
                
                # Save registry after each scan
                if new_files:
                    self.save_file_registry()
                
                # Wait before next scan
                time.sleep(scan_interval)
                
        except KeyboardInterrupt:
            self.logger.info("File monitoring stopped by user")
        except Exception as e:
            self.logger.error(f"Error in monitoring loop: {e}")
        finally:
            self.running = False
            self.logger.info("Automatic file detection stopped")
    
    def send_startup_notification(self):
        """Send notification that auto-detection has started"""
        try:
            email_config_file = self.config['email_reporting']['sender_config_file']
            if not os.path.exists(email_config_file):
                return
            
            with open(email_config_file, 'r') as f:
                email_config = json.load(f)
            
            msg = MIMEMultipart()
            msg['Subject'] = "🚀 Auto File Detection Started"
            msg['From'] = email_config['email']
            msg['To'] = self.config['email_reporting']['recipient']
            
            startup_message = f"""
            <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background-color: #d4edda; padding: 20px; border-radius: 8px;">
                    <h2 style="color: #155724;">🚀 Automatic File Detection Started</h2>
                    <p>The fraud monitoring system is now automatically watching for new CSV files.</p>
                    
                    <h3>Monitoring Configuration:</h3>
                    <ul>
                        <li><strong>Watch Directories:</strong> {', '.join(self.config['monitoring']['watch_directories'])}</li>
                        <li><strong>Scan Interval:</strong> {self.config['monitoring']['scan_interval_seconds']} seconds</li>
                        <li><strong>File Extensions:</strong> {', '.join(self.config['monitoring']['file_extensions'])}</li>
                        <li><strong>Auto Analysis:</strong> {'Enabled' if self.config['analysis']['auto_analyze'] else 'Disabled'}</li>
                    </ul>
                    
                    <p>You will receive detailed reports whenever new CSV files are detected and analyzed.</p>
                    
                    <div style="margin-top: 20px; padding: 10px; background-color: #f8f9fa; border-radius: 4px;">
                        <small>Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small>
                    </div>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(startup_message, 'html'))
            
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                server.starttls()
                server.login(email_config['email'], email_config['password'])
                server.send_message(msg)
            
            self.logger.info("Startup notification sent")
            
        except Exception as e:
            self.logger.error(f"Failed to send startup notification: {e}")
    
    def stop_monitoring(self):
        """Stop the monitoring system"""
        self.running = False
        self.logger.info("Stop signal sent to file monitoring system")

def main():
    """Main function for auto file detection"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Automatic File Detection & Analysis')
    parser.add_argument('action', choices=['start', 'stop', 'scan', 'status', 'config'], 
                       help='Action to perform')
    parser.add_argument('--daemon', action='store_true',
                       help='Run in background as daemon')
    
    args = parser.parse_args()
    
    detector = AutoFileDetector()
    
    if args.action == 'start':
        if args.daemon:
            # Run in background thread
            thread = threading.Thread(target=detector.start_monitoring, daemon=True)
            thread.start()
            print("🔍 Auto file detection started in background")
            print("Monitoring for new CSV files...")
            print("Press Ctrl+C to stop")
            try:
                while thread.is_alive():
                    time.sleep(1)
            except KeyboardInterrupt:
                detector.stop_monitoring()
        else:
            detector.start_monitoring()
            
    elif args.action == 'stop':
        print("🛑 Stopping auto file detection...")
        detector.stop_monitoring()
        
    elif args.action == 'scan':
        print("🔍 Scanning for new files...")
        new_files = detector.scan_directories()
        if new_files:
            print(f"Found {len(new_files)} new file(s):")
            for file_path in new_files:
                print(f"  • {file_path}")
                detector.process_detected_file(file_path)
        else:
            print("No new files found")
            
    elif args.action == 'status':
        print("📊 Auto File Detection Status")
        print("=" * 40)
        print(f"Configuration file: {detector.config_file}")
        print(f"Monitoring enabled: {detector.config['monitoring']['enabled']}")
        print(f"Auto analysis: {detector.config['analysis']['auto_analyze']}")
        print(f"Email reports: {detector.config['email_reporting']['enabled']}")
        print(f"Watch directories: {detector.config['monitoring']['watch_directories']}")
        print(f"Scan interval: {detector.config['monitoring']['scan_interval_seconds']} seconds")
        print(f"Processed files: {len(detector.file_registry)}")
        
    elif args.action == 'config':
        print("⚙️ Current Configuration:")
        print(json.dumps(detector.config, indent=2))

if __name__ == "__main__":
    main()