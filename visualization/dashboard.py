"""
Analytics Dashboard - Actual Dataset Results
Interactive visualization of scenario comparison results
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

class DashboardGenerator:
    def __init__(self, results_dir='results'):
        """Initialize dashboard with results data"""
        self.results_dir = results_dir
        self.load_results()
        
    def load_results(self):
        """Load all scenario results"""
        try:
            self.metrics = pd.read_csv(f'{self.results_dir}/scenario_metrics.csv', index_col=0)
            self.comparison = pd.read_csv(f'{self.results_dir}/baseline_comparison.csv')
            
            # Load detailed route data
            self.baseline = pd.read_csv(f'{self.results_dir}/baseline_routes.csv')
            self.low_emission = pd.read_csv(f'{self.results_dir}/low_emission_routes.csv')
            self.balanced = pd.read_csv(f'{self.results_dir}/balanced_routes.csv')
            
            print("✓ Results loaded successfully")
            print(f"  Scenarios: {len(self.metrics)}")
            print(f"  Vehicles: {self.baseline['vehicle_id'].nunique()}")
            print(f"  Total deliveries: {self.baseline['num_deliveries'].sum()}")
        except FileNotFoundError as e:
            print(f"Error loading results: {e}")
            print("Please run main.py first to generate results")
            raise
    
    def create_comparison_chart(self, figsize=(16, 12)):
        """Create comprehensive comparison visualization"""
        fig = plt.figure(figsize=figsize)
        gs = fig.add_gridspec(3, 2, hspace=0.3, wspace=0.3)
        
        fig.suptitle('Carbon Footprint Optimizer - Actual Dataset Results', 
                     fontsize=18, fontweight='bold', y=0.98)
        
        scenarios = ['baseline', 'low_emission', 'balanced']
        scenario_labels = ['Baseline\n(Distance)', 'Low-Emission\n(CO₂)', 'Balanced\n(Hybrid)']
        colors = ['#757575', '#4CAF50', '#2196F3']
        
        # 1. Total Emissions by Scenario
        ax1 = fig.add_subplot(gs[0, 0])
        emissions = [self.metrics.loc[s, 'total_emissions_kg'] for s in scenarios]
        bars1 = ax1.bar(scenario_labels, emissions, color=colors, alpha=0.8, edgecolor='black', linewidth=2)
        ax1.set_ylabel('Total CO₂ Emissions (kg)', fontweight='bold', fontsize=11)
        ax1.set_title('Total CO₂ Emissions Comparison', fontsize=12, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3, linestyle='--')
        
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f} kg',
                    ha='center', va='bottom', fontweight='bold', fontsize=10)
        
        # 2. Emissions Reduction vs Baseline
        ax2 = fig.add_subplot(gs[0, 1])
        reductions = [0] + self.comparison['emissions_reduction_pct'].tolist()
        bars2 = ax2.bar(scenario_labels, reductions, color=colors, alpha=0.8, edgecolor='black', linewidth=2)
        ax2.set_ylabel('Emissions Reduction (%)', fontweight='bold', fontsize=11)
        ax2.set_title('CO₂ Reduction vs Baseline', fontsize=12, fontweight='bold')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=1)
        ax2.grid(axis='y', alpha=0.3, linestyle='--')
        
        for i, bar in enumerate(bars2):
            height = bar.get_height()
            if height != 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}%',
                        ha='center', va='bottom' if height > 0 else 'top', 
                        fontweight='bold', fontsize=10)
        
        # 3. Multi-metric Comparison
        ax3 = fig.add_subplot(gs[1, :])
        
        x = np.arange(len(scenarios))
        width = 0.25
        
        distances = [self.metrics.loc[s, 'total_distance_km'] for s in scenarios]
        times = [self.metrics.loc[s, 'total_time_hours'] for s in scenarios]
        emissions_scaled = [e / 10 for e in emissions]  # Scale for visibility
        
        bars3a = ax3.bar(x - width, distances, width, label='Distance (km)', 
                        color='#FF9800', alpha=0.8, edgecolor='black')
        bars3b = ax3.bar(x, times, width, label='Time (hours)',
                        color='#9C27B0', alpha=0.8, edgecolor='black')
        bars3c = ax3.bar(x + width, emissions_scaled, width, label='Emissions (kg/10)',
                        color='#F44336', alpha=0.8, edgecolor='black')
        
        ax3.set_ylabel('Value', fontweight='bold', fontsize=11)
        ax3.set_xlabel('Scenario', fontweight='bold', fontsize=11)
        ax3.set_title('Multi-Objective Performance Comparison', fontsize=12, fontweight='bold')
        ax3.set_xticks(x)
        ax3.set_xticklabels(scenario_labels)
        ax3.legend(loc='upper right', fontsize=10)
        ax3.grid(axis='y', alpha=0.3, linestyle='--')
        
        # 4. Per-Delivery Metrics
        ax4 = fig.add_subplot(gs[2, 0])
        
        per_delivery_emissions = [self.metrics.loc[s, 'avg_emissions_per_delivery'] for s in scenarios]
        bars4 = ax4.bar(scenario_labels, per_delivery_emissions, color=colors, 
                       alpha=0.8, edgecolor='black', linewidth=2)
        ax4.set_ylabel('CO₂ per Delivery (kg)', fontweight='bold', fontsize=11)
        ax4.set_title('Average Emissions Efficiency', fontsize=12, fontweight='bold')
        ax4.grid(axis='y', alpha=0.3, linestyle='--')
        
        for bar in bars4:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.2f}',
                    ha='center', va='bottom', fontweight='bold', fontsize=9)
        
        # 5. Trade-off Analysis
        ax5 = fig.add_subplot(gs[2, 1])
        
        # Get comparison data
        comp_data = []
        for scenario, color in zip(scenarios, colors):
            comp_data.append({
                'scenario': scenario,
                'emissions': self.metrics.loc[scenario, 'total_emissions_kg'],
                'time': self.metrics.loc[scenario, 'total_time_hours'],
                'color': color
            })
        
        for data in comp_data:
            ax5.scatter(data['time'], data['emissions'], 
                       s=300, c=data['color'], alpha=0.7, 
                       edgecolor='black', linewidth=2,
                       label=data['scenario'].replace('_', ' ').title())
        
        ax5.set_xlabel('Total Time (hours)', fontweight='bold', fontsize=11)
        ax5.set_ylabel('Total CO₂ (kg)', fontweight='bold', fontsize=11)
        ax5.set_title('Emissions vs Time Trade-off', fontsize=12, fontweight='bold')
        ax5.legend(fontsize=9)
        ax5.grid(True, alpha=0.3, linestyle='--')
        
        plt.tight_layout()
        return fig
    
    def create_vehicle_analysis(self, figsize=(14, 10)):
        """Analyze performance by vehicle"""
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('Vehicle-Level Performance Analysis', fontsize=16, fontweight='bold')
        
        # Combine all scenarios and aggregate per vehicle because each vehicle may have multiple trips
        all_data = []
        for scenario, df in [('Baseline', self.baseline), 
                            ('Low-Emission', self.low_emission),
                            ('Balanced', self.balanced)]:
            temp = df[['vehicle_id', 'num_deliveries', 'total_emissions_kg', 
                      'total_distance_km']].copy()
            temp = temp.groupby('vehicle_id', as_index=False).sum()
            temp['scenario'] = scenario
            all_data.append(temp)

        combined = pd.concat(all_data, ignore_index=True)
        
        # 1. Emissions by vehicle and scenario
        ax1 = axes[0, 0]
        pivot1 = combined.pivot(index='vehicle_id', columns='scenario', values='total_emissions_kg')
        pivot1.plot(kind='bar', ax=ax1, color=['#757575', '#2196F3', '#4CAF50'], alpha=0.8)
        ax1.set_ylabel('CO₂ Emissions (kg)', fontweight='bold')
        ax1.set_xlabel('Vehicle ID', fontweight='bold')
        ax1.set_title('Emissions by Vehicle & Scenario')
        ax1.legend(title='Scenario')
        ax1.grid(axis='y', alpha=0.3)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 2. Distance comparison
        ax2 = axes[0, 1]
        pivot2 = combined.pivot(index='vehicle_id', columns='scenario', values='total_distance_km')
        pivot2.plot(kind='bar', ax=ax2, color=['#757575', '#2196F3', '#4CAF50'], alpha=0.8)
        ax2.set_ylabel('Distance (km)', fontweight='bold')
        ax2.set_xlabel('Vehicle ID', fontweight='bold')
        ax2.set_title('Distance by Vehicle & Scenario')
        ax2.legend(title='Scenario')
        ax2.grid(axis='y', alpha=0.3)
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 3. Deliveries per vehicle
        ax3 = axes[1, 0]
        deliveries_per_vehicle = self.baseline.groupby('vehicle_id')['num_deliveries'].first()
        deliveries_per_vehicle.plot(kind='bar', ax=ax3, color='#3F51B5', alpha=0.8, edgecolor='black')
        ax3.set_ylabel('Number of Deliveries', fontweight='bold')
        ax3.set_xlabel('Vehicle ID', fontweight='bold')
        ax3.set_title('Delivery Load per Vehicle')
        ax3.grid(axis='y', alpha=0.3)
        plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # 4. Emissions efficiency
        ax4 = axes[1, 1]
        combined['emissions_per_delivery'] = combined['total_emissions_kg'] / combined['num_deliveries']
        pivot4 = combined.pivot(index='vehicle_id', columns='scenario', values='emissions_per_delivery')
        pivot4.plot(kind='bar', ax=ax4, color=['#757575', '#2196F3', '#4CAF50'], alpha=0.8)
        ax4.set_ylabel('CO₂ per Delivery (kg)', fontweight='bold')
        ax4.set_xlabel('Vehicle ID', fontweight='bold')
        ax4.set_title('Emissions Efficiency by Vehicle')
        ax4.legend(title='Scenario')
        ax4.grid(axis='y', alpha=0.3)
        plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        return fig
    
    def generate_report(self, output_file='results/analysis_report.txt'):
        """Generate text report summarizing findings"""
        with open(output_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write("CARBON FOOTPRINT OPTIMIZER - ACTUAL DATASET ANALYSIS REPORT\n")
            f.write("="*80 + "\n\n")
            
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-"*80 + "\n")
            
            baseline_emissions = self.metrics.loc['baseline', 'total_emissions_kg']
            low_emission_emissions = self.metrics.loc['low_emission', 'total_emissions_kg']
            balanced_emissions = self.metrics.loc['balanced', 'total_emissions_kg']
            
            low_reduction = (baseline_emissions - low_emission_emissions) / baseline_emissions * 100
            balanced_reduction = (baseline_emissions - balanced_emissions) / baseline_emissions * 100
            
            f.write(f"\nDataset: Urban Freight & Vehicle Operations (Delhi, India)\n")
            f.write(f"Vehicles analyzed: {int(self.metrics.loc['baseline', 'total_vehicles'])}\n")
            f.write(f"Total deliveries: {int(self.metrics.loc['baseline', 'total_deliveries'])}\n")
            f.write(f"Total distance (baseline): {self.metrics.loc['baseline', 'total_distance_km']:.2f} km\n\n")
            
            f.write("EMISSIONS SUMMARY:\n")
            f.write(f"  Baseline (Distance-optimized):  {baseline_emissions:.2f} kg CO₂\n")
            f.write(f"  Low-Emission (CO₂-optimized):   {low_emission_emissions:.2f} kg CO₂ ({low_reduction:.1f}% reduction)\n")
            f.write(f"  Balanced (Hybrid):               {balanced_emissions:.2f} kg CO₂ ({balanced_reduction:.1f}% reduction)\n\n")
            
            f.write("="*80 + "\n\n")
            
            f.write("DETAILED METRICS\n")
            f.write("-"*80 + "\n\n")
            f.write(self.metrics.to_string())
            f.write("\n\n")
            
            f.write("="*80 + "\n\n")
            
            f.write("SCENARIO COMPARISON\n")
            f.write("-"*80 + "\n\n")
            f.write(self.comparison.to_string(index=False))
            f.write("\n\n")
            
            f.write("="*80 + "\n\n")
            
            f.write("KEY FINDINGS\n")
            f.write("-"*80 + "\n\n")
            f.write(f"1. EMISSIONS REDUCTION:\n")
            f.write(f"   The Low-Emission scenario achieves {low_reduction:.1f}% CO₂ reduction\n")
            f.write(f"   ({baseline_emissions - low_emission_emissions:.1f} kg CO₂ saved)\n\n")
            
            f.write(f"2. BALANCED APPROACH:\n")
            f.write(f"   The Balanced scenario provides {balanced_reduction:.1f}% emission reduction\n")
            
            if len(self.comparison) > 0:
                balanced_time_change = self.comparison[self.comparison['scenario'] == 'balanced']['time_change_pct'].values
                if len(balanced_time_change) > 0:
                    f.write(f"   with only {balanced_time_change[0]:.1f}% time increase\n\n")
            
            f.write(f"3. DELIVERY EFFICIENCY:\n")
            avg_base = self.metrics.loc['baseline', 'avg_emissions_per_delivery']
            avg_low = self.metrics.loc['low_emission', 'avg_emissions_per_delivery']
            f.write(f"   Average emissions per delivery: {avg_base:.2f} kg (baseline) → {avg_low:.2f} kg (optimized)\n")
            f.write(f"   Improvement: {((avg_base - avg_low) / avg_base * 100):.1f}%\n\n")
            
            f.write("="*80 + "\n")
        
        print(f"✓ Report saved to {output_file}")
    
    def show_all_visualizations(self):
        """Display all visualizations"""
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['font.family'] = 'sans-serif'
        
        # Create visualizations
        print("Generating visualizations...")
        fig1 = self.create_comparison_chart()
        fig2 = self.create_vehicle_analysis()
        
        # Save figures
        os.makedirs(self.results_dir, exist_ok=True)
        fig1.savefig(f'{self.results_dir}/scenario_comparison.png', dpi=300, bbox_inches='tight')
        fig2.savefig(f'{self.results_dir}/vehicle_analysis.png', dpi=300, bbox_inches='tight')
        
        print(f"✓ Visualizations saved to {self.results_dir}/")
        
        plt.show()


if __name__ == '__main__':
    if not os.path.exists('results/scenario_metrics.csv'):
        print("Error: No results found!")
        print("Please run main.py first to generate results")
    else:
        dashboard = DashboardGenerator('results')
        dashboard.generate_report()
        dashboard.show_all_visualizations()
