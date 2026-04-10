"""
FastAPI backend for EcoRoute IQ
Provides REST API endpoints for route optimization and AI recommendations
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import tempfile
import os
from pathlib import Path
import sys

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from feature_engineering import DataPreprocessor
from models.emissions_model import EmissionsModel
from optimization.scenario_generator import ScenarioGenerator
from models.ai_recommendations import AIRecommendationEngine

app = FastAPI(
    title="EcoRoute IQ API",
    description="AI-powered route optimization for sustainable urban deliveries",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "EcoRoute IQ API", "status": "running"}

@app.post("/api/optimize")
async def optimize_routes(
    deliveries: UploadFile = File(...),
    vehicles: UploadFile = File(...),
    traffic: UploadFile = File(...),
    observations: UploadFile = File(...),
    scenarios: str = "baseline,low_emission,balanced"
):
    """
    Run route optimization with AI recommendations

    Parameters:
    - deliveries: CSV file with delivery data
    - vehicles: CSV file with vehicle data
    - traffic: CSV file with traffic data
    - observations: CSV file with observation data
    - scenarios: Comma-separated list of scenarios to run
    """

    try:
        # Parse scenarios
        scenario_list = [s.strip() for s in scenarios.split(",")]

        # Save uploaded files temporarily
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Save files
            deliveries_path = temp_path / "deliveries.csv"
            vehicles_path = temp_path / "vehicles.csv"
            traffic_path = temp_path / "traffic.csv"
            observations_path = temp_path / "observations.csv"

            with open(deliveries_path, "wb") as f:
                f.write(await deliveries.read())
            with open(vehicles_path, "wb") as f:
                f.write(await vehicles.read())
            with open(traffic_path, "wb") as f:
                f.write(await traffic.read())
            with open(observations_path, "wb") as f:
                f.write(await observations.read())

            # Process data
            preprocessor = DataPreprocessor()
            processed_data = preprocessor.process_all_data(
                str(deliveries_path),
                str(vehicles_path),
                str(traffic_path),
                str(observations_path)
            )

            # Train model
            model = EmissionsModel()
            model.train(processed_data['features'], processed_data['targets'])

            # Run scenarios
            optimizer = ScenarioGenerator()
            results = {}

            for scenario in scenario_list:
                result = optimizer.optimize_scenario(
                    processed_data['deliveries'],
                    processed_data['vehicles'],
                    processed_data['traffic_data'],
                    scenario
                )
                results[scenario] = result

            # AI Recommendations
            ai_engine = AIRecommendationEngine(model)
            recommendations = ai_engine.recommend_scenario(results)
            improvements = ai_engine.suggest_improvements(results)

            return {
                "status": "success",
                "results": results,
                "ai_recommendations": recommendations,
                "suggested_improvements": improvements
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "EcoRoute IQ API"}

@app.post("/api/predict-emissions")
async def predict_emissions(features: dict):
    """
    Predict emissions for given route features

    Expected features format:
    {
        "distance": float,
        "avg_speed": float,
        "traffic_factor": float,
        "load_factor": float,
        "vehicle_type": str
    }
    """
    try:
        # Load trained model (assuming it exists)
        model_path = Path("models/emissions_model.pkl")
        if not model_path.exists():
            raise HTTPException(status_code=404, detail="Emissions model not found. Run optimization first.")

        model = EmissionsModel()
        model.load_model(str(model_path))

        # Convert features to DataFrame
        features_df = pd.DataFrame([features])

        # Make prediction
        prediction = model.predict(features_df)[0]

        return {
            "predicted_emissions_kg": float(prediction),
            "features_used": features
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)