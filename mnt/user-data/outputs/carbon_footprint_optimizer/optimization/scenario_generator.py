"""
Scenario Comparison
Compare different routing strategies: baseline, low-emission, balanced
"""

import pandas as pd
import numpy as np
from vrptw_solver import VRPTWSolver

class ScenarioComparator:
    def __init__(self, vehicles_df, deliveries_df, traffic_df):
        """Initialize scenario comparator"""
        self.vehicles = vehicles_df
        self.deliveries = deliveries_df
        self.traffic = traffic_df
        self.solver = VRPTWSolver(vehicles_df, deliveries_df, traffic_df)
        self.results = {}
        
    def run_all_scenarios(self, vehicle_ids=None, time_limit=30):
        """
        Run all optimization scenarios for specified vehicles
        
        Args:
            vehicle_ids: List of vehicle IDs to optimize (None = all vehicles)
            time_limit: Time limit per vehicle in seconds
        """
        if vehicle_ids is None:
            vehicle_ids = self.vehicles['Vehicle_ID'].tolist()
        
        scenarios = {
            'baseline': 'distance',      # Traditional: minimize distance
            'low_emission': 'emissions',  # Green: minimize CO2
            'balanced': 'balanced'        # Hybrid: balance emissions and time
        }
        
        print(f"\n{'='*70}")
        print("RUNNING SCENARIO COMPARISON")
        print(f"{'='*70}")
        print(f"Vehicles: {len(vehicle_ids)}")
        print(f"Scenarios: {list(scenarios.keys())}")
        print(f"Time limit per vehicle: {time_limit}s")
        
        for scenario_name, objective in scenarios.items():
            print(f"\n{'-'*70}")
            print(f"Scenario: {scenario_name.upper()} (objective: {objective})")
            print(f"{'-'*70}")
            
            scenario_results = []
            
            for vehicle_id in vehicle_ids:
                solution = self.solver.solve(
                    vehicle_id, 
                    objective=objective,
                    time_limit=time_limit
                )
                
                if solution:
                    scenario_results.append(solution)
                    print(f"✓ {vehicle_id}: {solution['num_deliveries']} deliveries, "
                          f"{solution['total_emissions_kg']:.1f} kg CO2")
            
            self.results[scenario_name] = scenario_results
        
        return self.results
    
    def calculate_metrics(self):
        """Calculate aggregate metrics for each scenario"""
        metrics = {}
        
        for scenario_name, results in self.results.items():
            if len(results) == 0:
                continue
                
            df = pd.DataFrame(results)
            
            metrics[scenario_name] = {
                'total_vehicles': len(results),
                'total_deliveries': df['num_deliveries'].sum(),
                'total_distance_km': df['total_distance_km'].sum(),
                'total_time_hours': df['total_time_min'].sum() / 60,
                'total_emissions_kg': df['total_emissions_kg'].sum(),
                'total_load_kg': df['total_load_kg'].sum(),
                'avg_emissions_per_delivery': df['total_emissions_kg'].sum() / df['num_deliveries'].sum(),
                'avg_emissions_per_km': df['total_emissions_kg'].sum() / df['total_distance_km'].sum(),
                'avg_distance_per_route': df['total_distance_km'].mean(),
                'avg_emissions_per_route': df['total_emissions_kg'].mean()
            }
        
        return pd.DataFrame(metrics).T
    
    def compare_to_baseline(self):
        """Calculate improvement vs baseline scenario"""
        if 'baseline' not in self.results:
            print("Error: Baseline scenario not run")
            return None
        
        baseline = self.results['baseline']
        baseline_df = pd.DataFrame(baseline)
        
        comparisons = []
        
        for scenario_name, results in self.results.items():
            if scenario_name == 'baseline' or len(results) == 0:
                continue
            
            scenario_df = pd.DataFrame(results)
            
            # Merge on vehicle_id to compare same routes
            comparison = baseline_df.merge(
                scenario_df,
                on='vehicle_id',
                suffixes=('_baseline', f'_{scenario_name}')
            )
            
            total_emissions_baseline = comparison['total_emissions_kg_baseline'].sum()
            total_emissions_scenario = comparison[f'total_emissions_kg_{scenario_name}'].sum()
            
            total_distance_baseline = comparison['total_distance_km_baseline'].sum()
            total_distance_scenario = comparison[f'total_distance_km_{scenario_name}'].sum()
            
            total_time_baseline = comparison['total_time_min_baseline'].sum()
            total_time_scenario = comparison[f'total_time_min_{scenario_name}'].sum()
            
            comparisons.append({
                'scenario': scenario_name,
                'emissions_reduction_kg': total_emissions_baseline - total_emissions_scenario,
                'emissions_reduction_pct': ((total_emissions_baseline - total_emissions_scenario) / 
                                           total_emissions_baseline * 100),
                'distance_change_km': total_distance_scenario - total_distance_baseline,
                'distance_change_pct': ((total_distance_scenario - total_distance_baseline) / 
                                       total_distance_baseline * 100),
                'time_change_min': total_time_scenario - total_time_baseline,
                'time_change_pct': ((total_time_scenario - total_time_baseline) / 
                                   total_time_baseline * 100)
            })
        
        return pd.DataFrame(comparisons)
    
    def print_summary(self):
        """Print comprehensive summary of all scenarios"""
        print(f"\n{'='*70}")
        print("SCENARIO COMPARISON SUMMARY")
        print(f"{'='*70}\n")
        
        # Overall metrics
        metrics_df = self.calculate_metrics()
        print("OVERALL METRICS BY SCENARIO:")
        print(metrics_df.to_string())
        
        # Comparison to baseline
        comparison_df = self.compare_to_baseline()
        if comparison_df is not None:
            print(f"\n{'='*70}")
            print("IMPROVEMENT vs BASELINE:")
            print(f"{'='*70}\n")
            print(comparison_df.to_string(index=False))
            
            # Highlight key findings
            print(f"\n{'='*70}")
            print("KEY FINDINGS:")
            print(f"{'='*70}")
            
            for _, row in comparison_df.iterrows():
                print(f"\n{row['scenario'].upper()}:")
                print(f"  CO2 Reduction: {row['emissions_reduction_kg']:.1f} kg "
                      f"({row['emissions_reduction_pct']:.1f}%)")
                print(f"  Distance Change: {row['distance_change_km']:.1f} km "
                      f"({row['distance_change_pct']:.1f}%)")
                print(f"  Time Change: {row['time_change_min']:.0f} min "
                      f"({row['time_change_pct']:.1f}%)")
        
        print(f"\n{'='*70}\n")
    
    def export_results(self, output_dir='results'):
        """Export results to CSV files"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Export detailed results for each scenario
        for scenario_name, results in self.results.items():
            if len(results) > 0:
                df = pd.DataFrame(results)
                df.to_csv(f'{output_dir}/{scenario_name}_routes.csv', index=False)
        
        # Export metrics comparison
        metrics_df = self.calculate_metrics()
        metrics_df.to_csv(f'{output_dir}/scenario_metrics.csv')
        
        # Export improvement comparison
        comparison_df = self.compare_to_baseline()
        if comparison_df is not None:
            comparison_df.to_csv(f'{output_dir}/baseline_comparison.csv', index=False)
        
        print(f"✓ Results exported to {output_dir}/")


if __name__ == '__main__':
    # Test scenario comparison
    print("Loading data...")
    vehicles = pd.read_csv('../data/processed/vehicles_processed.csv')
    deliveries = pd.read_csv('../data/processed/deliveries_processed.csv')
    traffic = pd.read_csv('../data/processed/traffic_processed.csv')
    
    comparator = ScenarioComparator(vehicles, deliveries, traffic)
    
    # Run for subset of vehicles (for testing)
    test_vehicles = vehicles['Vehicle_ID'].head(5).tolist()
    comparator.run_all_scenarios(vehicle_ids=test_vehicles, time_limit=20)
    
    # Print summary
    comparator.print_summary()
    
    # Export results
    comparator.export_results()
