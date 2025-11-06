"""
Unified Automatic Fraud Detection System
========================================
Single script for automatic file selection, anomaly detection analysis, and email reporting
Author: AI Assistant
Date: November 6, 2025
"""

import os
import sys
import time
import json
import pandas as pd
import numpy as np
import smtplib
import logging
import hashlib
import threading
from datetime import datetime, timedelta
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Machine Learning and Anomaly Detection
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

class UnifiedFraudDetectionSystem:
    """
    Complete fraud detection system with automatic file selection,
    anomaly detection analysis, and email reporting
    """
    
    def __init__(self, config_file='unified_fraud_config.json'):
        self.config_file = config_file
        self.setup_logging()
        self.config = self.load_configuration()
        self.file_registry = self.load_file_registry()
        self.running = False
        
        # Initialize ML components
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.anomaly_detector = IsolationForest(
            contamination=0.1,  # Expect 10% anomalies
            random_state=42,
            n_estimators=100
        )
        
        print("🔍 Unified Fraud Detection System Initialized")
        print("=" * 50)
        
    def setup_logging(self):
        """Setup comprehensive logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('unified_fraud_detection.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def load_configuration(self):
        """Load or create system configuration"""
        default_config = {
            "file_monitoring": {
                "enabled": True,
                "watch_directories": [".", "data", "input", "manual_files", "Downloads"],
                "file_extensions": [".csv", ".CSV"],
                "scan_interval_seconds": 30,
                "exclude_patterns": ["*temp*", "*backup*", "*test*", "archived_*"],
                "min_file_size_kb": 1,
                "max_file_size_mb": 1000
            },
            "anomaly_detection": {
                "enabled": True,
                "contamination_rate": 0.1,
                "min_samples_for_training": 100,
                "feature_selection_auto": True,
                "outlier_methods": ["isolation_forest", "statistical", "clustering"],
                "confidence_threshold": 0.7,
                "algorithms": {
                    "isolation_forest": {
                        "n_estimators": 100,
                        "contamination": 0.1,
                        "random_state": 42
                    },
                    "statistical": {
                        "z_score_threshold": 3.0,
                        "modified_z_score_threshold": 3.5
                    }
                }
            },
            "email_reporting": {
                "enabled": True,
                "recipient": "sah706178@gmail.com",
                "sender_config_file": "email_config.json",
                "send_immediate_alerts": True,
                "send_summary_reports": True,
                "include_visualizations": True,
                "attach_analysis_data": True,
                "report_template": "comprehensive"
            },
            "analysis_settings": {
                "auto_column_detection": True,
                "require_fraud_column": False,
                "statistical_analysis": True,
                "pattern_detection": True,
                "time_series_analysis": True,
                "geographic_analysis": False,
                "merchant_analysis": True,
                "customer_profiling": True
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
        registry_file = 'unified_fraud_registry.json'
        
        if os.path.exists(registry_file):
            try:
                with open(registry_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading file registry: {e}")
                return {}
        return {}
    
    def save_file_registry(self):
        """Save file registry with proper JSON serialization"""
        registry_file = 'unified_fraud_registry.json'
        try:
            # Convert numpy types to native Python types for JSON serialization
            serializable_registry = {}
            for key, value in self.file_registry.items():
                serializable_entry = {}
                for k, v in value.items():
                    if hasattr(v, 'item'):  # numpy scalar
                        serializable_entry[k] = v.item()
                    elif isinstance(v, (np.int64, np.int32, np.float64, np.float32)):
                        serializable_entry[k] = float(v) if 'float' in str(type(v)) else int(v)
                    else:
                        serializable_entry[k] = v
                serializable_registry[key] = serializable_entry
            
            with open(registry_file, 'w') as f:
                json.dump(serializable_registry, f, indent=2)
        except Exception as e:
            self.logger.error(f"Error saving file registry: {e}")
    
    def get_file_hash(self, file_path):
        """Calculate file hash for duplicate detection"""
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
        try:
            file_stats = os.stat(file_path)
            file_size = file_stats.st_size
            file_mtime = file_stats.st_mtime
            file_hash = self.get_file_hash(file_path)
            
            if not file_hash:
                return False
            
            file_key = os.path.abspath(file_path)
            
            if file_key in self.file_registry:
                registry_entry = self.file_registry[file_key]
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
        except Exception as e:
            self.logger.error(f"Error checking file {file_path}: {e}")
            return False
    
    def scan_for_files(self):
        """Scan directories for new CSV files"""
        new_files = []
        
        for directory in self.config['file_monitoring']['watch_directories']:
            if not os.path.exists(directory):
                continue
            
            try:
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        # Check file extension
                        if any(file.endswith(ext) for ext in self.config['file_monitoring']['file_extensions']):
                            file_path = os.path.join(root, file)
                            
                            # Check exclude patterns
                            exclude = False
                            for pattern in self.config['file_monitoring']['exclude_patterns']:
                                if pattern.replace('*', '') in file_path:
                                    exclude = True
                                    break
                            
                            if exclude:
                                continue
                            
                            # Check file size
                            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
                            min_size = self.config['file_monitoring']['min_file_size_kb'] / 1024
                            max_size = self.config['file_monitoring']['max_file_size_mb']
                            
                            if file_size_mb < min_size or file_size_mb > max_size:
                                continue
                            
                            # Check if file is new
                            if self.is_file_new(file_path):
                                new_files.append(file_path)
                                self.logger.info(f"New file detected: {file_path}")
                                
            except Exception as e:
                self.logger.error(f"Error scanning directory {directory}: {e}")
        
        return new_files
    
    def detect_columns(self, df):
        """Intelligent column detection for fraud analysis"""
        columns = df.columns.tolist()
        lower_columns = [col.lower() for col in columns]
        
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
            'amount': ['amount', 'value', 'sum', 'total', 'price', 'cost', 'debit', 'credit', 'payment', 'transaction_amount'],
            'fraud': ['fraud', 'fraudulent', 'is_fraud', 'flag', 'status', 'label', 'class', 'target', 'anomaly', 'isFraud'],
            'customer': ['customer', 'client', 'user', 'account', 'holder', 'name', 'customer_id', 'user_id', 'nameorig'],
            'merchant': ['merchant', 'vendor', 'shop', 'store', 'business', 'company', 'merchant_id', 'namedest'],
            'category': ['category', 'type', 'class', 'group', 'sector', 'merchant_category', 'transaction_type'],
            'transaction_id': ['id', 'transaction_id', 'trans_id', 'reference', 'ref', 'step'],
            'date': ['date', 'time', 'timestamp', 'created', 'transaction_date', 'datetime'],
            'description': ['description', 'memo', 'note', 'details', 'comment', 'narrative']
        }
        
        for purpose, keywords in mapping_rules.items():
            for keyword in keywords:
                for i, col in enumerate(lower_columns):
                    if keyword in col or col in keyword:
                        column_mapping[purpose] = columns[i]
                        break
                if column_mapping[purpose]:
                    break
        
        return column_mapping
    
    def prepare_features(self, df, column_mapping):
        """Prepare features for anomaly detection"""
        feature_columns = []
        df_processed = df.copy()
        
        # Get numeric columns
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Process amount column
        if column_mapping['amount'] and column_mapping['amount'] in df.columns:
            amount_col = column_mapping['amount']
            if pd.api.types.is_numeric_dtype(df[amount_col]):
                feature_columns.append(amount_col)
                # Create amount-based features
                df_processed[f'{amount_col}_log'] = np.log1p(df[amount_col].abs())
                df_processed[f'{amount_col}_sqrt'] = np.sqrt(df[amount_col].abs())
                feature_columns.extend([f'{amount_col}_log', f'{amount_col}_sqrt'])
        
        # Process categorical columns
        categorical_features = []
        for col_type, col_name in column_mapping.items():
            if col_name and col_name in df.columns and col_type in ['customer', 'merchant', 'category']:
                if df[col_name].dtype == 'object':
                    # Encode categorical variables
                    if col_name not in self.label_encoders:
                        self.label_encoders[col_name] = LabelEncoder()
                        df_processed[f'{col_name}_encoded'] = self.label_encoders[col_name].fit_transform(df[col_name].astype(str))
                    else:
                        # Handle unseen categories
                        unique_values = df[col_name].unique()
                        known_values = self.label_encoders[col_name].classes_
                        new_values = set(unique_values) - set(known_values)
                        
                        if new_values:
                            # Add new values to encoder
                            all_values = list(known_values) + list(new_values)
                            self.label_encoders[col_name].classes_ = np.array(all_values)
                        
                        df_processed[f'{col_name}_encoded'] = self.label_encoders[col_name].transform(df[col_name].astype(str))
                    
                    categorical_features.append(f'{col_name}_encoded')
        
        feature_columns.extend(categorical_features)
        
        # Add all other numeric columns
        for col in numeric_columns:
            if col not in feature_columns and col != column_mapping.get('fraud'):
                feature_columns.append(col)
        
        # Create additional statistical features
        if len(feature_columns) > 0:
            # Transaction frequency features (if we have customer/merchant info)
            if column_mapping['customer'] and column_mapping['customer'] in df.columns:
                customer_counts = df[column_mapping['customer']].value_counts()
                df_processed['customer_transaction_count'] = df[column_mapping['customer']].map(customer_counts)
                feature_columns.append('customer_transaction_count')
            
            if column_mapping['merchant'] and column_mapping['merchant'] in df.columns:
                merchant_counts = df[column_mapping['merchant']].value_counts()
                df_processed['merchant_transaction_count'] = df[column_mapping['merchant']].map(merchant_counts)
                feature_columns.append('merchant_transaction_count')
        
        # Ensure we have features
        if len(feature_columns) == 0:
            # Use all numeric columns as fallback
            feature_columns = numeric_columns
        
        return df_processed, feature_columns
    
    def perform_anomaly_detection(self, df, feature_columns):
        """Perform comprehensive anomaly detection"""
        results = {
            'total_transactions': len(df),
            'anomalies_detected': 0,
            'anomaly_percentage': 0.0,
            'methods_used': [],
            'feature_importance': {},
            'anomaly_scores': [],
            'predictions': [],
            'confidence_scores': []
        }
        
        if len(feature_columns) == 0:
            self.logger.warning("No suitable features found for anomaly detection")
            return results
        
        try:
            # Prepare feature matrix
            X = df[feature_columns].copy()
            
            # Handle missing values
            X = X.fillna(X.median() if X.select_dtypes(include=[np.number]).shape[1] > 0 else 0)
            
            # Handle infinite values
            X = X.replace([np.inf, -np.inf], np.nan).fillna(0)
            
            if X.shape[0] < self.config['anomaly_detection']['min_samples_for_training']:
                self.logger.warning(f"Insufficient samples for training: {X.shape[0]}")
                return results
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Method 1: Isolation Forest
            if 'isolation_forest' in self.config['anomaly_detection']['outlier_methods']:
                self.logger.info("Running Isolation Forest anomaly detection...")
                
                iso_forest = IsolationForest(
                    contamination=self.config['anomaly_detection']['contamination_rate'],
                    random_state=42,
                    n_estimators=self.config['anomaly_detection']['algorithms']['isolation_forest']['n_estimators']
                )
                
                predictions = iso_forest.fit_predict(X_scaled)
                anomaly_scores = iso_forest.decision_function(X_scaled)
                
                # Convert to binary (1 for normal, 0 for anomaly)
                predictions_binary = (predictions == 1).astype(int)
                anomalies = (predictions == -1).sum()
                
                results['methods_used'].append('isolation_forest')
                results['anomaly_scores'] = anomaly_scores.tolist()
                results['predictions'] = predictions_binary.tolist()
                results['anomalies_detected'] = anomalies
                results['anomaly_percentage'] = (anomalies / len(df)) * 100
                
                self.logger.info(f"Isolation Forest detected {anomalies} anomalies ({results['anomaly_percentage']:.2f}%)")
            
            # Method 2: Statistical Outlier Detection (Z-score)
            if 'statistical' in self.config['anomaly_detection']['outlier_methods']:
                self.logger.info("Running statistical outlier detection...")
                
                z_threshold = self.config['anomaly_detection']['algorithms']['statistical']['z_score_threshold']
                
                # Calculate Z-scores for numeric columns
                numeric_features = X.select_dtypes(include=[np.number]).columns
                if len(numeric_features) > 0:
                    z_scores = np.abs((X[numeric_features] - X[numeric_features].mean()) / X[numeric_features].std())
                    statistical_outliers = (z_scores > z_threshold).any(axis=1)
                    
                    stat_anomalies = statistical_outliers.sum()
                    
                    if 'isolation_forest' not in results['methods_used']:
                        results['predictions'] = (~statistical_outliers).astype(int).tolist()
                        results['anomalies_detected'] = stat_anomalies
                        results['anomaly_percentage'] = (stat_anomalies / len(df)) * 100
                    
                    results['methods_used'].append('statistical')
                    self.logger.info(f"Statistical method detected {stat_anomalies} outliers")
            
            # Calculate feature importance (for Isolation Forest)
            if 'isolation_forest' in results['methods_used']:
                # Simple feature importance based on variance in anomaly scores
                for i, feature in enumerate(feature_columns):
                    if i < len(X_scaled[0]):  # Ensure we don't go out of bounds
                        feature_values = X_scaled[:, i]
                        variance = np.var(feature_values)
                        results['feature_importance'][feature] = float(variance)
            
            # Calculate confidence scores
            if results['anomaly_scores']:
                # Normalize anomaly scores to confidence scores (0-1)
                scores = np.array(results['anomaly_scores'])
                normalized_scores = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)
                results['confidence_scores'] = normalized_scores.tolist()
            
        except Exception as e:
            self.logger.error(f"Error in anomaly detection: {e}")
            results['error'] = str(e)
        
        return results
    
    def generate_analysis_summary(self, df, column_mapping, anomaly_results):
        """Generate comprehensive analysis summary"""
        summary = {
            'file_info': {
                'total_rows': len(df),
                'total_columns': len(df.columns),
                'column_names': df.columns.tolist(),
                'file_size_mb': 0,  # Will be filled by caller
                'processing_time': datetime.now().isoformat()
            },
            'column_mapping': column_mapping,
            'data_quality': {
                'missing_values': df.isnull().sum().to_dict(),
                'duplicate_rows': int(df.duplicated().sum()),
                'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()}
            },
            'statistical_summary': {},
            'anomaly_analysis': anomaly_results,
            'fraud_insights': {},
            'recommendations': []
        }
        
        # Convert numpy types to native Python types for JSON serialization
        for col, count in summary['data_quality']['missing_values'].items():
            if hasattr(count, 'item'):
                summary['data_quality']['missing_values'][col] = count.item()
            else:
                summary['data_quality']['missing_values'][col] = int(count)
        
        # Statistical summary for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            stats = df[col].describe()
            summary['statistical_summary'][col] = {
                'mean': float(stats['mean']),
                'std': float(stats['std']),
                'min': float(stats['min']),
                'max': float(stats['max']),
                'median': float(stats['50%'])
            }
        
        # Fraud insights
        if column_mapping['fraud'] and column_mapping['fraud'] in df.columns:
            fraud_col = column_mapping['fraud']
            fraud_rate = df[fraud_col].mean() if pd.api.types.is_numeric_dtype(df[fraud_col]) else 0
            summary['fraud_insights']['actual_fraud_rate'] = float(fraud_rate * 100)
            summary['fraud_insights']['has_fraud_labels'] = True
        else:
            summary['fraud_insights']['has_fraud_labels'] = False
        
        # Anomaly vs actual fraud comparison
        if anomaly_results['anomalies_detected'] > 0:
            summary['fraud_insights']['anomaly_fraud_rate'] = anomaly_results['anomaly_percentage']
            
            if summary['fraud_insights']['has_fraud_labels']:
                actual_rate = summary['fraud_insights']['actual_fraud_rate']
                anomaly_rate = anomaly_results['anomaly_percentage']
                difference = abs(actual_rate - anomaly_rate)
                
                if difference < 2:
                    summary['fraud_insights']['detection_accuracy'] = 'High'
                elif difference < 5:
                    summary['fraud_insights']['detection_accuracy'] = 'Medium'
                else:
                    summary['fraud_insights']['detection_accuracy'] = 'Low'
        
        # Generate recommendations
        if anomaly_results['anomaly_percentage'] > 10:
            summary['recommendations'].append("High anomaly rate detected - investigate data quality")
        
        if anomaly_results['anomaly_percentage'] < 1:
            summary['recommendations'].append("Very low anomaly rate - consider adjusting detection sensitivity")
        
        if summary['data_quality']['duplicate_rows'] > 0:
            summary['recommendations'].append("Duplicate rows found - consider data cleaning")
        
        missing_pct = sum(summary['data_quality']['missing_values'].values()) / (len(df) * len(df.columns)) * 100
        if missing_pct > 10:
            summary['recommendations'].append("High percentage of missing values - review data collection process")
        
        return summary
    
    def send_email_report(self, file_path, analysis_summary):
        """Send comprehensive email report with size optimization"""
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
            msg['Subject'] = f"🔍 Unified Fraud Analysis Report: {os.path.basename(file_path)}"
            msg['From'] = email_config['email']
            msg['To'] = self.config['email_reporting']['recipient']
            
            # Generate optimized HTML report (compress for large datasets)
            file_size_mb = analysis_summary['file_info'].get('file_size_mb', 0)
            total_rows = analysis_summary['file_info'].get('total_rows', 0)
            
            # Use condensed report for large files
            if total_rows > 100000 or file_size_mb > 50:
                html_content = self.generate_condensed_html_report(file_path, analysis_summary)
                self.logger.info(f"Using condensed report format for large file ({total_rows:,} rows)")
            else:
                html_content = self.generate_html_report(file_path, analysis_summary)
            
            msg.attach(MIMEText(html_content, 'html'))
            
            # Attach simplified analysis data for large files
            if self.config['email_reporting']['attach_analysis_data']:
                # Create compressed summary for large datasets
                if total_rows > 100000:
                    compressed_summary = self.create_compressed_summary(analysis_summary)
                    json_data = json.dumps(compressed_summary, indent=2, default=str)
                else:
                    json_data = json.dumps(analysis_summary, indent=2, default=str)
                
                # Only attach if size is reasonable (< 20MB)
                if len(json_data.encode('utf-8')) < 20 * 1024 * 1024:
                    json_attachment = MIMEBase('application', 'json')
                    json_attachment.set_payload(json_data)
                    encoders.encode_base64(json_attachment)
                    json_attachment.add_header(
                        'Content-Disposition',
                        f'attachment; filename="fraud_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json"'
                    )
                    msg.attach(json_attachment)
                else:
                    self.logger.info("Skipping JSON attachment due to large size")
            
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
    
    def generate_html_report(self, file_path, analysis_summary):
        """Generate comprehensive HTML email report"""
        file_info = analysis_summary['file_info']
        column_mapping = analysis_summary['column_mapping']
        anomaly_results = analysis_summary['anomaly_analysis']
        fraud_insights = analysis_summary['fraud_insights']
        
        # Determine alert level
        anomaly_pct = anomaly_results['anomaly_percentage']
        if anomaly_pct > 15:
            alert_level = "HIGH"
            alert_color = "#dc3545"
        elif anomaly_pct > 5:
            alert_level = "MEDIUM"
            alert_color = "#ffc107"
        else:
            alert_level = "LOW"
            alert_color = "#28a745"
        
        html_report = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 2.5em; font-weight: 300; }}
                .header p {{ margin: 10px 0 0 0; font-size: 1.2em; opacity: 0.9; }}
                .alert-banner {{ background-color: {alert_color}; color: white; padding: 15px; text-align: center; font-weight: bold; font-size: 1.2em; }}
                .section {{ padding: 30px; border-bottom: 1px solid #eee; }}
                .section:last-child {{ border-bottom: none; }}
                .section h2 {{ color: #333; margin-top: 0; font-size: 1.8em; border-bottom: 2px solid #667eea; padding-bottom: 10px; }}
                .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }}
                .metric-card {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 20px; border-radius: 8px; text-align: center; }}
                .metric-card h3 {{ margin: 0 0 10px 0; font-size: 2em; }}
                .metric-card p {{ margin: 0; font-size: 1.1em; opacity: 0.9; }}
                .data-table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                .data-table th, .data-table td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                .data-table th {{ background-color: #f8f9fa; font-weight: 600; color: #333; }}
                .data-table tr:hover {{ background-color: #f5f5f5; }}
                .success {{ color: #28a745; font-weight: bold; }}
                .warning {{ color: #ffc107; font-weight: bold; }}
                .danger {{ color: #dc3545; font-weight: bold; }}
                .info {{ color: #007bff; font-weight: bold; }}
                .chart-container {{ background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; }}
                .recommendation {{ background: #e3f2fd; border-left: 4px solid #2196f3; padding: 15px; margin: 10px 0; }}
                .footer {{ background: #333; color: white; padding: 20px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 Unified Fraud Detection Report</h1>
                    <p>File: {os.path.basename(file_path)}</p>
                    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="alert-banner">
                    🚨 FRAUD ALERT LEVEL: {alert_level} - {anomaly_results['anomalies_detected']} anomalies detected ({anomaly_pct:.2f}%)
                </div>
                
                <div class="section">
                    <h2>📊 Executive Summary</h2>
                    <div class="metrics-grid">
                        <div class="metric-card">
                            <h3>{file_info['total_rows']:,}</h3>
                            <p>Total Transactions</p>
                        </div>
                        <div class="metric-card">
                            <h3>{anomaly_results['anomalies_detected']:,}</h3>
                            <p>Anomalies Detected</p>
                        </div>
                        <div class="metric-card">
                            <h3>{anomaly_pct:.2f}%</h3>
                            <p>Anomaly Rate</p>
                        </div>
                        <div class="metric-card">
                            <h3>{len(anomaly_results['methods_used'])}</h3>
                            <p>Detection Methods</p>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>🎯 Anomaly Detection Results</h2>
                    <table class="data-table">
                        <tr>
                            <th>Metric</th>
                            <th>Value</th>
                            <th>Status</th>
                        </tr>
                        <tr>
                            <td>Total Transactions Analyzed</td>
                            <td>{file_info['total_rows']:,}</td>
                            <td><span class="info">Processed</span></td>
                        </tr>
                        <tr>
                            <td>Anomalies Detected</td>
                            <td>{anomaly_results['anomalies_detected']:,}</td>
                            <td><span class="{'danger' if anomaly_pct > 10 else 'warning' if anomaly_pct > 5 else 'success'}">{alert_level}</span></td>
                        </tr>
                        <tr>
                            <td>Anomaly Percentage</td>
                            <td>{anomaly_pct:.2f}%</td>
                            <td><span class="{'danger' if anomaly_pct > 10 else 'warning' if anomaly_pct > 5 else 'success'}">{alert_level} Risk</span></td>
                        </tr>
                        <tr>
                            <td>Detection Methods Used</td>
                            <td>{', '.join(anomaly_results['methods_used'])}</td>
                            <td><span class="success">Active</span></td>
                        </tr>
        """
        
        # Add fraud comparison if available
        if fraud_insights.get('has_fraud_labels'):
            html_report += f"""
                        <tr>
                            <td>Actual Fraud Rate</td>
                            <td>{fraud_insights['actual_fraud_rate']:.2f}%</td>
                            <td><span class="info">Ground Truth</span></td>
                        </tr>
                        <tr>
                            <td>Detection Accuracy</td>
                            <td>{fraud_insights.get('detection_accuracy', 'N/A')}</td>
                            <td><span class="{'success' if fraud_insights.get('detection_accuracy') == 'High' else 'warning' if fraud_insights.get('detection_accuracy') == 'Medium' else 'danger'}">{fraud_insights.get('detection_accuracy', 'N/A')}</span></td>
                        </tr>
            """
        
        html_report += """
                    </table>
                </div>
                
                <div class="section">
                    <h2>🔍 File Structure Analysis</h2>
                    <table class="data-table">
                        <tr><th>Column Name</th><th>Data Type</th><th>Fraud Purpose</th><th>Status</th></tr>
        """
        
        # Add column information
        for col in file_info['column_names']:
            data_type = analysis_summary['data_quality']['data_types'].get(col, 'Unknown')
            purpose = next((k for k, v in column_mapping.items() if v == col), 'General')
            status = "✅ Mapped" if purpose != 'General' else "➖ General"
            html_report += f"<tr><td>{col}</td><td>{data_type}</td><td>{purpose.title()}</td><td>{status}</td></tr>"
        
        html_report += """
                    </table>
                </div>
                
                <div class="section">
                    <h2>🎯 Column Mapping Results</h2>
                    <table class="data-table">
                        <tr><th>Purpose</th><th>Detected Column</th><th>Status</th><th>Impact</th></tr>
        """
        
        # Add column mappings with impact assessment
        impact_map = {
            'amount': 'Critical for anomaly detection',
            'fraud': 'Validation and accuracy measurement',
            'customer': 'Customer behavior analysis',
            'merchant': 'Merchant risk profiling',
            'category': 'Transaction type analysis',
            'transaction_id': 'Unique identification',
            'date': 'Time series analysis',
            'description': 'Text analysis and patterns'
        }
        
        for purpose, column in column_mapping.items():
            status = "✅ Found" if column else "❌ Not Found"
            impact = impact_map.get(purpose, 'General analysis')
            html_report += f"<tr><td>{purpose.title()}</td><td>{column or 'None'}</td><td>{status}</td><td>{impact}</td></tr>"
        
        html_report += """
                    </table>
                </div>
                
                <div class="section">
                    <h2>📈 Data Quality Assessment</h2>
                    <div class="chart-container">
                        <h3>Quality Metrics</h3>
                        <table class="data-table">
                            <tr><th>Metric</th><th>Value</th><th>Assessment</th></tr>
        """
        
        # Data quality metrics
        total_missing = sum(analysis_summary['data_quality']['missing_values'].values())
        missing_pct = (total_missing / (file_info['total_rows'] * file_info['total_columns'])) * 100
        duplicate_pct = (analysis_summary['data_quality']['duplicate_rows'] / file_info['total_rows']) * 100
        
        html_report += f"""
                            <tr>
                                <td>Missing Values</td>
                                <td>{total_missing:,} ({missing_pct:.2f}%)</td>
                                <td><span class="{'success' if missing_pct < 5 else 'warning' if missing_pct < 15 else 'danger'}">{'Excellent' if missing_pct < 5 else 'Good' if missing_pct < 15 else 'Poor'}</span></td>
                            </tr>
                            <tr>
                                <td>Duplicate Rows</td>
                                <td>{analysis_summary['data_quality']['duplicate_rows']:,} ({duplicate_pct:.2f}%)</td>
                                <td><span class="{'success' if duplicate_pct < 1 else 'warning' if duplicate_pct < 5 else 'danger'}">{'Excellent' if duplicate_pct < 1 else 'Good' if duplicate_pct < 5 else 'Poor'}</span></td>
                            </tr>
                            <tr>
                                <td>Data Completeness</td>
                                <td>{100 - missing_pct:.2f}%</td>
                                <td><span class="{'success' if missing_pct < 5 else 'warning' if missing_pct < 15 else 'danger'}">{'High' if missing_pct < 5 else 'Medium' if missing_pct < 15 else 'Low'}</span></td>
                            </tr>
        """
        
        html_report += """
                        </table>
                    </div>
                </div>
        """
        
        # Add feature importance if available
        if anomaly_results.get('feature_importance'):
            html_report += """
                <div class="section">
                    <h2>🎯 Feature Importance Analysis</h2>
                    <table class="data-table">
                        <tr><th>Feature</th><th>Importance Score</th><th>Impact Level</th></tr>
            """
            
            # Sort features by importance
            sorted_features = sorted(anomaly_results['feature_importance'].items(), 
                                   key=lambda x: x[1], reverse=True)
            
            for feature, score in sorted_features[:10]:  # Top 10 features
                impact = "High" if score > 1.0 else "Medium" if score > 0.5 else "Low"
                impact_class = "success" if impact == "High" else "warning" if impact == "Medium" else "info"
                html_report += f"<tr><td>{feature}</td><td>{score:.4f}</td><td><span class='{impact_class}'>{impact}</span></td></tr>"
            
            html_report += """
                    </table>
                </div>
            """
        
        # Add recommendations
        if analysis_summary.get('recommendations'):
            html_report += """
                <div class="section">
                    <h2>💡 Recommendations</h2>
            """
            
            for recommendation in analysis_summary['recommendations']:
                html_report += f'<div class="recommendation">💡 {recommendation}</div>'
            
            html_report += """
                </div>
            """
        
        # Statistical summary for key columns
        if analysis_summary.get('statistical_summary'):
            html_report += """
                <div class="section">
                    <h2>📊 Statistical Summary</h2>
                    <table class="data-table">
                        <tr><th>Column</th><th>Mean</th><th>Std Dev</th><th>Min</th><th>Max</th><th>Median</th></tr>
            """
            
            for col, stats in analysis_summary['statistical_summary'].items():
                html_report += f"""
                    <tr>
                        <td>{col}</td>
                        <td>{stats['mean']:.2f}</td>
                        <td>{stats['std']:.2f}</td>
                        <td>{stats['min']:.2f}</td>
                        <td>{stats['max']:.2f}</td>
                        <td>{stats['median']:.2f}</td>
                    </tr>
                """
            
            html_report += """
                    </table>
                </div>
            """
        
        html_report += f"""
                <div class="footer">
                    <p>Unified Fraud Detection System | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>File: {file_path} | Total Processing Time: {datetime.now().strftime('%H:%M:%S')}</p>
                    <p>🔒 Confidential Report - Fraud Analysis Results</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_report
    
    def create_compressed_summary(self, analysis_summary):
        """Create compressed version of analysis summary for large datasets"""
        compressed = {
            'file_info': {
                'total_rows': analysis_summary['file_info']['total_rows'],
                'total_columns': analysis_summary['file_info']['total_columns'],
                'file_size_mb': analysis_summary['file_info']['file_size_mb'],
                'processing_time': analysis_summary['file_info']['processing_time']
            },
            'column_mapping': analysis_summary['column_mapping'],
            'anomaly_analysis': {
                'total_transactions': analysis_summary['anomaly_analysis']['total_transactions'],
                'anomalies_detected': analysis_summary['anomaly_analysis']['anomalies_detected'],
                'anomaly_percentage': analysis_summary['anomaly_analysis']['anomaly_percentage'],
                'methods_used': analysis_summary['anomaly_analysis']['methods_used'],
                # Exclude large arrays like anomaly_scores and predictions
                'feature_importance': dict(list(analysis_summary['anomaly_analysis'].get('feature_importance', {}).items())[:10])  # Top 10 features only
            },
            'data_quality': analysis_summary['data_quality'],
            'fraud_insights': analysis_summary['fraud_insights'],
            'recommendations': analysis_summary['recommendations']
        }
        return compressed
    
    def generate_condensed_html_report(self, file_path, analysis_summary):
        """Generate condensed HTML email report for large datasets"""
        file_info = analysis_summary['file_info']
        column_mapping = analysis_summary['column_mapping']
        anomaly_results = analysis_summary['anomaly_analysis']
        fraud_insights = analysis_summary['fraud_insights']
        
        # Determine alert level
        anomaly_pct = anomaly_results['anomaly_percentage']
        if anomaly_pct > 15:
            alert_level = "HIGH"
            alert_color = "#dc3545"
        elif anomaly_pct > 5:
            alert_level = "MEDIUM"
            alert_color = "#ffc107"
        else:
            alert_level = "LOW"
            alert_color = "#28a745"
        
        # Condensed report for large datasets
        html_report = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 800px; margin: 0 auto; background-color: white; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; }}
                .header h1 {{ margin: 0; font-size: 2em; font-weight: 300; }}
                .header p {{ margin: 5px 0 0 0; font-size: 1em; opacity: 0.9; }}
                .alert-banner {{ background-color: {alert_color}; color: white; padding: 15px; text-align: center; font-weight: bold; font-size: 1.2em; }}
                .section {{ padding: 20px; border-bottom: 1px solid #eee; }}
                .section:last-child {{ border-bottom: none; }}
                .section h2 {{ color: #333; margin-top: 0; font-size: 1.5em; border-bottom: 2px solid #667eea; padding-bottom: 8px; }}
                .metrics-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin: 15px 0; }}
                .metric-card {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 15px; border-radius: 8px; text-align: center; }}
                .metric-card h3 {{ margin: 0 0 5px 0; font-size: 1.5em; }}
                .metric-card p {{ margin: 0; font-size: 0.9em; opacity: 0.9; }}
                .summary-table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                .summary-table th, .summary-table td {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }}
                .summary-table th {{ background-color: #f8f9fa; font-weight: 600; color: #333; }}
                .success {{ color: #28a745; font-weight: bold; }}
                .warning {{ color: #ffc107; font-weight: bold; }}
                .danger {{ color: #dc3545; font-weight: bold; }}
                .info {{ color: #007bff; font-weight: bold; }}
                .footer {{ background: #333; color: white; padding: 15px; text-align: center; font-size: 0.9em; }}
                .note {{ background: #e8f4fd; border-left: 4px solid #2196f3; padding: 10px; margin: 15px 0; font-size: 0.9em; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 Fraud Detection Report (Large Dataset)</h1>
                    <p>File: {os.path.basename(file_path)}</p>
                    <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="alert-banner">
                    🚨 ALERT LEVEL: {alert_level} - {anomaly_results['anomalies_detected']:,} anomalies detected ({anomaly_pct:.2f}%)
                </div>
                
                <div class="note">
                    📋 <strong>Large Dataset Report:</strong> This is a condensed report optimized for datasets with {file_info['total_rows']:,} rows. 
                    Full details are available in the system logs.
                </div>
                
                <div class="section">
                    <h2>📊 Executive Summary</h2>
                    <div class="metrics-grid">
                        <div class="metric-card">
                            <h3>{file_info['total_rows']:,}</h3>
                            <p>Total Records</p>
                        </div>
                        <div class="metric-card">
                            <h3>{anomaly_results['anomalies_detected']:,}</h3>
                            <p>Anomalies</p>
                        </div>
                        <div class="metric-card">
                            <h3>{anomaly_pct:.1f}%</h3>
                            <p>Risk Rate</p>
                        </div>
                        <div class="metric-card">
                            <h3>{file_info['file_size_mb']:.1f}MB</h3>
                            <p>File Size</p>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>🎯 Detection Results</h2>
                    <table class="summary-table">
                        <tr><th>Metric</th><th>Value</th><th>Status</th></tr>
                        <tr>
                            <td>Total Transactions</td>
                            <td>{file_info['total_rows']:,}</td>
                            <td><span class="info">Processed</span></td>
                        </tr>
                        <tr>
                            <td>Anomalies Detected</td>
                            <td>{anomaly_results['anomalies_detected']:,}</td>
                            <td><span class="{'danger' if anomaly_pct > 10 else 'warning' if anomaly_pct > 5 else 'success'}">{alert_level}</span></td>
                        </tr>
                        <tr>
                            <td>Processing Time</td>
                            <td>{analysis_summary.get('processing_time_seconds', 0):.1f} seconds</td>
                            <td><span class="success">Completed</span></td>
                        </tr>
                        <tr>
                            <td>Detection Methods</td>
                            <td>{', '.join(anomaly_results['methods_used'])}</td>
                            <td><span class="success">Active</span></td>
                        </tr>
                    </table>
                </div>
                
                <div class="section">
                    <h2>📋 Column Analysis</h2>
                    <table class="summary-table">
                        <tr><th>Purpose</th><th>Column Found</th><th>Status</th></tr>
        """
        
        # Add key column mappings only
        key_columns = ['amount', 'fraud', 'customer', 'merchant']
        for purpose in key_columns:
            column = column_mapping.get(purpose)
            status = "✅ Found" if column else "❌ Missing"
            html_report += f"<tr><td>{purpose.title()}</td><td>{column or 'None'}</td><td>{status}</td></tr>"
        
        html_report += """
                    </table>
                </div>
                
                <div class="section">
                    <h2>📈 Data Quality</h2>
                    <table class="summary-table">
        """
        
        # Data quality summary
        total_missing = sum(analysis_summary['data_quality']['missing_values'].values())
        missing_pct = (total_missing / (file_info['total_rows'] * file_info['total_columns'])) * 100
        duplicate_pct = (analysis_summary['data_quality']['duplicate_rows'] / file_info['total_rows']) * 100
        
        html_report += f"""
                        <tr>
                            <td>Data Completeness</td>
                            <td>{100 - missing_pct:.1f}%</td>
                            <td><span class="{'success' if missing_pct < 5 else 'warning' if missing_pct < 15 else 'danger'}">{'Excellent' if missing_pct < 5 else 'Good' if missing_pct < 15 else 'Poor'}</span></td>
                        </tr>
                        <tr>
                            <td>Duplicate Rate</td>
                            <td>{duplicate_pct:.2f}%</td>
                            <td><span class="{'success' if duplicate_pct < 1 else 'warning' if duplicate_pct < 5 else 'danger'}">{'Low' if duplicate_pct < 1 else 'Medium' if duplicate_pct < 5 else 'High'}</span></td>
                        </tr>
        """
        
        # Add fraud comparison if available
        if fraud_insights.get('has_fraud_labels'):
            html_report += f"""
                        <tr>
                            <td>Actual vs Detected</td>
                            <td>{fraud_insights['actual_fraud_rate']:.1f}% vs {anomaly_pct:.1f}%</td>
                            <td><span class="{'success' if fraud_insights.get('detection_accuracy') == 'High' else 'warning' if fraud_insights.get('detection_accuracy') == 'Medium' else 'danger'}">{fraud_insights.get('detection_accuracy', 'N/A')}</span></td>
                        </tr>
            """
        
        html_report += """
                    </table>
                </div>
        """
        
        # Add top recommendations only
        if analysis_summary.get('recommendations'):
            html_report += """
                <div class="section">
                    <h2>💡 Key Recommendations</h2>
            """
            
            for i, recommendation in enumerate(analysis_summary['recommendations'][:3]):  # Top 3 only
                html_report += f'<div class="note">💡 {recommendation}</div>'
            
            if len(analysis_summary['recommendations']) > 3:
                html_report += f'<div class="note">📋 {len(analysis_summary["recommendations"]) - 3} additional recommendations available in full report.</div>'
            
            html_report += """
                </div>
            """
        
        html_report += f"""
                <div class="footer">
                    <p>Unified Fraud Detection System - Large Dataset Report</p>
                    <p>File: {os.path.basename(file_path)} | Processed: {file_info['total_rows']:,} rows in {analysis_summary.get('processing_time_seconds', 0):.1f}s</p>
                    <p>🔒 Confidential Analysis Results</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html_report
    
    def process_file(self, file_path):
        """Process a single file with complete analysis pipeline"""
        self.logger.info(f"Processing file: {file_path}")
        
        try:
            start_time = datetime.now()
            
            # Load and analyze file
            df = pd.read_csv(file_path)
            self.logger.info(f"Loaded {len(df)} rows, {len(df.columns)} columns")
            
            # Detect column structure
            column_mapping = self.detect_columns(df)
            mapped_columns = sum(1 for v in column_mapping.values() if v is not None)
            self.logger.info(f"Mapped {mapped_columns}/8 fraud-relevant columns")
            
            # Prepare features for anomaly detection
            df_processed, feature_columns = self.prepare_features(df, column_mapping)
            self.logger.info(f"Prepared {len(feature_columns)} features for analysis")
            
            # Perform anomaly detection
            anomaly_results = self.perform_anomaly_detection(df_processed, feature_columns)
            self.logger.info(f"Detected {anomaly_results['anomalies_detected']} anomalies ({anomaly_results['anomaly_percentage']:.2f}%)")
            
            # Generate comprehensive analysis summary
            analysis_summary = self.generate_analysis_summary(df, column_mapping, anomaly_results)
            analysis_summary['file_info']['file_size_mb'] = os.path.getsize(file_path) / (1024 * 1024)
            
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()
            analysis_summary['processing_time_seconds'] = processing_time
            
            self.logger.info(f"Analysis completed in {processing_time:.2f} seconds")
            
            # Send email report
            if self.config['email_reporting']['enabled']:
                email_sent = self.send_email_report(file_path, analysis_summary)
                if email_sent:
                    self.logger.info("Email report sent successfully")
                else:
                    self.logger.error("Failed to send email report")
            
            # Update file registry
            file_key = os.path.abspath(file_path)
            if file_key in self.file_registry:
                self.file_registry[file_key]['processed'] = True
                self.file_registry[file_key]['processed_at'] = datetime.now().isoformat()
                self.file_registry[file_key]['anomalies_detected'] = anomaly_results['anomalies_detected']
                self.file_registry[file_key]['anomaly_percentage'] = anomaly_results['anomaly_percentage']
                self.save_file_registry()
            
            print(f"\nANALYSIS COMPLETE!")
            print(f"File: {os.path.basename(file_path)}")
            print(f"Transactions: {len(df):,}")
            print(f"Anomalies: {anomaly_results['anomalies_detected']:,} ({anomaly_results['anomaly_percentage']:.2f}%)")
            print(f"Processing Time: {processing_time:.2f} seconds")
            if email_sent:
                print(f"Report sent to: {self.config['email_reporting']['recipient']}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing file {file_path}: {e}")
            return False
    
    def start_monitoring(self):
        """Start continuous file monitoring"""
        self.logger.info("🚀 Starting Unified Fraud Detection System")
        print("\n🔍 UNIFIED FRAUD DETECTION SYSTEM")
        print("=" * 50)
        print("🎯 Monitoring for new CSV files...")
        print("🤖 Anomaly detection enabled")
        print("📧 Email reports enabled")
        print(f"📁 Watching directories: {', '.join(self.config['file_monitoring']['watch_directories'])}")
        print(f"⏱️ Scan interval: {self.config['file_monitoring']['scan_interval_seconds']} seconds")
        print("\nPress Ctrl+C to stop monitoring")
        
        self.running = True
        scan_interval = self.config['file_monitoring']['scan_interval_seconds']
        
        try:
            while self.running:
                # Scan for new files
                new_files = self.scan_for_files()
                
                # Process each new file
                for file_path in new_files:
                    print(f"\n🔔 New file detected: {os.path.basename(file_path)}")
                    self.process_file(file_path)
                
                # Save registry if files were processed
                if new_files:
                    self.save_file_registry()
                
                # Wait before next scan
                time.sleep(scan_interval)
                
        except KeyboardInterrupt:
            self.logger.info("🛑 Monitoring stopped by user")
            print("\n🛑 Monitoring stopped")
        except Exception as e:
            self.logger.error(f"❌ Error in monitoring loop: {e}")
            print(f"\n❌ Error: {e}")
        finally:
            self.running = False
            print("👋 Unified Fraud Detection System stopped")
    
    def scan_once(self):
        """Perform single scan for new files"""
        print("\n🔍 Scanning for new CSV files...")
        new_files = self.scan_for_files()
        
        if not new_files:
            print("📁 No new files found")
            return
        
        print(f"📄 Found {len(new_files)} new file(s):")
        for file_path in new_files:
            print(f"  • {os.path.basename(file_path)}")
        
        print("\n🚀 Processing files...")
        for file_path in new_files:
            self.process_file(file_path)
        
        self.save_file_registry()
    
    def get_status(self):
        """Get system status"""
        return {
            'monitoring_enabled': self.config['file_monitoring']['enabled'],
            'anomaly_detection_enabled': self.config['anomaly_detection']['enabled'],
            'email_reporting_enabled': self.config['email_reporting']['enabled'],
            'watch_directories': self.config['file_monitoring']['watch_directories'],
            'scan_interval': self.config['file_monitoring']['scan_interval_seconds'],
            'processed_files': len(self.file_registry),
            'total_anomalies_detected': sum(entry.get('anomalies_detected', 0) for entry in self.file_registry.values()),
            'last_scan': datetime.now().isoformat()
        }

def main():
    """Main function for unified fraud detection system"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Unified Automatic Fraud Detection System')
    parser.add_argument('action', choices=['monitor', 'scan', 'status', 'config'], 
                       help='Action to perform')
    parser.add_argument('--file', help='Specific file to analyze')
    parser.add_argument('--daemon', action='store_true',
                       help='Run monitoring in background')
    
    args = parser.parse_args()
    
    # Initialize system
    system = UnifiedFraudDetectionSystem()
    
    if args.action == 'monitor':
        if args.daemon:
            # Run in background thread
            thread = threading.Thread(target=system.start_monitoring, daemon=True)
            thread.start()
            print("🔍 Unified fraud detection started in background")
            try:
                while thread.is_alive():
                    time.sleep(1)
            except KeyboardInterrupt:
                system.running = False
        else:
            system.start_monitoring()
            
    elif args.action == 'scan':
        if args.file:
            # Process specific file
            print(f"🎯 Analyzing specific file: {args.file}")
            if os.path.exists(args.file):
                system.process_file(args.file)
            else:
                print(f"❌ File not found: {args.file}")
        else:
            # Scan for new files
            system.scan_once()
            
    elif args.action == 'status':
        status = system.get_status()
        print("\n📊 UNIFIED FRAUD DETECTION STATUS")
        print("=" * 40)
        for key, value in status.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
            
    elif args.action == 'config':
        print("\n⚙️ Current Configuration:")
        print(json.dumps(system.config, indent=2))

if __name__ == "__main__":
    print("""
🔍 UNIFIED FRAUD DETECTION SYSTEM
==================================
Automatic file selection, anomaly detection, and email reporting
    
Usage Examples:
  python unified_fraud_system.py monitor          # Start monitoring
  python unified_fraud_system.py scan             # Scan once
  python unified_fraud_system.py scan --file data.csv  # Analyze specific file
  python unified_fraud_system.py status           # Show status
  python unified_fraud_system.py config           # Show configuration
    """)
    
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)