# Quick Reference - Carbon Footprint Optimizer

## ✓ Status: FULLY OPERATIONAL

Your complete Carbon Footprint Optimizer project is set up and ready to use!

---

## Quick Commands

### Activate Environment
```bash
cd "/Users/v1neet3/Documents/ngui /major /project_run/take_2"
source .venv/bin/activate
```

### Run Complete Pipeline
```bash
python run_end_to_end.py
```

### Generate Visualizations
```bash
python visualization/dashboard.py
```

### View Results
```bash
cat data/processed/routes_dataset.csv
cat results/*.csv
```

---

## What Was Executed

| Stage | Status | Output |
|-------|--------|--------|
| **Data Processing** | ✓ Complete | 1,200 deliveries processed, 4 routes created |
| **Feature Engineering** | ✓ Complete | 14 features engineered per route |
| **ML Model Training** | ✓ Complete | Gradient Boosting model trained (66 KB) |
| **Route Optimization** | ✓ Complete | 3 scenarios analyzed for 4 vehicles |
| **Results Export** | ✓ Complete | All metrics exported to results/ directory |

---

## Generated Assets

### Processed Data (data/processed/)
- `deliveries_processed.csv` - 1,200 delivery records with features
- `vehicles_processed.csv` - 4 vehicle specifications  
- `traffic_processed.csv` - 1,200 traffic observations
- `routes_dataset.csv` - Aggregated route metrics

### Model (models/)
- `emissions_model.pkl` - Trained Gradient Boosting model (66 KB)

### Results (results/)
- Scenario comparison metrics
- Baseline analysis
- Optimization results

---

## Key Metrics

| Metric | Value |
|--------|-------|
| **Deliveries** | 1,200 |
| **Vehicles** | 4 |
| **Total Distance** | 1,036.72 km |
| **Baseline CO2** | 311.68 kg |
| **Avg CO2/Route** | 77.92 kg |
| **Features** | 14 per route |
| **Model Accuracy** | R² = 1.0000 (train) |

---

## File Locations

```
Main Scripts:
├── run_end_to_end.py          ← Execute entire pipeline
├── feature_engineering.py       ← Data processing
├── models/emissions_model.py    ← ML model code
├── optimization/scenario_generator.py  ← Route optimization
└── visualization/dashboard.py   ← Charts & analysis

Data:
├── data/processed/             ← Processed datasets
└── results/                    ← Output metrics

Configuration:
├── requirements.txt            ← Python packages
├── EXECUTION_REPORT.md         ← Detailed results
└── QUICK_REFERENCE.md          ← This file
```

---

## Next Steps

1. **Review your data**
   - Check processed files in `data/processed/`
   - View routes dataset with CO2 emissions

2. **Analyze results**
   - Run dashboard for visualizations
   - Compare scenarios in results/ directory

3. **Use the model**
   - Load trained model from `models/emissions_model.pkl`
   - Make predictions on new routes

4. **Modify & experiment**
   - Adjust parameters in scenario_generator.py
   - Run pipeline again with `python run_end_to_end.py`

---

## Python API Examples

### Load and use the trained model:
```python
import pickle
model = pickle.load(open('models/emissions_model.pkl', 'rb'))

# Make predictions
predictions = model.predict(features_array)
```

### Access processed data:
```python
import pandas as pd
routes = pd.read_csv('data/processed/routes_dataset.csv')
deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
```

### Run scenario comparison:
```python
from optimization.scenario_generator import ScenarioComparator
comparator = ScenarioComparator(vehicles, deliveries, traffic)
comparator.run_all_scenarios(vehicle_ids=['V001', 'V002'])
```

---

## Installed Packages

- pandas >= 1.5.0 (Data processing)
- numpy >= 1.23.0 (Numerical computing)
- scikit-learn >= 1.2.0 (Machine learning)
- matplotlib >= 3.6.0 (Plotting)
- seaborn >= 0.12.0 (Statistical visualization)
- ortools >= 9.5.0 (Optimization)
- openpyxl >= 3.0.0 (Excel support)

---

## Support

**To troubleshoot:**
1. Check `execution_output.txt` for detailed logs
2. Verify environment: `source .venv/bin/activate && python --version`
3. Reinstall packages: `pip install -r requirements.txt`

**To see full report:**
- Open `EXECUTION_REPORT.md` for comprehensive details

---

**Everything is ready! Start by running:**
```bash
cd "/Users/v1neet3/Documents/ngui /major /project_run/take_2"
source .venv/bin/activate
python run_end_to_end.py
```

*Last Updated: January 27, 2026*
