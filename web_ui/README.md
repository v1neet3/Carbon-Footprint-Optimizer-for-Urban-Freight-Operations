# EcoRoute IQ Web Interface

AI-powered route optimization platform for sustainable urban deliveries.

## Features

- 🌱 **AI Route Suggestions**: Intelligent scenario recommendations based on your objectives
- 📊 **Interactive Dashboard**: Real-time visualization of optimization results
- 🚛 **Multi-Scenario Analysis**: Compare baseline, low-emission, and balanced routing
- 📤 **File Upload Interface**: Easy data import for custom datasets
- 🤖 **Smart Recommendations**: AI-driven insights for fleet optimization

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Web App
```bash
cd web_ui
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

### 3. Run the API Server (Optional)
```bash
cd web_ui
python api.py
```

API will be available at `http://localhost:8000`

## Usage

1. **Upload Data**: Provide your delivery, vehicle, traffic, and observation CSV files
2. **Select Scenarios**: Choose which optimization scenarios to run
3. **Enable AI**: Toggle AI recommendations for intelligent suggestions
4. **Run Optimization**: Click to process and analyze your routes
5. **View Results**: Explore scenario comparisons and AI insights

## API Endpoints

### POST `/api/optimize`
Run route optimization with AI recommendations.

**Parameters:**
- `deliveries`: CSV file with delivery data
- `vehicles`: CSV file with vehicle data
- `traffic`: CSV file with traffic data
- `observations`: CSV file with observation data
- `scenarios`: Comma-separated list of scenarios (default: "baseline,low_emission,balanced")

**Response:**
```json
{
  "status": "success",
  "results": {...},
  "ai_recommendations": {...},
  "suggested_improvements": [...]
}
```

### POST `/api/predict-emissions`
Predict emissions for route features.

**Parameters:**
```json
{
  "distance": 25.5,
  "avg_speed": 35.2,
  "traffic_factor": 0.8,
  "load_factor": 0.85,
  "vehicle_type": "diesel_truck"
}
```

## AI Features

### Route Suggestion Engine
- Automatically scores scenarios based on emissions, time, and distance objectives
- Provides confidence scores and reasoning for recommendations
- Suggests specific improvements for high-emission vehicles

### Smart Recommendations
- Identifies underutilized vehicles
- Flags routes with high environmental impact
- Suggests consolidation opportunities

## Architecture

```
web_ui/
├── app.py          # Streamlit web interface
├── api.py          # FastAPI backend
└── README.md       # This file
```

## Next Steps

1. **Enhanced AI**: Add reinforcement learning for continuous route improvement
2. **Real-time Data**: Integrate live traffic and vehicle telemetry
3. **User Management**: Add authentication and saved configurations
4. **Export Features**: PDF reports and route map exports
5. **Mobile App**: React Native companion app for drivers

## Support

For questions or issues, check the main project documentation or create an issue in the repository.