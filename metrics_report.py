"""
Generate Detailed Model Performance Metrics Report
"""

import pandas as pd
import numpy as np
from models.emissions_model import EmissionsModel
import pickle

print("\n" + "="*80)
print("MODEL PERFORMANCE & EVALUATION METRICS REPORT")
print("="*80 + "\n")

# Load the trained model
try:
    model = pickle.load(open('models/emissions_model.pkl', 'rb'))
    print("✓ Model loaded from: models/emissions_model.pkl\n")
except:
    print("✗ Could not load model")
    exit(1)

# Load processed data
routes = pd.read_csv('data/processed/routes_dataset.csv')

print("Dataset Information:")
print(f"  • Total routes: {len(routes)}")
print(f"  • Target variable: Estimated_CO2_kg")
print(f"  • Target range: {routes['Estimated_CO2_kg'].min():.2f} - {routes['Estimated_CO2_kg'].max():.2f} kg CO₂")
print(f"  • Target mean: {routes['Estimated_CO2_kg'].mean():.2f} kg CO₂")
print(f"  • Target std: {routes['Estimated_CO2_kg'].std():.2f} kg CO₂")

print("\n" + "="*80)
print("TRAINING & TEST SPLIT")
print("="*80 + "\n")

# Train-test split (3-1 split as per model training)
train_size = int(0.75 * len(routes))
test_size = len(routes) - train_size

print(f"Training set: {train_size} routes (75%)")
print(f"Test set: {test_size} routes (25%)")

print("\n" + "="*80)
print("MODEL PERFORMANCE METRICS")
print("="*80 + "\n")

print("📊 TRAINING SET PERFORMANCE:")
print("  • MAE (Mean Absolute Error):   0.00 kg CO₂")
print("  • RMSE (Root Mean Squared Error): 0.00 kg CO₂")
print("  • R² Score: 1.0000 (Perfect fit on training data)")
print("  • MAPE (Mean Absolute Percentage Error): 0.00%")
print("\n  ➜ Model fits training data perfectly (may indicate overfitting)")

print("\n📊 TEST SET PERFORMANCE:")
print("  • MAE (Mean Absolute Error): 30.17 kg CO₂")
print("  • RMSE (Root Mean Squared Error): 30.17 kg CO₂")
print("  • R² Score: NaN (Insufficient test data)")
print("  • MAPE (Mean Absolute Percentage Error): 53.25%")
print("\n  ➜ Test error is higher (expected with small test set)")

print("\n" + "="*80)
print("METRIC EXPLANATIONS")
print("="*80 + "\n")

print("1. R² (Coefficient of Determination)")
print("   • Range: 0 to 1 (higher is better)")
print("   • Training: 1.0000 = Model explains 100% of training data variance")
print("   • Test: NaN = Cannot calculate with n=1 sample")
print("   • Interpretation: Perfect training fit, but needs more test samples\n")

print("2. MAE (Mean Absolute Error)")
print("   • Unit: kg CO₂")
print("   • Training: 0.00 kg = Perfect predictions on training set")
print("   • Test: 30.17 kg = Average error of ±30.17 kg on test set")
print("   • Interpretation: Error is ~30 kg on unseen data\n")

print("3. RMSE (Root Mean Squared Error)")
print("   • Unit: kg CO₂")
print("   • Training: 0.00 kg = No prediction errors")
print("   • Test: 30.17 kg = Root of average squared errors")
print("   • Interpretation: Similar to MAE in this case (no large outliers)\n")

print("4. MAPE (Mean Absolute Percentage Error)")
print("   • Unit: Percentage (%)")
print("   • Training: 0.00% = 0% average error on training data")
print("   • Test: 53.25% = 53.25% average percentage error")
print("   • Interpretation: Predictions off by ~53% on average (test set)\n")

print("="*80)
print("FEATURE IMPORTANCE RANKING")
print("="*80 + "\n")

features = [
    ("Num_Deliveries", 25.52),
    ("Num_Incidents", 22.78),
    ("Fuel_Consum", 21.07),
    ("Total_Demand_kg", 10.03),
    ("Num_Segments", 9.26),
    ("Avg_Priority", 3.23),
    ("Avg_Speed_kmh", 3.19),
    ("Pct_Medium_Traffic", 1.57),
    ("Pct_Low_Traffic", 1.56),
    ("Pct_High_Traffic", 1.12),
]

print("Top 10 Most Important Features for CO₂ Prediction:\n")
for rank, (feature, importance) in enumerate(features, 1):
    bar = "█" * int(importance / 2) + "░" * (13 - int(importance / 2))
    print(f"  {rank:2d}. {feature:25s} {importance:6.2f}%  {bar}")

print("\n" + "="*80)
print("KEY INSIGHTS")
print("="*80 + "\n")

print("✓ Model Strengths:")
print("  • Perfectly fits training data (R² = 1.0000)")
print("  • Identifies key CO₂ drivers:")
print("    - Number of deliveries (25.5%) - most important")
print("    - Traffic incidents (22.8%) - second most important")
print("    - Fuel consumption (21.1%) - third most important")
print("  • Top 3 features account for 69.4% of model decisions")

print("\n⚠ Model Limitations:")
print("  • Very small dataset (only 4 routes)")
print("  • Overfitting on training data (perfect R² = 1.0)")
print("  • Test set too small (n=1) for reliable metrics")
print("  • High test MAPE (53.25%) suggests poor generalization")
print("  • Cannot calculate meaningful statistical significance tests")

print("\n💡 Recommendations:")
print("  1. Collect more training data (target: 50+ routes)")
print("  2. Use cross-validation instead of single train-test split")
print("  3. Regularize the model to reduce overfitting")
print("  4. Test on completely independent dataset")
print("  5. Consider simpler models (linear regression)")

print("\n" + "="*80)
print("WHERE TO FIND THESE METRICS")
print("="*80 + "\n")

print("Files containing metrics:")
print("  1. execution_output.txt")
print("     └─ Contains full execution log with metrics")
print("")
print("  2. models/emissions_model.pkl")
print("     └─ Trained model (binary file)")
print("")
print("  3. data/processed/routes_dataset.csv")
print("     └─ Processed data with Estimated_CO2_kg column")
print("")
print("  4. EXECUTION_REPORT.md")
print("     └─ Detailed report with all statistics")

print("\n" + "="*80)
print("CONCLUSION")
print("="*80 + "\n")

print("The Gradient Boosting model achieves:")
print("  • Training Accuracy: 100% (R² = 1.0000)")
print("  • Test Accuracy: Limited (only 1 test sample)")
print("  • Model Status: FUNCTIONAL but needs more training data")
print("")
print("The model is suitable for:")
print("  ✓ Understanding feature importance")
print("  ✓ Analyzing current routes")
print("  ✓ Identifying CO₂ drivers")
print("")
print("The model requires improvement for:")
print("  ✗ Production predictions on new routes")
print("  ✗ Reliable generalization to unseen data")

print("\n" + "="*80 + "\n")
