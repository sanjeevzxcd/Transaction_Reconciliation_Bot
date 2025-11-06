"""
Quick Power BI Dataset Generation Test
"""

from powerbi_dataset_generator import PowerBIDatasetGenerator

def test_generation():
    """Test Power BI dataset generation"""
    print("🚀 Testing Power BI Dataset Generation")
    print("=" * 50)
    
    csv_file = 'bs140513_032310.csv'
    
    print(f"📁 Using default file: {csv_file}")
    
    # Generate datasets
    generator = PowerBIDatasetGenerator(csv_file)
    generated_files = generator.generate_all_datasets()
    
    if generated_files:
        print(f"\n🎉 SUCCESS! Generated {len(generated_files)} Power BI datasets")
        
        print(f"\n📋 Files created:")
        for file in generated_files:
            print(f"   ✅ {file}")
            
        print(f"\n📊 Ready for Power BI import!")
        return True
    else:
        print(f"\n❌ Generation failed")
        return False

if __name__ == "__main__":
    test_generation()