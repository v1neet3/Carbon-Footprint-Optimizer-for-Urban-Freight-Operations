"""
Interactive Visualization Dashboard for Carbon Footprint Optimizer
Generates charts and visualizations from processed data
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 10)

# Load processed data
routes = pd.read_csv('data/processed/routes_dataset.csv')
deliveries = pd.read_csv('data/processed/deliveries_processed.csv')

print("\n" + "="*80)
print("CARBON FOOTPRINT OPTIMIZER - VISUALIZATION DASHBOARD")
print("="*80 + "\n")

# Create visualizations directory
os.makedirs('visualizations', exist_ok=True)

# ============================================================================
# VISUALIZATION 1: CO2 EMISSIONS BY VEHICLE
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))
colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
bars = ax.bar(routes['Vehicle_ID'], routes['Estimated_CO2_kg'], color=colors, edgecolor='black', linewidth=1.5)

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.2f} kg',
            ha='center', va='bottom', fontsize=11, fontweight='bold')

ax.set_xlabel('Vehicle ID', fontsize=12, fontweight='bold')
ax.set_ylabel('CO₂ Emissions (kg)', fontsize=12, fontweight='bold')
ax.set_title('Total CO₂ Emissions by Vehicle', fontsize=14, fontweight='bold', pad=20)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('visualizations/01_co2_by_vehicle.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/01_co2_by_vehicle.png")
plt.close()

# ============================================================================
# VISUALIZATION 2: DISTANCE VS CO2 SCATTER PLOT
# ============================================================================
fig, ax = plt.subplots(figsize=(10, 7))
scatter = ax.scatter(routes['Total_Distance_km'], routes['Estimated_CO2_kg'], 
                     s=routes['Num_Deliveries']*2, alpha=0.6, c=routes['Estimated_CO2_kg'],
                     cmap='RdYlGn_r', edgecolors='black', linewidth=1.5)

# Add vehicle labels
for idx, row in routes.iterrows():
    ax.annotate(row['Vehicle_ID'], 
                (row['Total_Distance_km'], row['Estimated_CO2_kg']),
                xytext=(5, 5), textcoords='offset points', fontweight='bold')

ax.set_xlabel('Total Distance (km)', fontsize=12, fontweight='bold')
ax.set_ylabel('CO₂ Emissions (kg)', fontsize=12, fontweight='bold')
ax.set_title('Distance vs CO₂ Emissions (bubble size = deliveries)', fontsize=14, fontweight='bold', pad=20)
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label('CO₂ (kg)', fontsize=11, fontweight='bold')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('visualizations/02_distance_vs_co2.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/02_distance_vs_co2.png")
plt.close()

# ============================================================================
# VISUALIZATION 3: ROUTE METRICS COMPARISON
# ============================================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Route Metrics Comparison', fontsize=16, fontweight='bold', y=1.00)

# Distance
ax = axes[0, 0]
bars = ax.bar(routes['Vehicle_ID'], routes['Total_Distance_km'], color='#3498db', edgecolor='black', linewidth=1.2)
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}', ha='center', va='bottom', fontsize=10)
ax.set_ylabel('Distance (km)', fontsize=11, fontweight='bold')
ax.set_title('Total Distance', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# Speed
ax = axes[0, 1]
bars = ax.bar(routes['Vehicle_ID'], routes['Avg_Speed_kmh'], color='#2ecc71', edgecolor='black', linewidth=1.2)
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height, f'{height:.1f}', ha='center', va='bottom', fontsize=10)
ax.set_ylabel('Speed (km/h)', fontsize=11, fontweight='bold')
ax.set_title('Average Speed', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# Deliveries
ax = axes[1, 0]
bars = ax.bar(routes['Vehicle_ID'], routes['Num_Deliveries'], color='#e74c3c', edgecolor='black', linewidth=1.2)
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height, f'{int(height)}', ha='center', va='bottom', fontsize=10)
ax.set_ylabel('Number of Deliveries', fontsize=11, fontweight='bold')
ax.set_title('Total Deliveries', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# Incidents
ax = axes[1, 1]
bars = ax.bar(routes['Vehicle_ID'], routes['Num_Incidents'], color='#f39c12', edgecolor='black', linewidth=1.2)
for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height, f'{int(height)}', ha='center', va='bottom', fontsize=10)
ax.set_ylabel('Number of Incidents', fontsize=11, fontweight='bold')
ax.set_title('Traffic Incidents', fontsize=12, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('visualizations/03_route_metrics.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/03_route_metrics.png")
plt.close()

# ============================================================================
# VISUALIZATION 4: TRAFFIC CONDITIONS PIE CHARTS
# ============================================================================
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Traffic Conditions Distribution by Vehicle', fontsize=16, fontweight='bold', y=1.00)

colors_traffic = ['#FF6B6B', '#FFD93D', '#4ECDC4']

for idx, (ax, (_, row)) in enumerate(zip(axes.flat, routes.iterrows())):
    traffic_data = [row['Pct_High_Traffic']*100, row['Pct_Medium_Traffic']*100, row['Pct_Low_Traffic']*100]
    labels = ['High', 'Medium', 'Low']
    
    wedges, texts, autotexts = ax.pie(traffic_data, labels=labels, autopct='%1.1f%%',
                                        colors=colors_traffic, startangle=90,
                                        textprops={'fontsize': 10, 'fontweight': 'bold'})
    ax.set_title(f'{row["Vehicle_ID"]} (CO₂: {row["Estimated_CO2_kg"]:.1f} kg)', 
                 fontsize=12, fontweight='bold')

plt.tight_layout()
plt.savefig('visualizations/04_traffic_distribution.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/04_traffic_distribution.png")
plt.close()

# ============================================================================
# VISUALIZATION 5: KEY METRICS HEATMAP
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))

# Select key metrics for heatmap
metrics_to_plot = ['Total_Distance_km', 'Avg_Speed_kmh', 'Num_Deliveries', 
                   'Total_Demand_kg', 'Num_Incidents', 'Estimated_CO2_kg']

# Normalize data for better visualization
data_normalized = routes[metrics_to_plot].copy()
for col in data_normalized.columns:
    data_normalized[col] = (data_normalized[col] - data_normalized[col].min()) / (data_normalized[col].max() - data_normalized[col].min())

data_normalized.index = routes['Vehicle_ID']

sns.heatmap(data_normalized.T, annot=routes[metrics_to_plot].T.values, fmt='.1f', 
            cmap='YlOrRd', cbar_kws={'label': 'Normalized Value'}, linewidths=1,
            linecolor='black', ax=ax)
ax.set_title('Key Metrics Heatmap (Normalized)', fontsize=14, fontweight='bold', pad=20)
ax.set_xlabel('Vehicle', fontsize=12, fontweight='bold')
ax.set_ylabel('Metric', fontsize=12, fontweight='bold')
plt.tight_layout()
plt.savefig('visualizations/05_metrics_heatmap.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/05_metrics_heatmap.png")
plt.close()

# ============================================================================
# VISUALIZATION 6: CO2 EFFICIENCY ANALYSIS
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))

# Calculate CO2 per delivery and per km
routes['CO2_per_delivery'] = routes['Estimated_CO2_kg'] / routes['Num_Deliveries']
routes['CO2_per_km'] = routes['Estimated_CO2_kg'] / routes['Total_Distance_km']

x = np.arange(len(routes))
width = 0.35

bars1 = ax.bar(x - width/2, routes['CO2_per_delivery'], width, label='CO₂ per Delivery (kg)', 
               color='#e74c3c', edgecolor='black', linewidth=1.2)
ax2 = ax.twinx()
bars2 = ax2.bar(x + width/2, routes['CO2_per_km'], width, label='CO₂ per km (kg)', 
                color='#3498db', edgecolor='black', linewidth=1.2)

# Add value labels
for bar in bars1:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height, f'{height:.3f}', 
            ha='center', va='bottom', fontsize=9)
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height, f'{height:.3f}', 
             ha='center', va='bottom', fontsize=9)

ax.set_xlabel('Vehicle', fontsize=12, fontweight='bold')
ax.set_ylabel('CO₂ per Delivery (kg)', fontsize=11, fontweight='bold', color='#e74c3c')
ax2.set_ylabel('CO₂ per km (kg)', fontsize=11, fontweight='bold', color='#3498db')
ax.set_title('CO₂ Efficiency Metrics', fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x)
ax.set_xticklabels(routes['Vehicle_ID'])
ax.tick_params(axis='y', labelcolor='#e74c3c')
ax2.tick_params(axis='y', labelcolor='#3498db')
ax.grid(axis='y', alpha=0.3)

# Combined legend
lines1, labels1 = ax.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left', fontsize=10)

plt.tight_layout()
plt.savefig('visualizations/06_co2_efficiency.png', dpi=300, bbox_inches='tight')
print("✓ Saved: visualizations/06_co2_efficiency.png")
plt.close()

# ============================================================================
# SUMMARY STATISTICS
# ============================================================================
print("\n" + "="*80)
print("SUMMARY STATISTICS")
print("="*80 + "\n")

print("Total Network Statistics:")
print(f"  • Total Distance: {routes['Total_Distance_km'].sum():.2f} km")
print(f"  • Total Deliveries: {routes['Num_Deliveries'].sum()}")
print(f"  • Total CO₂ Emissions: {routes['Estimated_CO2_kg'].sum():.2f} kg")
print(f"  • Average CO₂ per Route: {routes['Estimated_CO2_kg'].mean():.2f} kg")

print("\nVehicle Rankings by CO₂:")
ranked = routes.sort_values('Estimated_CO2_kg', ascending=False)
for idx, (_, row) in enumerate(ranked.iterrows(), 1):
    print(f"  {idx}. {row['Vehicle_ID']}: {row['Estimated_CO2_kg']:.2f} kg ({row['Num_Deliveries']} deliveries)")

print("\nEfficiency Metrics:")
print(f"  • Avg CO₂ per Delivery: {(routes['Estimated_CO2_kg'].sum() / routes['Num_Deliveries'].sum()):.4f} kg/delivery")
print(f"  • Avg CO₂ per km: {(routes['Estimated_CO2_kg'].sum() / routes['Total_Distance_km'].sum()):.4f} kg/km")

print("\n" + "="*80)
print("✓ ALL VISUALIZATIONS GENERATED SUCCESSFULLY")
print("="*80)
print("\nCharts saved to: visualizations/")
print("  1. 01_co2_by_vehicle.png")
print("  2. 02_distance_vs_co2.png")
print("  3. 03_route_metrics.png")
print("  4. 04_traffic_distribution.png")
print("  5. 05_metrics_heatmap.png")
print("  6. 06_co2_efficiency.png")
print("\n")
