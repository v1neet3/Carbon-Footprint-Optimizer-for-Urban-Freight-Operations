"""
Data Preparation and Feature Engineering
Processes the actual Urban Freight & Vehicle Operations dataset
"""

import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.emissions_calculator import haversine_distance, calculate_trip_emissions

class DataPreprocessor:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        self.vehicles = None
        self.traffic = None
        self.deliveries = None
        self.observations = None
        
    def load_data(self):
        """Load all CSV files from the actual dataset"""
        print("Loading actual Urban Freight dataset...")
        print("="*80)
        
        self.vehicles = pd.read_csv(f'{self.data_dir}/vehicles.csv')
        self.traffic = pd.read_csv(f'{self.data_dir}/traffic.csv')
        self.deliveries = pd.read_csv(f'{self.data_dir}/deliveries.csv')
        self.observations = pd.read_csv(f'{self.data_dir}/observations.csv')
        
        print(f"✓ Vehicles: {len(self.vehicles)}")
        print(f"✓ Traffic segments: {len(self.traffic)}")
        print(f"✓ Deliveries: {len(self.deliveries)}")
        print(f"✓ Observations: {len(self.observations)}")
        
        # Basic data validation
        print(f"\nData validation:")
        print(f"  Unique vehicles: {self.vehicles['Vehicle_ID'].nunique()}")
        print(f"  Deliveries per vehicle: {self.deliveries.groupby('Vehicle_ID').size().to_dict()}")
        print(f"  Date range: {self.observations['Timestamp'].min()} to {self.observations['Timestamp'].max()}")
        
        return self
    
    def clean_data(self):
        """Clean and standardize the dataset"""
        print("\nCleaning data...")
        
        # Handle missing values in Traffic data
        self.traffic['Incident'] = self.traffic['Incident'].fillna('None')
        
        # Standardize column names for consistency
        # The dataset uses different naming conventions
        if 'Fuel_Consumption_L_per_km' in self.vehicles.columns:
            self.vehicles['Fuel_Consum'] = self.vehicles['Fuel_Consumption_L_per_km'] * 100  # Convert to L/100km
        
        if 'Max_Speed_kmph' in self.vehicles.columns:
            self.vehicles['Max_Speed'] = self.vehicles['Max_Speed_kmph']
        
        # Ensure consistent naming
        if 'Segment_ID' in self.traffic.columns:
            self.traffic['SegmentID'] = self.traffic['Segment_ID']
        
        if 'Observed_Segment' in self.observations.columns:
            self.observations['Observed_Seg'] = self.observations['Observed_Segment']
            
        if 'Observed_Traffic' in self.observations.columns:
            self.observations['Observed_Traf'] = self.observations['Observed_Traffic']
        
        print("✓ Data cleaned and standardized")
        return self
    
    def calculate_segment_distances(self):
        """Calculate distance for each traffic segment"""
        print("\nCalculating segment distances...")
        
        self.traffic['Segment_Distance_km'] = self.traffic.apply(
            lambda row: haversine_distance(
                row['Start_Lat'], row['Start_Lon'],
                row['End_Lat'], row['End_Lon']
            ), axis=1
        )
        
        print(f"✓ Average segment length: {self.traffic['Segment_Distance_km'].mean():.3f} km")
        print(f"✓ Total network distance: {self.traffic['Segment_Distance_km'].sum():.2f} km")
        return self
    
    def engineer_delivery_features(self):
        """Create features for each delivery"""
        print("\nEngineering delivery features...")
        
        # Merge deliveries with vehicle information
        self.deliveries = self.deliveries.merge(
            self.vehicles[['Vehicle_ID', 'Capacity_kg', 'Fuel_Consum', 'Start_Lat', 'Start_Lon']], 
            on='Vehicle_ID', 
            how='left'
        )
        
        # Calculate distance from depot to delivery
        self.deliveries['Distance_from_Depot_km'] = self.deliveries.apply(
            lambda row: haversine_distance(
                row['Start_Lat'], row['Start_Lon'],
                row['Latitude'], row['Longitude']
            ), axis=1
        )
        
        # Calculate load factor (how full is the vehicle)
        self.deliveries['Load_Factor'] = self.deliveries['Demand_kg'] / self.deliveries['Capacity_kg']
        
        # Convert time windows to datetime
        self.deliveries['TimeWindow_Start'] = pd.to_datetime(
            self.deliveries['TimeWindow_Start'], format='%H:%M:%S'
        )
        self.deliveries['TimeWindow_End'] = pd.to_datetime(
            self.deliveries['TimeWindow_End'], format='%H:%M:%S'
        )
        
        # Extract time features
        self.deliveries['Window_Start_Hour'] = self.deliveries['TimeWindow_Start'].dt.hour
        self.deliveries['Window_End_Hour'] = self.deliveries['TimeWindow_End'].dt.hour
        self.deliveries['Window_Duration_Hours'] = (
            self.deliveries['Window_End_Hour'] - self.deliveries['Window_Start_Hour']
        )
        
        # Priority encoding
        priority_map = {'Low': 1, 'Medium': 2, 'High': 3}
        self.deliveries['Priority_Score'] = self.deliveries['Priority'].map(priority_map)
        
        print(f"✓ Created features for {len(self.deliveries)} deliveries")
        print(f"  Average distance from depot: {self.deliveries['Distance_from_Depot_km'].mean():.2f} km")
        print(f"  Average load factor: {self.deliveries['Load_Factor'].mean():.2%}")
        
        return self
    
    def create_route_dataset(self):
        """
        Create aggregated route-level dataset for ML model training
        Groups deliveries by vehicle and calculates route metrics
        """
        print("\nCreating route-level dataset...")
        
        # Convert timestamps
        self.observations['Timestamp'] = pd.to_datetime(self.observations['Timestamp'])
        
        # Link observations to traffic segments
        obs_traffic = self.observations.merge(
            self.traffic[['SegmentID', 'Segment_Distance_km', 'Avg_Speed_kmph', 
                         'Traffic_Density', 'Incident']],
            left_on='Observed_Seg',
            right_on='SegmentID',
            how='left'
        )
        
        # Aggregate observations by vehicle
        route_metrics = obs_traffic.groupby('Vehicle_ID').agg({
            'Segment_Distance_km': 'sum',
            'Avg_Speed_kmph': 'mean',
            'Confidence': 'mean',
            'SegmentID': 'count'
        }).reset_index()
        
        route_metrics.columns = ['Vehicle_ID', 'Total_Distance_km', 'Avg_Speed_kmh', 
                                 'Avg_Confidence', 'Num_Segments']
        
        # Calculate traffic distribution
        traffic_dist = obs_traffic.groupby(['Vehicle_ID', 'Observed_Traf']).size().unstack(fill_value=0)
        if len(traffic_dist.columns) > 0:
            traffic_dist = traffic_dist.div(traffic_dist.sum(axis=1), axis=0)
            traffic_dist.columns = [f'Pct_{col}_Traffic' for col in traffic_dist.columns]
            traffic_dist = traffic_dist.reset_index()
            route_metrics = route_metrics.merge(traffic_dist, on='Vehicle_ID', how='left')
        
        # Count incidents
        incident_counts = obs_traffic[obs_traffic['Incident'] != 'None'].groupby('Vehicle_ID').size()
        route_metrics['Num_Incidents'] = route_metrics['Vehicle_ID'].map(incident_counts).fillna(0)
        
        # Merge with vehicle info
        route_metrics = route_metrics.merge(
            self.vehicles[['Vehicle_ID', 'Capacity_kg', 'Fuel_Consum']],
            on='Vehicle_ID',
            how='left'
        )
        
        # Aggregate delivery info per vehicle
        delivery_agg = self.deliveries.groupby('Vehicle_ID').agg({
            'Demand_kg': 'sum',
            'Delivery_ID': 'count',
            'Priority_Score': 'mean',
            'Window_Duration_Hours': 'mean'
        }).reset_index()
        
        delivery_agg.columns = ['Vehicle_ID', 'Total_Demand_kg', 'Num_Deliveries', 
                               'Avg_Priority', 'Avg_Window_Hours']
        
        route_metrics = route_metrics.merge(delivery_agg, on='Vehicle_ID', how='left')
        
        # Determine dominant traffic condition
        traffic_cols = [col for col in route_metrics.columns if col.startswith('Pct_')]
        if traffic_cols:
            route_metrics['Traffic_Weighted'] = route_metrics[traffic_cols].idxmax(axis=1).str.replace('Pct_', '').str.replace('_Traffic', '')
        else:
            route_metrics['Traffic_Weighted'] = 'Medium'
        
        # Calculate emissions target variable
        route_metrics['Estimated_CO2_kg'] = route_metrics.apply(
            lambda row: calculate_trip_emissions(
                row['Total_Distance_km'],
                row['Avg_Speed_kmh'],
                row['Fuel_Consum'],
                row['Traffic_Weighted']
            ), axis=1
        )
        
        # Fill missing values
        route_metrics = route_metrics.fillna(0)
        
        print(f"✓ Created dataset with {len(route_metrics)} routes")
        print(f"  Average CO2 per route: {route_metrics['Estimated_CO2_kg'].mean():.2f} kg")
        print(f"  Total estimated CO2: {route_metrics['Estimated_CO2_kg'].sum():.2f} kg")
        
        self.route_dataset = route_metrics
        return self
    
    def get_processed_data(self):
        """Return all processed datasets"""
        return {
            'vehicles': self.vehicles,
            'traffic': self.traffic,
            'deliveries': self.deliveries,
            'observations': self.observations,
            'routes': self.route_dataset
        }
    
    def save_processed_data(self, output_dir='data/processed'):
        """Save processed datasets"""
        os.makedirs(output_dir, exist_ok=True)
        
        self.vehicles.to_csv(f'{output_dir}/vehicles_processed.csv', index=False)
        self.traffic.to_csv(f'{output_dir}/traffic_processed.csv', index=False)
        self.deliveries.to_csv(f'{output_dir}/deliveries_processed.csv', index=False)
        self.route_dataset.to_csv(f'{output_dir}/routes_dataset.csv', index=False)
        
        print(f"\n✓ Saved processed data to {output_dir}/")
        print("="*80)


if __name__ == '__main__':
    # Process the actual dataset
    preprocessor = DataPreprocessor('data')
    preprocessor.load_data()
    preprocessor.clean_data()
    preprocessor.calculate_segment_distances()
    preprocessor.engineer_delivery_features()
    preprocessor.create_route_dataset()
    preprocessor.save_processed_data()
    
    print("\n✓ Data preprocessing complete!")
