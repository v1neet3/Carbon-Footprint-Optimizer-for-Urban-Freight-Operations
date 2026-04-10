"""
Main Execution Pipeline - Using Actual Dataset
Runs the complete carbon footprint optimization workflow on real data
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from feature_engineering import DataPreprocessor
from models.emissions_model import EmissionsModel
from optimization.scenario_generator import ScenarioComparator
import pandas as pd

def print_header(text):
    """Print formatted section header"""
    print(f"\n{'='*80}")
    print(f"{text.center(80)}")
    print(f"{'='*80}\n")

def main():
    """Main execution pipeline"""
    
    print_header("CARBON FOOTPRINT OPTIMIZER - ACTUAL DATASET")
    print("AI-powered decision support tool for sustainable delivery routing")
    print("Working with real Urban Freight & Vehicle Operations data\n")
    
    # ============================================================================
    # STEP 1: DATA PREPROCESSING & FEATURE ENGINEERING
    # ============================================================================
    print_header("STEP 1: DATA PREPROCESSING & FEATURE ENGINEERING")
    
    if not os.path.exists('data/deliveries.csv'):
        print("Error: Dataset not found!")
        print("Please ensure the Excel file has been extracted to data/ directory")
        return
    
    preprocessor = DataPreprocessor('data')
    preprocessor.load_data()
    preprocessor.clean_data()
    preprocessor.calculate_segment_distances()
    preprocessor.engineer_delivery_features()
    preprocessor.create_route_dataset()
    preprocessor.save_processed_data()
    
    # Get processed data
    processed_data = preprocessor.get_processed_data()
    route_dataset = processed_data['routes']
    
    print(f"\n✓ Dataset processed successfully")
    print(f"✓ {len(route_dataset)} route records created for ML training")
    print(f"✓ Average CO2 per route: {route_dataset['Estimated_CO2_kg'].mean():.2f} kg")
    print(f"✓ Total estimated baseline CO2: {route_dataset['Estimated_CO2_kg'].sum():.2f} kg")
    
    # ============================================================================
    # STEP 2: EMISSIONS PREDICTION MODEL
    # ============================================================================
    print_header("STEP 2: EMISSIONS PREDICTION MODEL TRAINING")
    
    if len(route_dataset) >= 3:  # Need minimum data for train/test split
        model = EmissionsModel(model_type='gradient_boosting')
        model.train(route_dataset, target_col='Estimated_CO2_kg', test_size=0.25)
        model.save_model('models/emissions_model.pkl')
    else:
        print("Warning: Insufficient data for model training")
        print(f"Need at least 3 routes, have {len(route_dataset)}")
    
    # ============================================================================
    # STEP 3: ROUTE OPTIMIZATION & SCENARIO COMPARISON
    # ============================================================================
    print_header("STEP 3: ROUTE OPTIMIZATION & SCENARIO COMPARISON")
    
    # Load processed data
    vehicles = pd.read_csv('data/processed/vehicles_processed.csv')
    deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
    traffic = pd.read_csv('data/processed/traffic_processed.csv')
    
    print(f"Optimizing routes for {len(vehicles)} vehicles")
    print(f"Total deliveries to plan: {len(deliveries)}")
    
    # Show delivery distribution
    delivery_counts = deliveries.groupby('Vehicle_ID').size()
    print(f"\nDeliveries per vehicle:")
    for vid, count in delivery_counts.items():
        print(f"  {vid}: {count} deliveries")
    
    # Create comparator
    comparator = ScenarioComparator(vehicles, deliveries, traffic)
    
    # Run scenarios for all vehicles
    print("\nRunning optimization scenarios...")
    print("This may take several minutes depending on number of deliveries...\n")
    
    # Adjust time limit based on delivery complexity
    max_deliveries = delivery_counts.max()
    if max_deliveries > 500:
        time_limit = 60  # 1 minute per vehicle for large problems
    elif max_deliveries > 200:
        time_limit = 45
    else:
        time_limit = 30
    
    print(f"Using {time_limit}s time limit per vehicle-scenario combination")
    
    vehicle_ids = vehicles['Vehicle_ID'].tolist()
    comparator.run_all_scenarios(vehicle_ids=vehicle_ids, time_limit=time_limit)
    
    # ============================================================================
    # STEP 4: RESULTS & ANALYTICS
    # ============================================================================
    print_header("STEP 4: RESULTS & ANALYTICS")
    
    # Print comprehensive summary
    comparator.print_summary()
    
    # Export results
    comparator.export_results('results')
    
    # ============================================================================
    # COMPLETION
    # ============================================================================
    print_header("PIPELINE COMPLETE - ACTUAL DATA ANALYSIS")
    
    print("Generated outputs:")
    print("  ✓ data/processed/        - Processed datasets with features")
    print("  ✓ models/                - Trained emissions prediction model")
    print("  ✓ results/               - Scenario comparison results")
    print("\nResults files:")
    print("  • scenario_metrics.csv   - Overall performance by scenario")
    print("  • baseline_comparison.csv - Improvement vs baseline")
    print("  • baseline_routes.csv    - Traditional distance-based routing")
    print("  • low_emission_routes.csv - CO2-optimized routing")
    print("  • balanced_routes.csv    - Balanced approach")
    
    print("\nNext steps:")
    print("  1. Review results in results/ directory")
    print("  2. Run visualization/dashboard.py for charts and analysis")
    print("  3. Use insights for your project report")
    
    print(f"\n{'='*80}\n")
    
    return comparator

if __name__ == '__main__':
    try:
        comparator = main()
    except Exception as e:
        print(f"\nError occurred: {str(e)}")
        import traceback
        traceback.print_exc()
