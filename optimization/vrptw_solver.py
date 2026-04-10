"""
Vehicle Routing Problem with Time Windows (VRPTW) Solver
Optimizes routes considering emissions, capacity, and time constraints
Adapted for actual Urban Freight dataset
"""

import pandas as pd
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.emissions_calculator import haversine_distance, calculate_trip_emissions

class VRPTWSolver:
    def __init__(self, vehicles_df, deliveries_df, traffic_df):
        """
        Initialize VRPTW solver
        
        Args:
            vehicles_df: DataFrame with vehicle information
            deliveries_df: DataFrame with delivery locations and requirements
            traffic_df: DataFrame with traffic segments (used for emissions)
        """
        self.vehicles = vehicles_df
        self.deliveries = deliveries_df
        self.traffic = traffic_df
        
        # Calculate average traffic conditions
        self.avg_traffic_density = self._calculate_avg_traffic()
        
    def _calculate_avg_traffic(self):
        """Calculate weighted average traffic density"""
        traffic_weights = {'Low': 1, 'Medium': 2, 'High': 3}
        
        # Handle different column names
        traffic_col = 'Traffic_Density' if 'Traffic_Density' in self.traffic.columns else 'Traffic_Dens'
        traffic_counts = self.traffic[traffic_col].value_counts()
        total = traffic_counts.sum()
        
        if total == 0:
            return 'Medium'
        
        weighted_avg = sum(traffic_counts.get(t, 0) * w for t, w in traffic_weights.items()) / total
        
        if weighted_avg < 1.5:
            return 'Low'
        elif weighted_avg < 2.5:
            return 'Medium'
        else:
            return 'High'
    
    def create_data_model(self, vehicle_id, objective='distance', deliveries_df=None):
        """
        Create data model for OR-Tools
        
        Args:
            vehicle_id: ID of vehicle to route
            objective: 'distance', 'time', 'emissions', or 'balanced'
        """
        # Filter deliveries for this vehicle or use a provided batch
        if deliveries_df is None:
            vehicle_deliveries = self.deliveries[
                self.deliveries['Vehicle_ID'] == vehicle_id
            ].reset_index(drop=True)
        else:
            vehicle_deliveries = deliveries_df.reset_index(drop=True)
        
        if len(vehicle_deliveries) == 0:
            return None
        
        # Get vehicle info
        vehicle = self.vehicles[self.vehicles['Vehicle_ID'] == vehicle_id].iloc[0]
        
        # Locations: [depot] + [delivery locations]
        locations = [(vehicle['Start_Lat'], vehicle['Start_Lon'])]
        locations.extend(
            vehicle_deliveries[['Latitude', 'Longitude']].values.tolist()
        )
        
        # Calculate distance matrix
        num_locations = len(locations)
        distance_matrix = np.zeros((num_locations, num_locations))
        
        for i in range(num_locations):
            for j in range(num_locations):
                if i != j:
                    distance_matrix[i][j] = haversine_distance(
                        locations[i][0], locations[i][1],
                        locations[j][0], locations[j][1]
                    )
        
        # Time matrix (assuming average speed based on traffic)
        avg_speeds = {'Low': 45, 'Medium': 30, 'High': 15}  # km/h
        avg_speed = avg_speeds[self.avg_traffic_density]
        time_matrix = (distance_matrix / avg_speed * 60).astype(int)  # minutes
        
        # Emissions matrix
        fuel_col = 'Fuel_Consum' if 'Fuel_Consum' in vehicle.index else 'Fuel_Consumption_L_per_km'
        if fuel_col == 'Fuel_Consumption_L_per_km':
            fuel_rate = vehicle[fuel_col] * 100  # Convert to L/100km
        else:
            fuel_rate = vehicle[fuel_col]
            
        emissions_matrix = np.zeros((num_locations, num_locations))
        for i in range(num_locations):
            for j in range(num_locations):
                if i != j:
                    emissions_matrix[i][j] = calculate_trip_emissions(
                        distance_matrix[i][j],
                        avg_speed,
                        fuel_rate,
                        self.avg_traffic_density
                    )
        
        # Time windows (convert to minutes from start of day)
        time_windows = [(0, 600)]  # Depot: 8am-6pm (600 min window)
        
        for _, delivery in vehicle_deliveries.iterrows():
            # Parse time windows
            if isinstance(delivery['TimeWindow_Start'], str):
                start_time = pd.to_datetime(delivery['TimeWindow_Start'])
                end_time = pd.to_datetime(delivery['TimeWindow_End'])
            else:
                start_time = delivery['TimeWindow_Start']
                end_time = delivery['TimeWindow_End']
            
            # Convert to minutes from 8am
            start_min = start_time.hour * 60 + start_time.minute - 480
            end_min = end_time.hour * 60 + end_time.minute - 480
            
            time_windows.append((max(0, start_min), min(600, end_min)))
        
        # Demands (in kg)
        demands = [0]  # Depot has no demand
        demands.extend(vehicle_deliveries['Demand_kg'].tolist())
        
        # Service time at each location (minutes)
        service_times = [0]  # No service time at depot
        service_times.extend([5] * len(vehicle_deliveries))  # 5 min per delivery
        
        data = {
            'distance_matrix': distance_matrix,
            'time_matrix': time_matrix,
            'emissions_matrix': emissions_matrix,
            'time_windows': time_windows,
            'demands': demands,
            'service_times': service_times,
            'vehicle_capacity': vehicle['Capacity_kg'],
            'num_vehicles': 1,
            'depot': 0,
            'locations': locations,
            'vehicle_id': vehicle_id,
            'vehicle_fuel_rate': fuel_rate,
            'objective': objective
        }
        
        return data
    
    def solve(self, vehicle_id, objective='distance', time_limit=30, deliveries_df=None):
        """
        Solve VRPTW for a single vehicle
        
        Args:
            vehicle_id: Vehicle to route
            objective: Optimization objective
            time_limit: Time limit in seconds
            
        Returns:
            Dictionary with solution details
        """
        data = self.create_data_model(vehicle_id, objective, deliveries_df)
        
        if data is None:
            return None
        
        # Create routing index manager
        manager = pywrapcp.RoutingIndexManager(
            len(data['distance_matrix']),
            data['num_vehicles'],
            data['depot']
        )
        
        # Create routing model
        routing = pywrapcp.RoutingModel(manager)
        
        # Define cost callback based on objective
        if objective == 'distance':
            matrix = data['distance_matrix']
            scale = 100
        elif objective == 'time':
            matrix = data['time_matrix']
            scale = 1
        elif objective == 'emissions':
            matrix = data['emissions_matrix']
            scale = 100
        else:  # balanced
            # Weighted combination: 50% emissions, 30% time, 20% distance
            matrix = (0.5 * data['emissions_matrix'] * 100 + 
                     0.3 * data['time_matrix'] + 
                     0.2 * data['distance_matrix'] * 100)
            scale = 1
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(matrix[from_node][to_node] * scale)
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return int(data['demands'][from_node])
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [int(data['vehicle_capacity'])],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Add time window constraint
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            service_time = data['service_times'][from_node]
            travel_time = data['time_matrix'][from_node][to_node]
            return int(service_time + travel_time)
        
        time_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.AddDimension(
            time_callback_index,
            60,  # allow 60 min slack
            600,  # maximum time per vehicle (10 hours)
            False,  # don't force start cumul to zero
            'Time'
        )
        
        time_dimension = routing.GetDimensionOrDie('Time')
        for location_idx, time_window in enumerate(data['time_windows']):
            if location_idx == 0:
                continue
            index = manager.NodeToIndex(location_idx)
            time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = time_limit
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(manager, routing, solution, data)
        else:
            return None

    def solve_batch(self, vehicle_id, batch_df, objective='distance', time_limit=30):
        """Solve a batch of deliveries for a single vehicle."""
        return self.solve(vehicle_id, objective=objective, time_limit=time_limit, deliveries_df=batch_df)
    
    def _extract_solution(self, manager, routing, solution, data):
        """Extract solution details"""
        index = routing.Start(0)
        route = []
        route_distance = 0
        route_time = 0
        route_emissions = 0
        route_load = 0
        
        time_dimension = routing.GetDimensionOrDie('Time')
        
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route.append(node)
            
            next_index = solution.Value(routing.NextVar(index))
            next_node = manager.IndexToNode(next_index)
            
            if not routing.IsEnd(next_index):
                route_distance += data['distance_matrix'][node][next_node]
                route_time += data['time_matrix'][node][next_node]
                route_emissions += data['emissions_matrix'][node][next_node]
                route_load += data['demands'][next_node]
            
            index = next_index
        
        route.append(manager.IndexToNode(index))  # Add depot at end
        
        return {
            'vehicle_id': data['vehicle_id'],
            'route': route,
            'locations': [data['locations'][i] for i in route],
            'total_distance_km': route_distance,
            'total_time_min': route_time,
            'total_emissions_kg': route_emissions,
            'total_load_kg': route_load,
            'num_deliveries': len(route) - 2,  # Exclude depot start and end
            'objective': data['objective']
        }


if __name__ == '__main__':
    # Test solver
    print("Loading data...")
    
    if not os.path.exists('data/processed/vehicles_processed.csv'):
        print("Error: Please run data/feature_engineering.py first!")
        sys.exit(1)
    
    vehicles = pd.read_csv('data/processed/vehicles_processed.csv')
    deliveries = pd.read_csv('data/processed/deliveries_processed.csv')
    traffic = pd.read_csv('data/processed/traffic_processed.csv')
    
    solver = VRPTWSolver(vehicles, deliveries, traffic)
    
    # Test with first vehicle
    vehicle_id = vehicles['Vehicle_ID'].iloc[0]
    print(f"\nSolving VRPTW for {vehicle_id}...")
    print(f"Number of deliveries: {len(deliveries[deliveries['Vehicle_ID'] == vehicle_id])}")
    
    for objective in ['distance', 'emissions', 'balanced']:
        print(f"\n{objective.upper()}:")
        solution = solver.solve(vehicle_id, objective=objective, time_limit=30)
        
        if solution:
            print(f"  ✓ Deliveries: {solution['num_deliveries']}")
            print(f"  ✓ Distance: {solution['total_distance_km']:.2f} km")
            print(f"  ✓ Time: {solution['total_time_min']:.0f} min")
            print(f"  ✓ Emissions: {solution['total_emissions_kg']:.2f} kg CO2")
        else:
            print(f"  ✗ No solution found")
    
    print("\n✓ Route optimization test complete!")
