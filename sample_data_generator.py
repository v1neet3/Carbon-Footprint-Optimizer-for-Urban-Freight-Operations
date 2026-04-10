"""
Sample Data Generator for Urban Freight & Vehicle Operations
Generates realistic data matching the structure described in the project document
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class DataGenerator:
    def __init__(self, 
                 num_vehicles=20, 
                 num_deliveries=200, 
                 num_segments=500,
                 city_center=(53.2707, -9.0568)):  # Galway coordinates
        self.num_vehicles = num_vehicles
        self.num_deliveries = num_deliveries
        self.num_segments = num_segments
        self.city_lat, self.city_lon = city_center
        
    def generate_vehicles(self):
        """Generate vehicles.csv data"""
        vehicle_types = {
            'small_van': {'capacity': 500, 'fuel_consum': 8.5},
            'medium_van': {'capacity': 1000, 'fuel_consum': 11.2},
            'large_truck': {'capacity': 2000, 'fuel_consum': 18.5}
        }
        
        vehicles = []
        for i in range(self.num_vehicles):
            vtype = np.random.choice(list(vehicle_types.keys()))
            vehicles.append({
                'Vehicle_ID': f'V{i+1:03d}',
                'Type': vtype,
                'Capacity_kg': vehicle_types[vtype]['capacity'],
                'Max_Speed': np.random.uniform(60, 90),
                'Fuel_Consum': vehicle_types[vtype]['fuel_consum'] * np.random.uniform(0.9, 1.1),
                'Start_Lat': self.city_lat + np.random.uniform(-0.01, 0.01),
                'Start_Lon': self.city_lon + np.random.uniform(-0.01, 0.01)
            })
        
        return pd.DataFrame(vehicles)
    
    def generate_traffic_segments(self):
        """Generate traffic.csv data with realistic urban road segments"""
        segments = []
        
        # Traffic density categories
        traffic_levels = ['Low', 'Medium', 'High']
        incidents = ['None', 'Accident', 'Roadwork', 'Heavy_Traffic', 'None', 'None']
        
        for i in range(self.num_segments):
            # Random segment in city area
            start_lat = self.city_lat + np.random.uniform(-0.05, 0.05)
            start_lon = self.city_lon + np.random.uniform(-0.05, 0.05)
            
            # Segment length roughly 200-800 meters
            end_lat = start_lat + np.random.uniform(-0.005, 0.005)
            end_lon = start_lon + np.random.uniform(-0.005, 0.005)
            
            traffic_dens = np.random.choice(traffic_levels, p=[0.4, 0.4, 0.2])
            incident = np.random.choice(incidents)
            
            # Average speed depends on traffic density
            if traffic_dens == 'Low':
                avg_speed = np.random.uniform(40, 60)
            elif traffic_dens == 'Medium':
                avg_speed = np.random.uniform(20, 40)
            else:  # High
                avg_speed = np.random.uniform(5, 20)
            
            # Incidents reduce speed
            if incident != 'None':
                avg_speed *= 0.6
                
            segments.append({
                'SegmentID': f'SEG{i+1:04d}',
                'StartLatitude': start_lat,
                'StartLongitude': start_lon,
                'EndLatitude': end_lat,
                'EndLongitude': end_lon,
                'Traffic_Dens': traffic_dens,
                'Avg_Speed': avg_speed,
                'Incident': incident
            })
        
        return pd.DataFrame(segments)
    
    def generate_deliveries(self, vehicles_df):
        """Generate deliveries.csv data"""
        deliveries = []
        base_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        
        priorities = ['Low', 'Medium', 'High']
        
        for i in range(self.num_deliveries):
            # Assign to random vehicle
            vehicle_id = np.random.choice(vehicles_df['Vehicle_ID'])
            
            # Random delivery location in city
            lat = self.city_lat + np.random.uniform(-0.05, 0.05)
            lon = self.city_lon + np.random.uniform(-0.05, 0.05)
            
            # Demand between 10-300 kg
            demand = np.random.uniform(10, 300)
            
            # Time window (30 min to 2 hour window)
            start_offset = np.random.randint(0, 480)  # Within 8 hours
            window_duration = np.random.randint(30, 120)
            
            time_start = base_time + timedelta(minutes=start_offset)
            time_end = time_start + timedelta(minutes=window_duration)
            
            deliveries.append({
                'Delivery_ID': f'D{i+1:04d}',
                'Vehicle_ID': vehicle_id,
                'Latitude': lat,
                'Longitude': lon,
                'Demand_kg': demand,
                'TimeWindow_Start': time_start.strftime('%H:%M'),
                'TimeWindow_End': time_end.strftime('%H:%M'),
                'Priority': np.random.choice(priorities, p=[0.3, 0.5, 0.2])
            })
        
        return pd.DataFrame(deliveries)
    
    def generate_observations(self, vehicles_df, segments_df, num_observations=1000):
        """Generate observations.csv linking vehicles to segments"""
        observations = []
        base_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        
        for i in range(num_observations):
            vehicle_id = np.random.choice(vehicles_df['Vehicle_ID'])
            segment_id = np.random.choice(segments_df['SegmentID'])
            
            # Get segment traffic
            segment = segments_df[segments_df['SegmentID'] == segment_id].iloc[0]
            observed_traffic = segment['Traffic_Dens']
            
            # Confidence based on traffic density
            if observed_traffic == 'High':
                confidence = np.random.uniform(0.7, 0.95)
            else:
                confidence = np.random.uniform(0.85, 0.99)
            
            timestamp = base_time + timedelta(minutes=np.random.randint(0, 480))
            
            observations.append({
                'Observation_ID': f'OBS{i+1:05d}',
                'Vehicle_ID': vehicle_id,
                'Timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'Observed_Seg': segment_id,
                'Observed_Traf': observed_traffic,
                'Confidence': confidence
            })
        
        return pd.DataFrame(observations)
    
    def generate_all(self, output_dir='data'):
        """Generate all datasets and save to CSV"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        print("Generating vehicles...")
        vehicles = self.generate_vehicles()
        vehicles.to_csv(f'{output_dir}/vehicles.csv', index=False)
        print(f"✓ Generated {len(vehicles)} vehicles")
        
        print("Generating traffic segments...")
        traffic = self.generate_traffic_segments()
        traffic.to_csv(f'{output_dir}/traffic.csv', index=False)
        print(f"✓ Generated {len(traffic)} traffic segments")
        
        print("Generating deliveries...")
        deliveries = self.generate_deliveries(vehicles)
        deliveries.to_csv(f'{output_dir}/deliveries.csv', index=False)
        print(f"✓ Generated {len(deliveries)} deliveries")
        
        print("Generating observations...")
        observations = self.generate_observations(vehicles, traffic)
        observations.to_csv(f'{output_dir}/observations.csv', index=False)
        print(f"✓ Generated {len(observations)} observations")
        
        return vehicles, traffic, deliveries, observations


if __name__ == '__main__':
    generator = DataGenerator(
        num_vehicles=20,
        num_deliveries=200,
        num_segments=500
    )
    generator.generate_all()
    print("\n✓ All sample data generated successfully!")
