"""
Real-time Power BI Integration for Fraud Detection
==================================================
This script sets up real-time data streaming to Power BI
"""

import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime, timedelta
import time

class PowerBIRealTimeStreaming:
    def __init__(self, streaming_endpoint=None):
        """
        Initialize real-time streaming to Power BI
        
        Args:
            streaming_endpoint (str): Power BI streaming dataset endpoint URL
        """
        self.streaming_endpoint = streaming_endpoint
        self.df = None
        
    def setup_streaming_dataset_schema(self):
        """Create the schema for Power BI streaming dataset"""
        schema = {
            "name": "FraudDetectionStream",
            "tables": [
                {
                    "name": "RealTimeFraudMetrics",
                    "columns": [
                        {"name": "timestamp", "dataType": "DateTime"},
                        {"name": "fraud_rate", "dataType": "Double"},
                        {"name": "total_transactions", "dataType": "Int64"},
                        {"name": "fraud_count", "dataType": "Int64"},
                        {"name": "total_amount", "dataType": "Double"},
                        {"name": "fraud_amount", "dataType": "Double"},
                        {"name": "avg_transaction_amount", "dataType": "Double"},
                        {"name": "high_risk_customers", "dataType": "Int64"},
                        {"name": "critical_alerts", "dataType": "Int64"},
                        {"name": "risk_level", "dataType": "String"}
                    ]
                }
            ]
        }
        
        # Save schema for Power BI setup
        with open('powerbi_streaming_schema.json', 'w') as f:
            json.dump(schema, f, indent=2)
        
        print("✅ Streaming dataset schema saved to: powerbi_streaming_schema.json")
        print("📋 Use this schema to create a streaming dataset in Power BI Service")
        return schema
    
    def load_fraud_data(self):
        """Load and prepare fraud data for real-time analysis"""
        print("📊 Loading fraud data for real-time processing...")
        
        self.df = pd.read_csv('bs140513_032310.csv')
        
        # Clean data
        for col in ['customer', 'age', 'gender', 'zipcodeOri', 'merchant', 'zipMerchant', 'category']:
            if col in self.df.columns:
                self.df[col] = self.df[col].str.strip("'")
        
        self.df['age'] = pd.to_numeric(self.df['age'], errors='coerce')
        
        # Add timestamp simulation
        base_time = datetime.now() - timedelta(days=len(self.df.groupby('step')))
        self.df['simulated_timestamp'] = base_time + pd.to_timedelta(self.df['step'], unit='D')
        
        print(f"✅ Data loaded: {len(self.df):,} transactions")
        
    def calculate_real_time_metrics(self, window_hours=24):
        """Calculate real-time fraud metrics"""
        if self.df is None:
            self.load_fraud_data()
        
        # Get recent transactions (simulated)
        current_time = datetime.now()
        recent_data = self.df[
            self.df['simulated_timestamp'] >= (current_time - timedelta(hours=window_hours))
        ].copy()
        
        if len(recent_data) == 0:
            # Use last batch if no recent data
            recent_data = self.df.tail(1000).copy()
        
        # Calculate metrics
        total_transactions = len(recent_data)
        fraud_count = recent_data['fraud'].sum()
        fraud_rate = (fraud_count / total_transactions * 100) if total_transactions > 0 else 0
        
        total_amount = recent_data['amount'].sum()
        fraud_amount = recent_data[recent_data['fraud'] == 1]['amount'].sum()
        avg_amount = recent_data['amount'].mean()
        
        # High-risk customers (fraud rate > 50%)
        customer_risk = recent_data.groupby('customer')['fraud'].agg(['count', 'sum'])
        customer_risk['fraud_rate'] = customer_risk['sum'] / customer_risk['count']
        high_risk_customers = len(customer_risk[customer_risk['fraud_rate'] > 0.5])
        
        # Critical alerts (high fraud rate or large amounts)
        critical_alerts = len(recent_data[
            (recent_data['fraud'] == 1) & 
            ((recent_data['amount'] > recent_data['amount'].quantile(0.95)) | 
             (fraud_rate > 2.0))
        ])
        
        # Risk level determination
        if fraud_rate > 2.0:
            risk_level = "Critical"
        elif fraud_rate > 1.0:
            risk_level = "High"
        elif fraud_rate > 0.5:
            risk_level = "Medium"
        else:
            risk_level = "Low"
        
        metrics = {
            "timestamp": current_time.isoformat(),
            "fraud_rate": round(fraud_rate, 2),
            "total_transactions": total_transactions,
            "fraud_count": int(fraud_count),
            "total_amount": round(total_amount, 2),
            "fraud_amount": round(fraud_amount, 2),
            "avg_transaction_amount": round(avg_amount, 2),
            "high_risk_customers": high_risk_customers,
            "critical_alerts": critical_alerts,
            "risk_level": risk_level
        }
        
        return metrics
    
    def send_to_powerbi_stream(self, metrics):
        """Send metrics to Power BI streaming dataset"""
        if not self.streaming_endpoint:
            print("⚠️  No streaming endpoint configured. Set up streaming dataset in Power BI first.")
            return False
        
        try:
            # Format data for Power BI
            data = [metrics]  # Power BI expects array format
            
            headers = {'Content-Type': 'application/json'}
            response = requests.post(self.streaming_endpoint, 
                                   data=json.dumps(data), 
                                   headers=headers)
            
            if response.status_code == 200:
                print(f"✅ Data sent to Power BI: Fraud Rate {metrics['fraud_rate']}%")
                return True
            else:
                print(f"❌ Failed to send data to Power BI: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error sending to Power BI: {e}")
            return False
    
    def simulate_real_time_streaming(self, duration_minutes=60, interval_seconds=30):
        """Simulate real-time streaming for demonstration"""
        print(f"🚀 Starting real-time fraud monitoring simulation...")
        print(f"Duration: {duration_minutes} minutes, Interval: {interval_seconds} seconds")
        
        if not self.streaming_endpoint:
            print("💡 Simulation mode: No Power BI endpoint configured")
            print("📊 Metrics will be displayed in console")
        
        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        iteration = 0
        while datetime.now() < end_time:
            iteration += 1
            
            # Calculate current metrics
            metrics = self.calculate_real_time_metrics()
            
            # Display metrics
            print(f"\\n📊 Real-time Metrics (Iteration {iteration}):")
            print(f"   Timestamp: {metrics['timestamp']}")
            print(f"   Fraud Rate: {metrics['fraud_rate']}%")
            print(f"   Risk Level: {metrics['risk_level']}")
            print(f"   Total Transactions: {metrics['total_transactions']:,}")
            print(f"   Fraud Amount: ${metrics['fraud_amount']:,.2f}")
            print(f"   Critical Alerts: {metrics['critical_alerts']}")
            
            # Send to Power BI if endpoint is configured
            if self.streaming_endpoint:
                self.send_to_powerbi_stream(metrics)
            
            # Add some randomization for simulation
            if iteration > 1:
                # Simulate varying fraud rates
                random_factor = np.random.uniform(0.8, 1.2)
                metrics['fraud_rate'] *= random_factor
            
            # Wait for next iteration
            time.sleep(interval_seconds)
        
        print(f"\\n✅ Real-time monitoring simulation completed!")
    
    def create_powerbi_setup_guide(self):
        """Create setup guide for Power BI real-time streaming"""
        guide = '''
Power BI Real-time Streaming Setup Guide
========================================

STEP 1: CREATE STREAMING DATASET IN POWER BI SERVICE
---------------------------------------------------
1. Login to Power BI Service (app.powerbi.com)
2. Go to your workspace
3. Click "+ New" -> "Streaming dataset"
4. Choose "API" as the source
5. Use the schema from powerbi_streaming_schema.json:
   - Name: RealTimeFraudMetrics
   - Add columns as specified in the schema file
6. Enable "Historic data analysis"
7. Click "Create"
8. Copy the "Push URL" endpoint

STEP 2: CONFIGURE PYTHON SCRIPT
------------------------------
1. Set the streaming_endpoint variable:
   streaming_endpoint = "YOUR_PUSH_URL_HERE"
2. The URL looks like:
   https://api.powerbi.com/beta/[workspace-id]/datasets/[dataset-id]/rows?key=[key]

STEP 3: CREATE REAL-TIME DASHBOARD
---------------------------------
1. In Power BI Service, create a new dashboard
2. Add tiles and select "Custom Streaming Data"
3. Choose your RealTimeFraudMetrics dataset
4. Create visualizations:
   - Card: Current Fraud Rate
   - Line Chart: Fraud Rate over Time  
   - Gauge: Risk Level
   - Card: Critical Alerts Count

STEP 4: SET UP ALERTS
--------------------
1. Click "..." on fraud rate tile
2. Select "Manage alerts"
3. Set threshold (e.g., Fraud Rate > 2%)
4. Configure email notifications

STEP 5: RUN REAL-TIME MONITORING
-------------------------------
Run the Python script:
```python
streamer = PowerBIRealTimeStreaming("YOUR_PUSH_URL")
streamer.simulate_real_time_streaming(duration_minutes=60)
```

DASHBOARD LAYOUT SUGGESTIONS
============================
Row 1: Key Metrics
[Current Fraud Rate] [Total Transactions] [Critical Alerts] [Risk Level]

Row 2: Trends
[Fraud Rate Timeline] [Transaction Volume Timeline]

Row 3: Details
[High Risk Customers Count] [Fraud Amount Timeline]

ALERT CONFIGURATION
==================
Set up alerts for:
• Fraud Rate > 2% (Critical)
• Fraud Rate > 1% (High)  
• Critical Alerts > 10
• High Risk Customers > 5

TROUBLESHOOTING
==============
• Verify streaming dataset is created correctly
• Check Push URL is copied exactly
• Ensure internet connectivity
• Test with small data first
• Check Power BI Service for incoming data

For more help: https://docs.microsoft.com/en-us/power-bi/connect-data/service-real-time-streaming
        '''
        
        with open('powerbi_realtime_setup_guide.txt', 'w') as f:
            f.write(guide)
        
        print("✅ Real-time setup guide saved to: powerbi_realtime_setup_guide.txt")
        return guide

def main():
    """Main function to demonstrate real-time streaming"""
    print("\\n" + "="*60)
    print("POWER BI REAL-TIME FRAUD DETECTION STREAMING")
    print("="*60)
    
    # Create streaming setup
    streamer = PowerBIRealTimeStreaming()
    
    # Generate setup files
    schema = streamer.setup_streaming_dataset_schema()
    guide = streamer.create_powerbi_setup_guide()
    
    print("\\n📋 Setup Complete!")
    print("\\nNext Steps:")
    print("1. Create streaming dataset in Power BI Service using the schema")
    print("2. Copy the Push URL from Power BI")
    print("3. Set streaming_endpoint in the script")
    print("4. Run real-time monitoring")
    
    # Demo simulation (without actual Power BI connection)
    print("\\n🎯 Running demo simulation...")
    streamer.simulate_real_time_streaming(duration_minutes=2, interval_seconds=10)

if __name__ == "__main__":
    main()