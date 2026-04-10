"""
Complete Carbon Footprint Optimizer - End-to-End Execution
Runs all stages: Data Processing → ML Model Training → Route Optimization → Results
"""

import os
import sys
import warnings
import pandas as pd
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import modules from packages
from feature_engineering import DataPreprocessor
from models.emissions_model import EmissionsModel
from optimization.scenario_generator import ScenarioComparator

def print_header(text):
    """Print formatted section header"""
    print(f"\n{'='*80}")
    print(f"{text.center(80)}")
    print(f"{'='*80}\n")

def main():
    """Main execution pipeline"""
    
    print_header("CARBON FOOTPRINT OPTIMIZER - COMPLETE PIPELINE")
    print("AI-powered decision support tool for sustainable delivery routing")
    print("Running comprehensive end-to-end analysis...\n")
    
    # ============================================================================
    # STEP 1: DATA PREPROCESSING & FEATURE ENGINEERING
    # ============================================================================
    print_header("STEP 1: DATA PREPROCESSING & FEATURE ENGINEERING")
    
    try:
        preprocessor = DataPreprocessor('data')
        print("Loading data files...")
        preprocessor.load_data()
        
        print("Cleaning and preprocessing...")
        preprocessor.clean_data()
        
        print("Calculating segment distances...")
        preprocessor.calculate_segment_distances()
        
        print("Engineering delivery features...")
        preprocessor.engineer_delivery_features()
        
        print("Creating route dataset...")
        preprocessor.create_route_dataset()
        
        print("Saving processed data...")
        preprocessor.save_processed_data()
        
        processed_data = preprocessor.get_processed_data()
        route_dataset = processed_data['routes']
        
        print(f"\n✓ Dataset processed successfully")
        print(f"✓ {len(route_dataset)} route records created for ML training")
        if len(route_dataset) > 0:
            print(f"✓ Average CO2 per route: {route_dataset['Estimated_CO2_kg'].mean():.2f} kg")
            print(f"✓ Total estimated baseline CO2: {route_dataset['Estimated_CO2_kg'].sum():.2f} kg")
        
    except Exception as e:
        print(f"✗ Error in data preprocessing: {str(e)}")
        import traceback
        traceback.print_exc()
        return
    
    # ============================================================================
    # STEP 2: EMISSIONS PREDICTION MODEL
    # ============================================================================
    print_header("STEP 2: EMISSIONS PREDICTION MODEL TRAINING")
    
    try:
        if len(route_dataset) >= 3:
            print("Training Gradient Boosting model...")
            model = EmissionsModel(model_type='gradient_boosting')
            model.train(route_dataset, target_col='Estimated_CO2_kg', test_size=0.25)
            
            print("Saving trained model...")
            os.makedirs('models', exist_ok=True)
            model.save_model('models/emissions_model.pkl')
            print("✓ Model trained and saved successfully")
        else:
            print(f"⚠ Warning: Insufficient data for model training (need 3, have {len(route_dataset)})")
    except Exception as e:
        print(f"✗ Error in model training: {str(e)}")
        import traceback
        traceback.print_exc()
    
    # ============================================================================
    # STEP 3: ROUTE OPTIMIZATION & SCENARIO COMPARISON
    # ============================================================================
    print_header("STEP 3: ROUTE OPTIMIZATION & SCENARIO COMPARISON")
    
    try:
        # Load processed data
        print("Loading processed datasets...")
        vehicles = pd.read_csv('data/processed/vehicles_processed.csv')
        deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
        traffic = pd.read_csv('data/processed/traffic_processed.csv')
        
        print(f"\n✓ Loaded {len(vehicles)} vehicles")
        print(f"✓ Loaded {len(deliveries)} deliveries")
        print(f"✓ Loaded {len(traffic)} traffic observations")
        
        # Show delivery distribution
        delivery_counts = deliveries.groupby('Vehicle_ID').size()
        print(f"\nDeliveries per vehicle:")
        for vid, count in delivery_counts.items():
            print(f"  • {vid}: {count} deliveries")
        
        # Create comparator
        print("\nInitializing optimization engine...")
        comparator = ScenarioComparator(vehicles, deliveries, traffic)
        
        # Run scenarios for all vehicles
        print("\nRunning optimization scenarios...")
        print("(This may take 5-15 minutes depending on problem size...)\n")
        
        # Adjust time limit based on delivery complexity
        max_deliveries = delivery_counts.max() if len(delivery_counts) > 0 else 0
        if max_deliveries > 500:
            time_limit = 60
        elif max_deliveries > 200:
            time_limit = 45
        else:
            time_limit = 30
        
        print(f"Using {time_limit}s optimization time per scenario")
        
        vehicle_ids = vehicles['Vehicle_ID'].tolist()
        comparator.run_all_scenarios(vehicle_ids=vehicle_ids, time_limit=time_limit)
        
        print("\n✓ Optimization complete")
        
        # ============================================================================
        # STEP 4: RESULTS & ANALYTICS
        # ============================================================================
        print_header("STEP 4: RESULTS & ANALYTICS")
        
        # Print comprehensive summary
        comparator.print_summary()
        
        # Export results
        print("\nExporting results...")
        comparator.export_results('results')
        
        # ============================================================================
        # COMPLETION
        # ============================================================================
        print_header("✓ PIPELINE COMPLETE - END-TO-END ANALYSIS FINISHED")
        
        print("Generated outputs:")
        print("  ✓ data/processed/            - Processed datasets with engineered features")
        print("  ✓ models/emissions_model.pkl - Trained CO2 prediction model")
        print("  ✓ results/                    - All scenario comparison results")
        
        print("\nResults files created:")
        if os.path.exists('results'):
            for file in sorted(os.listdir('results')):
                print(f"  • {file}")
        
        print("\nNext steps:")
        print("  1. Review CSV files in results/ directory for detailed metrics")
        print("  2. Run dashboard.py for interactive visualizations")
        print("  3. Use insights for your sustainability report")
        
        print(f"\n{'='*80}\n")
        
        return comparator
        
    except Exception as e:
        print(f"\n✗ Error in optimization: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == '__main__':
    try:
        result = main()
        print("\n✓✓✓ EXECUTION SUCCESSFUL ✓✓✓\n")
    except KeyboardInterrupt:
        print("\n\n⚠ Execution interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
