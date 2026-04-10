"""
Scenario Comparison
Compare different routing strategies using actual dataset
"""

import pandas as pd
import numpy as np
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from optimization.vrptw_solver import VRPTWSolver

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
        
        print(f"\n{'='*80}")
        print("RUNNING SCENARIO COMPARISON ON ACTUAL DATASET")
        print(f"{'='*80}")
        print(f"Vehicles: {len(vehicle_ids)}")
        print(f"Total deliveries: {len(self.deliveries)}")
        print(f"Scenarios: {list(scenarios.keys())}")
        print(f"Time limit per vehicle: {time_limit}s")
        
        for scenario_name, objective in scenarios.items():
            print(f"\n{'-'*80}")
            print(f"Scenario: {scenario_name.upper()} (objective: {objective})")
            print(f"{'-'*80}")
            
            scenario_results = []
            successful = 0
            failed = 0
            
            for vid in vehicle_ids:
                vehicle_deliveries = self.deliveries[self.deliveries['Vehicle_ID'] == vid]
                num_deliveries = len(vehicle_deliveries)

                if num_deliveries == 0:
                    continue

                batches = self._split_vehicle_deliveries(vid)
                if len(batches) == 0:
                    failed += 1
                    print(f"✗ {vid}: No feasible delivery batches")
                    continue

                for batch_idx, batch_df in enumerate(batches, start=1):
                    solution = self.solver.solve_batch(
                        vid,
                        batch_df,
                        objective=objective,
                        time_limit=time_limit
                    )

                    if solution:
                        solution['trip_id'] = f'{vid}_trip{batch_idx}'
                        scenario_results.append(solution)
                        successful += 1
                        print(f"✓ {vid} trip {batch_idx}: {solution['num_deliveries']} deliveries, "
                              f"{solution['total_emissions_kg']:.1f} kg CO2, "
                              f"{solution['total_distance_km']:.1f} km")
                    else:
                        failed += 1
                        print(f"✗ {vid} trip {batch_idx}: No solution found ({len(batch_df)} deliveries)")
            
            print(f"\nResults: {successful} successful, {failed} failed")
            self.results[scenario_name] = scenario_results
        
        return self.results

    def _split_vehicle_deliveries(self, vehicle_id):
        """Split a vehicle's assigned deliveries into feasible route batches."""
        vehicle = self.vehicles[self.vehicles['Vehicle_ID'] == vehicle_id]
        if vehicle.empty:
            return []

        vehicle_capacity = int(vehicle.iloc[0]['Capacity_kg'])
        vehicle_deliveries = self.deliveries[self.deliveries['Vehicle_ID'] == vehicle_id]
        if len(vehicle_deliveries) == 0:
            return []

        vehicle_deliveries = vehicle_deliveries.sort_values('TimeWindow_Start')
        max_deliveries_per_trip = int(600 / 5)
        batches = []
        current_batch = []
        current_demand = 0

        for _, row in vehicle_deliveries.iterrows():
            demand = int(row['Demand_kg'])

            if demand > vehicle_capacity:
                if current_batch:
                    batches.append(pd.DataFrame(current_batch))
                    current_batch = []
                    current_demand = 0
                batches.append(pd.DataFrame([row]))
                continue

            if (current_demand + demand > vehicle_capacity) or (len(current_batch) >= max_deliveries_per_trip):
                batches.append(pd.DataFrame(current_batch))
                current_batch = []
                current_demand = 0

            current_batch.append(row)
            current_demand += demand

        if current_batch:
            batches.append(pd.DataFrame(current_batch))

        return batches
    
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
                'avg_emissions_per_route': df['total_emissions_kg'].mean(),
                'avg_time_per_route_hours': (df['total_time_min'].mean() / 60)
            }
        
        return pd.DataFrame(metrics).T
    
    def compare_to_baseline(self):
        """Calculate improvement vs baseline scenario"""
        if 'baseline' not in self.results:
            print("Error: Baseline scenario not run")
            return None
        
        baseline = self.results['baseline']
        if len(baseline) == 0:
            print("Error: No baseline results")
            return None

        def aggregate_by_vehicle(df):
            return df.groupby('vehicle_id').agg(
                total_distance_km=('total_distance_km', 'sum'),
                total_time_min=('total_time_min', 'sum'),
                total_emissions_kg=('total_emissions_kg', 'sum'),
                total_load_kg=('total_load_kg', 'sum'),
                num_deliveries=('num_deliveries', 'sum')
            ).reset_index()

        baseline_df = pd.DataFrame(baseline)
        baseline_df = aggregate_by_vehicle(baseline_df)
        
        comparisons = []
        
        for scenario_name, results in self.results.items():
            if scenario_name == 'baseline' or len(results) == 0:
                continue
            
            scenario_df = pd.DataFrame(results)
            scenario_agg = aggregate_by_vehicle(scenario_df)
            
            # Merge on vehicle_id to compare same routes
            comparison = baseline_df.merge(
                scenario_agg,
                on='vehicle_id',
                suffixes=('_baseline', f'_{scenario_name}')
            )
            
            if len(comparison) == 0:
                continue
            
            total_emissions_baseline = comparison['total_emissions_kg_baseline'].sum()
            total_emissions_scenario = comparison[f'total_emissions_kg_{scenario_name}'].sum()
            
            total_distance_baseline = comparison['total_distance_km_baseline'].sum()
            total_distance_scenario = comparison[f'total_distance_km_{scenario_name}'].sum()
            
            total_time_baseline = comparison['total_time_min_baseline'].sum()
            total_time_scenario = comparison[f'total_time_min_{scenario_name}'].sum()
            
            comparisons.append({
                'scenario': scenario_name,
                'vehicles_compared': len(comparison),
                'emissions_reduction_kg': total_emissions_baseline - total_emissions_scenario,
                'emissions_reduction_pct': ((total_emissions_baseline - total_emissions_scenario) / 
                                           total_emissions_baseline * 100) if total_emissions_baseline > 0 else 0,
                'distance_change_km': total_distance_scenario - total_distance_baseline,
                'distance_change_pct': ((total_distance_scenario - total_distance_baseline) / 
                                       total_distance_baseline * 100) if total_distance_baseline > 0 else 0,
                'time_change_min': total_time_scenario - total_time_baseline,
                'time_change_pct': ((total_time_scenario - total_time_baseline) / 
                                   total_time_baseline * 100) if total_time_baseline > 0 else 0
            })
        
        return pd.DataFrame(comparisons)
    
    def print_summary(self):
        """Print comprehensive summary of all scenarios"""
        print(f"\n{'='*80}")
        print("SCENARIO COMPARISON SUMMARY - ACTUAL DATASET RESULTS")
        print(f"{'='*80}\n")
        
        # Overall metrics
        metrics_df = self.calculate_metrics()
        if len(metrics_df) > 0:
            print("OVERALL METRICS BY SCENARIO:")
            print(metrics_df.to_string())
        
        # Comparison to baseline
        comparison_df = self.compare_to_baseline()
        if comparison_df is not None and len(comparison_df) > 0:
            print(f"\n{'='*80}")
            print("IMPROVEMENT vs BASELINE:")
            print(f"{'='*80}\n")
            print(comparison_df.to_string(index=False))
            
            # Highlight key findings
            print(f"\n{'='*80}")
            print("KEY FINDINGS FROM ACTUAL DATA:")
            print(f"{'='*80}")
            
            for _, row in comparison_df.iterrows():
                print(f"\n{row['scenario'].upper().replace('_', '-')}:")
                print(f"  Vehicles optimized: {int(row['vehicles_compared'])}")
                print(f"  CO2 Reduction: {row['emissions_reduction_kg']:.1f} kg "
                      f"({row['emissions_reduction_pct']:.1f}%)")
                print(f"  Distance Change: {row['distance_change_km']:+.1f} km "
                      f"({row['distance_change_pct']:+.1f}%)")
                print(f"  Time Change: {row['time_change_min']:+.0f} min "
                      f"({row['time_change_pct']:+.1f}%)")
        
        print(f"\n{'='*80}\n")
    
    def export_results(self, output_dir='results'):
        """Export results to CSV files"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Export detailed results for each scenario
        for scenario_name, results in self.results.items():
            if len(results) > 0:
                df = pd.DataFrame(results)
                # Remove the locations column as it's complex
                if 'locations' in df.columns:
                    df = df.drop('locations', axis=1)
                df.to_csv(f'{output_dir}/{scenario_name}_routes.csv', index=False)
        
        # Export metrics comparison
        metrics_df = self.calculate_metrics()
        if len(metrics_df) > 0:
            metrics_df.to_csv(f'{output_dir}/scenario_metrics.csv')
        
        # Export improvement comparison
        comparison_df = self.compare_to_baseline()
        if comparison_df is not None and len(comparison_df) > 0:
            comparison_df.to_csv(f'{output_dir}/baseline_comparison.csv', index=False)
        
        print(f"✓ Results exported to {output_dir}/")


if __name__ == '__main__':
    # Test scenario comparison
    print("Loading actual dataset...")
    
    if not os.path.exists('data/processed/vehicles_processed.csv'):
        print("Error: Please run data/feature_engineering.py first!")
        sys.exit(1)
    
    vehicles = pd.read_csv('data/processed/vehicles_processed.csv')
    deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
    traffic = pd.read_csv('data/processed/traffic_processed.csv')
    
    comparator = ScenarioComparator(vehicles, deliveries, traffic)
    
    # Run for all vehicles
    comparator.run_all_scenarios(time_limit=30)
    
    # Print summary
    comparator.print_summary()
    
    # Export results
    comparator.export_results()
    
    print("\n✓ Scenario comparison complete!")
