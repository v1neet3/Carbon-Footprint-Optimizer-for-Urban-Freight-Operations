"""
Main Execution Pipeline
Runs the complete carbon footprint optimization workflow
"""

import os
import sys
import warnings
warnings.filterwarnings('ignore')

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.sample_data_generator import DataGenerator
from data.feature_engineering import DataPreprocessor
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
    
    print_header("CARBON FOOTPRINT OPTIMIZER FOR LAST-MILE LOGISTICS")
    print("AI-powered decision support tool for sustainable delivery routing\n")
    
    # ============================================================================
    # STEP 1: DATA GENERATION
    # ============================================================================
    print_header("STEP 1: DATA GENERATION")
    
    if not os.path.exists('data/vehicles.csv'):
        print("Generating sample Urban Freight & Vehicle Operations dataset...")
        generator = DataGenerator(
            num_vehicles=20,
            num_deliveries=200,
            num_segments=500
        )
        generator.generate_all('data')
    else:
        print("✓ Sample data already exists")
    
    # ============================================================================
    # STEP 2: DATA PREPROCESSING & FEATURE ENGINEERING
    # ============================================================================
    print_header("STEP 2: DATA PREPROCESSING & FEATURE ENGINEERING")
    
    preprocessor = DataPreprocessor('data')
    preprocessor.load_data()
    preprocessor.calculate_segment_distances()
    preprocessor.engineer_delivery_features()
    preprocessor.create_route_dataset()
    preprocessor.save_processed_data()
    
    # Get processed data
    processed_data = preprocessor.get_processed_data()
    route_dataset = processed_data['routes']
    
    print(f"\n✓ Created {len(route_dataset)} route records for ML training")
    print(f"✓ Average CO2 per route: {route_dataset['Estimated_CO2_kg'].mean():.2f} kg")
    
    # ============================================================================
    # STEP 3: EMISSIONS PREDICTION MODEL
    # ============================================================================
    print_header("STEP 3: EMISSIONS PREDICTION MODEL TRAINING")
    
    model = EmissionsModel(model_type='gradient_boosting')
    model.train(route_dataset, target_col='Estimated_CO2_kg')
    model.save_model('models/emissions_model.pkl')
    
    # ============================================================================
    # STEP 4: ROUTE OPTIMIZATION & SCENARIO COMPARISON
    # ============================================================================
    print_header("STEP 4: ROUTE OPTIMIZATION & SCENARIO COMPARISON")
    
    # Load processed data
    vehicles = pd.read_csv('data/processed/vehicles_processed.csv')
    deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
    traffic = pd.read_csv('data/processed/traffic_processed.csv')
    
    # Create comparator
    comparator = ScenarioComparator(vehicles, deliveries, traffic)
    
    # Run scenarios for all vehicles (or subset for faster testing)
    print("\nRunning optimization scenarios...")
    print("This may take a few minutes...\n")
    
    # Use all vehicles or subset for testing
    use_all_vehicles = True
    if use_all_vehicles:
        vehicle_ids = vehicles['Vehicle_ID'].tolist()
    else:
        vehicle_ids = vehicles['Vehicle_ID'].head(10).tolist()
    
    comparator.run_all_scenarios(vehicle_ids=vehicle_ids, time_limit=30)
    
    # ============================================================================
    # STEP 5: RESULTS & ANALYTICS
    # ============================================================================
    print_header("STEP 5: RESULTS & ANALYTICS")
    
    # Print comprehensive summary
    comparator.print_summary()
    
    # Export results
    comparator.export_results('results')
    
    # ============================================================================
    # COMPLETION
    # ============================================================================
    print_header("PIPELINE COMPLETE")
    
    print("Generated outputs:")
    print("  ✓ data/                      - Raw and processed datasets")
    print("  ✓ models/                    - Trained emissions prediction model")
    print("  ✓ results/                   - Scenario comparison results")
    print("\nNext steps:")
    print("  1. Review results in results/ directory")
    print("  2. Run visualization/dashboard.py for interactive analysis")
    print("  3. Customize parameters and re-run for your specific use case")
    
    print(f"\n{'='*80}\n")
    
    return comparator

if __name__ == '__main__':
    comparator = main()
