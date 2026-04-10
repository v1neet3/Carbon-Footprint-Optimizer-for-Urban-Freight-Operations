"""
Utility functions for distance calculations and emissions factors
"""

import numpy as np
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great circle distance between two points on Earth
    Returns distance in kilometers
    """
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    
    # Radius of earth in kilometers
    r = 6371
    
    return c * r

def calculate_route_distance(coordinates):
    """
    Calculate total distance for a route given list of (lat, lon) tuples
    """
    total_distance = 0
    for i in range(len(coordinates) - 1):
        lat1, lon1 = coordinates[i]
        lat2, lon2 = coordinates[i + 1]
        total_distance += haversine_distance(lat1, lon1, lat2, lon2)
    return total_distance


# Emission factors from European Environment Agency
# CO2 emissions in kg per liter of fuel
EMISSION_FACTORS = {
    'diesel': 2.68,  # kg CO2 per liter
    'petrol': 2.31,  # kg CO2 per liter
    'default': 2.68  # Assume diesel for delivery vehicles
}

def calculate_emissions(fuel_liters, fuel_type='diesel'):
    """
    Calculate CO2 emissions in kg given fuel consumption
    
    Args:
        fuel_liters: Fuel consumed in liters
        fuel_type: Type of fuel ('diesel', 'petrol', or 'default')
    
    Returns:
        CO2 emissions in kg
    """
    factor = EMISSION_FACTORS.get(fuel_type, EMISSION_FACTORS['default'])
    return fuel_liters * factor

def estimate_fuel_consumption(distance_km, avg_speed_kmh, vehicle_fuel_rate, traffic_density='Medium'):
    """
    Estimate fuel consumption based on distance, speed, and traffic
    
    Args:
        distance_km: Distance traveled in kilometers
        avg_speed_kmh: Average speed in km/h
        vehicle_fuel_rate: Vehicle's base fuel consumption (L/100km)
        traffic_density: Traffic level ('Low', 'Medium', 'High')
    
    Returns:
        Estimated fuel consumption in liters
    """
    # Base fuel consumption
    base_fuel = (distance_km / 100) * vehicle_fuel_rate
    
    # Traffic multiplier (congestion increases fuel use)
    traffic_multipliers = {
        'Low': 0.9,
        'Medium': 1.0,
        'High': 1.3
    }
    traffic_mult = traffic_multipliers.get(traffic_density, 1.0)
    
    # Speed multiplier (very slow or very fast increases consumption)
    if avg_speed_kmh < 20:
        speed_mult = 1.25  # Stop-and-go traffic
    elif avg_speed_kmh < 40:
        speed_mult = 1.0   # Optimal city speed
    elif avg_speed_kmh < 60:
        speed_mult = 0.95  # Good flow
    else:
        speed_mult = 1.1   # Highway speeds (less efficient for delivery vans)
    
    return base_fuel * traffic_mult * speed_mult

def calculate_trip_emissions(distance_km, avg_speed_kmh, vehicle_fuel_rate, traffic_density='Medium'):
    """
    Calculate total CO2 emissions for a trip
    
    Returns:
        CO2 emissions in kg
    """
    fuel = estimate_fuel_consumption(distance_km, avg_speed_kmh, vehicle_fuel_rate, traffic_density)
    return calculate_emissions(fuel)
