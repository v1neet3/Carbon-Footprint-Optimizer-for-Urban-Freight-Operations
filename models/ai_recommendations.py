"""
AI Recommendation Engine for Route Optimization
Provides intelligent suggestions for scenario selection and route improvements
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any
from models.emissions_model import EmissionsModel

class AIRecommendationEngine:
    """AI-powered recommendation system for route optimization"""

    def __init__(self, emissions_model: EmissionsModel = None):
        self.model = emissions_model

    def recommend_scenario(self, scenario_results: Dict[str, Any], objectives: Dict[str, float] = None) -> Dict[str, Any]:
        """
        Recommend the best scenario based on user objectives

        Args:
            scenario_results: Results from different optimization scenarios
            objectives: User-defined weights for emissions, time, distance (0-1 scale)

        Returns:
            Recommendation with reasoning
        """
        if objectives is None:
            objectives = {'emissions': 0.5, 'time': 0.3, 'distance': 0.2}

        # Normalize objectives
        total_weight = sum(objectives.values())
        objectives = {k: v/total_weight for k, v in objectives.items()}

        scores = {}

        for scenario, results in scenario_results.items():
            # Calculate normalized scores (lower is better for all metrics)
            emissions_score = results['total_emissions'] / max(r['total_emissions'] for r in scenario_results.values())
            time_score = results.get('total_time', results['total_distance']) / max(r.get('total_time', r['total_distance']) for r in scenario_results.values())
            distance_score = results['total_distance'] / max(r['total_distance'] for r in scenario_results.values())

            # Weighted score
            total_score = (
                objectives['emissions'] * emissions_score +
                objectives['time'] * time_score +
                objectives['distance'] * distance_score
            )

            scores[scenario] = total_score

        # Find best scenario
        best_scenario = min(scores.keys(), key=lambda x: scores[x])

        # Generate reasoning
        reasoning = self._generate_reasoning(best_scenario, scenario_results[best_scenario], objectives)

        return {
            'recommended_scenario': best_scenario,
            'confidence_score': 1 - (scores[best_scenario] / max(scores.values())),
            'reasoning': reasoning,
            'all_scores': scores
        }

    def analyze_vehicle_efficiency(self, vehicle_results: List[Dict]) -> Dict[str, Any]:
        """Analyze vehicle-level efficiency and provide improvement suggestions"""

        df = pd.DataFrame(vehicle_results)

        insights = []

        # Identify high emitters
        avg_emissions = df['emissions'].mean()
        high_emitters = df[df['emissions'] > avg_emissions * 1.2]

        if len(high_emitters) > 0:
            insights.append(f"⚠️ {len(high_emitters)} vehicles exceed average emissions by 20%")

        # Identify underutilized vehicles
        avg_load = df['load_factor'].mean() if 'load_factor' in df.columns else 0.8
        underutilized = df[df['load_factor'] < avg_load * 0.7] if 'load_factor' in df.columns else []

        if len(underutilized) > 0:
            insights.append(f"📦 {len(underutilized)} vehicles are underutilized (<70% capacity)")

        # Route efficiency
        avg_distance = df['distance'].mean()
        efficient_routes = df[df['distance'] < avg_distance * 0.9]

        if len(efficient_routes) > 0:
            insights.append(f"✅ {len(efficient_routes)} vehicles have highly efficient routes")

        return {
            'insights': insights,
            'high_emitters': high_emitters['vehicle_id'].tolist() if len(high_emitters) > 0 else [],
            'underutilized': underutilized['vehicle_id'].tolist() if len(underutilized) > 0 else [],
            'efficient_vehicles': efficient_routes['vehicle_id'].tolist() if len(efficient_routes) > 0 else []
        }

    def predict_emission_savings(self, current_routes: pd.DataFrame, optimized_routes: pd.DataFrame) -> Dict[str, float]:
        """Predict potential emission savings using the ML model"""

        if self.model is None:
            return {'error': 'No emissions model available'}

        # Calculate current emissions
        current_emissions = current_routes['emissions'].sum() if 'emissions' in current_routes.columns else 0

        # Calculate optimized emissions
        optimized_emissions = optimized_routes['emissions'].sum() if 'emissions' in optimized_routes.columns else 0

        savings = current_emissions - optimized_emissions
        savings_pct = (savings / current_emissions * 100) if current_emissions > 0 else 0

        return {
            'current_emissions': current_emissions,
            'optimized_emissions': optimized_emissions,
            'absolute_savings': savings,
            'percentage_savings': savings_pct
        }

    def suggest_improvements(self, scenario_results: Dict[str, Any]) -> List[str]:
        """Suggest specific improvements based on results"""

        suggestions = []

        # Compare scenarios
        if 'baseline' in scenario_results and 'low_emission' in scenario_results:
            baseline = scenario_results['baseline']
            low_emission = scenario_results['low_emission']

            emissions_reduction = baseline['total_emissions'] - low_emission['total_emissions']
            distance_increase = low_emission['total_distance'] - baseline['total_distance']

            if emissions_reduction > 0:
                suggestions.append(f"🌱 Low-emission routing saves {emissions_reduction:.1f} kg CO₂ but increases distance by {distance_increase:.1f} km")

        # Fleet utilization
        for scenario, results in scenario_results.items():
            vehicle_analysis = self.analyze_vehicle_efficiency(results.get('vehicle_results', []))

            if vehicle_analysis['high_emitters']:
                suggestions.append(f"🔧 {scenario.title()}: Optimize routes for vehicles {', '.join(vehicle_analysis['high_emitters'][:3])}")

            if vehicle_analysis['underutilized']:
                suggestions.append(f"📦 {scenario.title()}: Consider consolidating deliveries for vehicles {', '.join(vehicle_analysis['underutilized'][:3])}")

        # Time-based suggestions
        suggestions.append("⏰ Consider time-window optimization to reduce peak-hour traffic exposure")
        suggestions.append("🚗 Evaluate electric vehicle adoption for high-emission routes")

        return suggestions

    def _generate_reasoning(self, scenario: str, results: Dict, objectives: Dict) -> str:
        """Generate human-readable reasoning for scenario recommendation"""

        reasoning_parts = []

        if objectives['emissions'] > 0.4:
            reasoning_parts.append(f"prioritizes emission reduction ({results['total_emissions']:.1f} kg CO₂)")
        elif objectives['distance'] > 0.4:
            reasoning_parts.append(f"minimizes distance ({results['total_distance']:.1f} km)")
        else:
            reasoning_parts.append("balances emissions and operational efficiency")

        reasoning = f"The {scenario} scenario is recommended because it {', '.join(reasoning_parts)}."

        return reasoning