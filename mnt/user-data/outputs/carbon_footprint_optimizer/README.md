# Carbon Footprint Optimizer for Last-Mile Logistics

## Project Overview
AI-powered decision-support tool that estimates and optimizes CO₂ emissions for urban delivery routes using machine learning and route optimization.

## Project Structure
```
carbon_footprint_optimizer/
├── data/                      # Data loading and preprocessing
│   ├── data_loader.py        # Load CSV files
│   ├── feature_engineering.py # Create ML features
│   └── sample_data_generator.py # Generate realistic sample data
├── models/                    # ML emissions prediction
│   ├── emissions_model.py    # Train and predict emissions
│   └── model_evaluation.py   # Evaluate model performance
├── optimization/              # Route optimization
│   ├── vrptw_solver.py       # VRPTW with emissions
│   └── scenario_generator.py # Compare baseline vs optimized
├── visualization/             # Analytics and dashboards
│   ├── dashboard.py          # Interactive dashboard
│   └── report_generator.py   # Generate comparison reports
├── utils/                     # Utility functions
│   ├── distance_calculator.py # Haversine distance
│   └── emissions_factors.py   # CO2 conversion factors
└── main.py                    # Main execution pipeline

```

## Implementation Phases

### Phase 1: Data Preparation ✓
- Load Urban Freight & Vehicle Operations dataset
- Join tables on Vehicle_ID and Segment_ID
- Calculate distances using Haversine formula
- Engineer features (speed, traffic density, time of day)
- Calculate CO₂ emissions from fuel consumption

### Phase 2: Emissions Prediction Model
- Train ML model (Gradient Boosting/Random Forest)
- Features: distance, speed, traffic, vehicle type, load
- Target: CO₂ emissions per trip
- Evaluate with MAE, RMSE, R²

### Phase 3: Route Optimization
- Implement VRPTW solver
- Objective functions:
  - Baseline: minimize distance/time
  - Low-emission: minimize CO₂
  - Balanced: weighted combination
- Constraints: capacity, time windows, priorities

### Phase 4: Analytics Dashboard
- Scenario comparison
- KPIs: total CO₂, fuel consumption, service metrics
- Visualizations: emissions by vehicle, route, time
- Export reports

## Quick Start

### Installation
```bash
pip install pandas numpy scikit-learn matplotlib seaborn plotly ortools haversine
```

### Run Complete Pipeline
```bash
python main.py
```

## Key Features
- **Realistic**: Uses actual urban delivery data structure
- **Practical**: Balances emissions with service requirements
- **Actionable**: Provides clear recommendations for logistics managers
- **Extensible**: Can integrate with transport management systems

## Expected Outcomes
- 15-30% CO₂ reduction vs baseline routing
- Quantified trade-offs between emissions and delivery time
- Route-level and fleet-level emissions insights
- Implementation roadmap for real-world deployment
