import streamlit as st
import pandas as pd
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from feature_engineering import DataPreprocessor
from models.emissions_model import EmissionsModel
from optimization.scenario_generator import ScenarioGenerator
from models.ai_recommendations import AIRecommendationEngine

st.set_page_config(
    page_title="EcoRoute IQ - Carbon Footprint Optimizer",
    page_icon="🌱",
    layout="wide"
)

def main():
    st.title("🌱 EcoRoute IQ - Carbon Footprint Optimizer")
    st.markdown("AI-powered route optimization for sustainable urban deliveries")

    # Sidebar
    st.sidebar.header("Configuration")

    # File upload section
    st.sidebar.subheader("Upload Data")
    deliveries_file = st.sidebar.file_uploader("Deliveries CSV", type=['csv'])
    vehicles_file = st.sidebar.file_uploader("Vehicles CSV", type=['csv'])
    traffic_file = st.sidebar.file_uploader("Traffic CSV", type=['csv'])
    observations_file = st.sidebar.file_uploader("Observations CSV", type=['csv'])

    # Scenario selection
    st.sidebar.subheader("Optimization Scenarios")
    scenarios = st.sidebar.multiselect(
        "Select scenarios to run:",
        ["baseline", "low_emission", "balanced"],
        default=["baseline", "low_emission", "balanced"]
    )

    # AI Recommendation
    st.sidebar.subheader("AI Recommendations")
    use_ai = st.sidebar.checkbox("Enable AI route suggestions", value=True)

    if st.sidebar.button("🚀 Run Optimization", type="primary"):
        if not all([deliveries_file, vehicles_file, traffic_file, observations_file]):
            st.error("Please upload all required data files")
            return

        with st.spinner("Processing data and running optimization..."):
            try:
                # Save uploaded files temporarily
                temp_dir = Path("temp_data")
                temp_dir.mkdir(exist_ok=True)

                deliveries_path = temp_dir / "deliveries.csv"
                vehicles_path = temp_dir / "vehicles.csv"
                traffic_path = temp_dir / "traffic.csv"
                observations_path = temp_dir / "observations.csv"

                pd.read_csv(deliveries_file).to_csv(deliveries_path, index=False)
                pd.read_csv(vehicles_file).to_csv(vehicles_path, index=False)
                pd.read_csv(traffic_file).to_csv(traffic_path, index=False)
                pd.read_csv(observations_file).to_csv(observations_path, index=False)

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

                for scenario in scenarios:
                    st.write(f"Running {scenario} scenario...")
                    result = optimizer.optimize_scenario(
                        processed_data['deliveries'],
                        processed_data['vehicles'],
                        processed_data['traffic_data'],
                        scenario
                    )
                    results[scenario] = result

                # AI Recommendations
                if use_ai:
                    ai_engine = AIRecommendationEngine(model)
                    recommendations = ai_engine.recommend_scenario(results)
                    improvements = ai_engine.suggest_improvements(results)

                    st.subheader("🤖 AI Recommendations")
                    st.success(f"**Recommended Scenario:** {recommendations['recommended_scenario'].title()}")
                    st.info(recommendations['reasoning'])

                    if improvements:
                        st.subheader("💡 Suggested Improvements")
                        for improvement in improvements[:5]:  # Show top 5
                            st.write(f"• {improvement}")

                # Display results
                display_results(results)

                # Cleanup
                import shutil
                shutil.rmtree(temp_dir)

            except Exception as e:
                st.error(f"Error during optimization: {str(e)}")
                st.exception(e)

def generate_ai_recommendations(results, model):
    """Legacy function - now using AIRecommendationEngine"""
    ai_engine = AIRecommendationEngine(model)
    rec = ai_engine.recommend_scenario(results)
    return f"**Recommended:** {rec['recommended_scenario'].title()}\n\n{rec['reasoning']}"

def display_results(results):
    """Display optimization results in a nice format"""
    st.success("✅ Optimization completed successfully!")

    # Summary metrics
    st.subheader("📈 Scenario Comparison")

    metrics_data = []
    for scenario, data in results.items():
        metrics_data.append({
            'Scenario': scenario.title(),
            'Total Emissions (kg)': f"{data['total_emissions']:.1f}",
            'Total Distance (km)': f"{data['total_distance']:.1f}",
            'Avg Emissions/Delivery (kg)': f"{data['avg_emissions_per_delivery']:.3f}",
            'Vehicles Used': len(data['vehicle_results'])
        })

    st.dataframe(pd.DataFrame(metrics_data))

    # Detailed vehicle results
    st.subheader("🚛 Vehicle-Level Results")

    tabs = st.tabs([s.title() for s in results.keys()])

    for i, (scenario, data) in enumerate(results.items()):
        with tabs[i]:
            vehicle_df = pd.DataFrame(data['vehicle_results'])
            st.dataframe(vehicle_df)

            # Simple chart
            if len(vehicle_df) > 0:
                col1, col2 = st.columns(2)
                with col1:
                    st.subheader("Emissions by Vehicle")
                    st.bar_chart(vehicle_df.set_index('vehicle_id')['emissions'])

                with col2:
                    st.subheader("Distance by Vehicle")
                    st.bar_chart(vehicle_df.set_index('vehicle_id')['distance'])

if __name__ == "__main__":
    main()