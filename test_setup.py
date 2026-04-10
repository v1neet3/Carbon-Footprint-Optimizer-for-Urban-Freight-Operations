"""
Quick Test Script
Verifies that all components are working correctly
"""

import sys
import os

def test_imports():
    """Test that all required packages are installed"""
    print("Testing package imports...")
    
    packages = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'sklearn': 'scikit-learn',
        'matplotlib': 'matplotlib',
        'seaborn': 'seaborn',
        'ortools': 'ortools'
    }
    
    failed = []
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT INSTALLED")
            failed.append(name)
    
    if failed:
        print(f"\nMissing packages: {', '.join(failed)}")
        print("Install with: pip install " + " ".join(failed))
        return False
    
    print("\n✓ All packages installed\n")
    return True

def test_data_generation():
    """Test data generation"""
    print("Testing data generation...")
    
    from sample_data_generator import DataGenerator
    
    generator = DataGenerator(
        num_vehicles=5,
        num_deliveries=20,
        num_segments=50
    )
    
    vehicles, traffic, deliveries, observations = generator.generate_all('data/test')
    
    print(f"  ✓ Generated {len(vehicles)} vehicles")
    print(f"  ✓ Generated {len(traffic)} traffic segments")
    print(f"  ✓ Generated {len(deliveries)} deliveries")
    print(f"  ✓ Generated {len(observations)} observations")
    print("\n✓ Data generation working\n")
    
    return True

def test_preprocessing():
    """Test data preprocessing"""
    print("Testing data preprocessing...")
    
    from feature_engineering import DataPreprocessor
    
    preprocessor = DataPreprocessor('data/test')
    preprocessor.load_data()
    preprocessor.calculate_segment_distances()
    preprocessor.engineer_delivery_features()
    preprocessor.create_route_dataset()
    
    print(f"  ✓ Processed {len(preprocessor.route_dataset)} routes")
    print("\n✓ Preprocessing working\n")
    
    return True

def test_ml_model():
    """Test ML model training"""
    print("Testing ML model...")
    
    import pandas as pd
    from models.emissions_model import EmissionsModel
    
    route_data = pd.read_csv('data/processed/routes_dataset.csv')
    
    model = EmissionsModel(model_type='gradient_boosting')
    model.train(route_data.head(20), target_col='Estimated_CO2_kg', test_size=0.3)
    
    print("✓ ML model working\n")
    
    return True

def test_optimization():
    """Test route optimization"""
    print("Testing route optimization...")
    
    import pandas as pd
    from optimization.vrptw_solver import VRPTWSolver
    
    vehicles = pd.read_csv('data/test/vehicles.csv')
    deliveries = pd.read_csv('data/test/deliveries.csv')
    traffic = pd.read_csv('data/test/traffic.csv')
    
    solver = VRPTWSolver(vehicles, deliveries, traffic)
    
    vehicle_id = vehicles['Vehicle_ID'].iloc[0]
    solution = solver.solve(vehicle_id, objective='distance', time_limit=10)
    
    if solution:
        print(f"  ✓ Solved route for {vehicle_id}")
        print(f"  ✓ {solution['num_deliveries']} deliveries")
        print(f"  ✓ {solution['total_emissions_kg']:.2f} kg CO₂")
    
    print("\n✓ Route optimization working\n")
    
    return True

def run_all_tests():
    """Run all tests"""
    print("="*60)
    print("CARBON FOOTPRINT OPTIMIZER - QUICK TEST")
    print("="*60)
    print()
    
    tests = [
        ("Package Imports", test_imports),
        ("Data Generation", test_data_generation),
        ("Data Preprocessing", test_preprocessing),
        ("ML Model Training", test_ml_model),
        ("Route Optimization", test_optimization)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"\n✗ {test_name} FAILED")
            print(f"Error: {str(e)}\n")
            results.append((test_name, False))
    
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for test_name, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status:8} {test_name}")
    
    all_passed = all(success for _, success in results)
    
    print("\n" + "="*60)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("\nYou're ready to run the full pipeline:")
        print("  python main.py")
    else:
        print("✗ SOME TESTS FAILED")
        print("\nPlease fix the errors above before running the full pipeline")
    print("="*60 + "\n")

if __name__ == '__main__':
    run_all_tests()
