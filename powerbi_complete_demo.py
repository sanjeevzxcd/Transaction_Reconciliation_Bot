"""
Complete Power BI Integration Demo
=================================
This script demonstrates the complete Python-Power BI integration workflow
"""

import pandas as pd
import numpy as np
from datetime import datetime

def run_complete_powerbi_demo():
    """Run a complete demonstration of Power BI integration"""
    
    print("="*70)
    print("COMPLETE POWER BI INTEGRATION DEMONSTRATION")
    print("="*70)
    
    # Step 1: Generate all Power BI assets
    print("\\n🔧 Step 1: Generating Power BI Integration Assets...")
    print("-" * 50)
    
    try:
        from powerbi_integration import PowerBIFraudIntegration
        
        integrator = PowerBIFraudIntegration()
        integrator.load_and_prepare_data()
        
        # Create summary metrics
        summary = integrator.create_powerbi_summary_table()
        print(f"✅ Summary metrics: {len(summary)} KPIs generated")
        
        # Create datasets
        datasets = integrator.create_powerbi_datasets()
        print(f"✅ Datasets created: {len(datasets)} tables ready for Power BI")
        
        # Create Python scripts
        scripts = integrator.create_powerbi_python_scripts()
        print(f"✅ Python scripts: {len(scripts)} visualization scripts created")
        
        # Create DAX measures
        dax_measures = integrator.create_powerbi_measures_dax()
        print(f"✅ DAX measures: {len(dax_measures)} calculated fields defined")
        
    except Exception as e:
        print(f"❌ Error in Step 1: {e}")
        return False
    
    # Step 2: Generate Python visuals
    print("\\n🐍 Step 2: Creating Python Visualization Scripts...")
    print("-" * 50)
    
    try:
        import powerbi_python_visuals
        print("✅ Python visualization scripts created successfully")
    except Exception as e:
        print(f"❌ Error in Step 2: {e}")
    
    # Step 3: Real-time streaming setup
    print("\\n⚡ Step 3: Setting Up Real-time Streaming...")
    print("-" * 50)
    
    try:
        from powerbi_realtime_streaming import PowerBIRealTimeStreaming
        
        streamer = PowerBIRealTimeStreaming()
        schema = streamer.setup_streaming_dataset_schema()
        guide = streamer.create_powerbi_setup_guide()
        
        print("✅ Real-time streaming schema and guide created")
        
        # Demo real-time metrics
        metrics = streamer.calculate_real_time_metrics()
        print(f"✅ Demo metrics calculated: {metrics['fraud_rate']}% fraud rate")
        
    except Exception as e:
        print(f"❌ Error in Step 3: {e}")
    
    # Step 4: Display sample dashboard data
    print("\\n📊 Step 4: Sample Dashboard Data Preview...")
    print("-" * 50)
    
    try:
        # Load main dataset
        df = pd.read_csv('powerbi_transactions.csv')
        
        print(f"📈 Dataset Overview:")
        print(f"   • Total Records: {len(df):,}")
        print(f"   • Date Range: {df['transaction_date'].min()} to {df['transaction_date'].max()}")
        print(f"   • Fraud Cases: {df['fraud'].sum():,}")
        print(f"   • Categories: {df['category'].nunique()}")
        print(f"   • Customers: {df['customer'].nunique()}")
        
        # Sample KPIs for dashboard
        fraud_rate = (df['fraud'].sum() / len(df)) * 100
        total_amount = df['amount'].sum()
        fraud_amount = df[df['fraud'] == 1]['amount'].sum()
        high_risk_customers = len(df[df['risk_level'] == 'Critical']['customer'].unique())
        
        print(f"\\n🎯 Key Dashboard Metrics:")
        print(f"   • Fraud Rate: {fraud_rate:.2f}%")
        print(f"   • Total Transaction Value: ${total_amount:,.2f}")
        print(f"   • Fraud Losses: ${fraud_amount:,.2f}")
        print(f"   • High-Risk Customers: {high_risk_customers}")
        
        # Top risk categories
        category_risk = df[df['fraud'] == 1]['category'].value_counts().head(3)
        print(f"\\n🚨 Top Risk Categories:")
        for i, (category, count) in enumerate(category_risk.items(), 1):
            total_cat = len(df[df['category'] == category])
            risk_pct = (count / total_cat) * 100
            print(f"   {i}. {category}: {count:,} frauds ({risk_pct:.1f}% of category)")
        
    except Exception as e:
        print(f"❌ Error in Step 4: {e}")
    
    # Step 5: Integration checklist
    print("\\n✅ Step 5: Power BI Integration Checklist...")
    print("-" * 50)
    
    files_to_check = [
        'powerbi_transactions.csv',
        'powerbi_summary_metrics.csv',
        'powerbi_customer_risk.csv',
        'powerbi_category_analysis.csv',
        'powerbi_dax_measures.txt',
        'powerbi_integration_guide.txt'
    ]
    
    for file in files_to_check:
        try:
            import os
            if os.path.exists(file):
                print(f"   ✅ {file}")
            else:
                print(f"   ❌ {file} - Missing")
        except:
            print(f"   ⚠️  {file} - Could not verify")
    
    print("\\n" + "="*70)
    print("🎯 POWER BI INTEGRATION SUMMARY")
    print("="*70)
    
    print(f"\\n📊 WHAT'S BEEN CREATED:")
    print(f"   • {len(datasets)} CSV datasets for Power BI import")
    print(f"   • {len(scripts)} Python visualization scripts")
    print(f"   • {len(dax_measures)} DAX measures for calculations")
    print(f"   • Real-time streaming configuration")
    print(f"   • Complete integration documentation")
    
    print(f"\\n🚀 NEXT STEPS:")
    print(f"   1. Open Power BI Desktop")
    print(f"   2. Import CSV files (Get Data -> Text/CSV)")
    print(f"   3. Create relationships between tables")
    print(f"   4. Add DAX measures from powerbi_dax_measures.txt")
    print(f"   5. Use Python visuals with provided scripts")
    print(f"   6. Set up real-time streaming in Power BI Service")
    
    print(f"\\n📋 DASHBOARD RECOMMENDATIONS:")
    print(f"   • Executive Summary: KPI cards + trend charts")
    print(f"   • Risk Analysis: Customer/merchant risk tables")
    print(f"   • Real-time Monitor: Live fraud rate + alerts")
    print(f"   • Geographic View: Fraud heatmaps by location")
    
    print(f"\\n🔗 INTEGRATION BENEFITS:")
    print(f"   • Interactive fraud dashboards")
    print(f"   • Real-time monitoring and alerts")
    print(f"   • Advanced Python-based analytics")
    print(f"   • Automated reporting and scheduling")
    print(f"   • Mobile-friendly dashboard access")
    
    print(f"\\n📖 For detailed setup instructions, see:")
    print(f"   • powerbi_integration_guide.txt")
    print(f"   • powerbi_realtime_setup_guide.txt")
    
    print("\\n" + "="*70)
    print("✅ POWER BI INTEGRATION DEMO COMPLETE!")
    print("="*70)
    
    return True

if __name__ == "__main__":
    run_complete_powerbi_demo()