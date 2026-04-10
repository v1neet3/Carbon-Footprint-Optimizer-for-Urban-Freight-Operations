"""
Analytics Dashboard
Interactive visualization of scenario comparison results
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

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
        except FileError as e:
            print(f"Error loading results: {e}")
            print("Please run main.py first to generate results")
    
    def create_comparison_chart(self, figsize=(14, 10)):
        """Create comprehensive comparison visualization"""
        fig, axes = plt.subplots(2, 2, figsize=figsize)
        fig.suptitle('Scenario Comparison: Baseline vs Low-Emission vs Balanced', 
                     fontsize=16, fontweight='bold')
        
        scenarios = ['baseline', 'low_emission', 'balanced']
        colors = ['#757575', '#4CAF50', '#2196F3']
        
        # 1. Total Emissions by Scenario
        ax1 = axes[0, 0]
        emissions = [self.metrics.loc[s, 'total_emissions_kg'] for s in scenarios]
        bars1 = ax1.bar(scenarios, emissions, color=colors, alpha=0.8, edgecolor='black')
        ax1.set_ylabel('Total CO₂ Emissions (kg)', fontweight='bold')
        ax1.set_title('Total CO₂ Emissions by Scenario')
        ax1.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar in bars1:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.0f} kg',
                    ha='center', va='bottom', fontweight='bold')
        
        # 2. Emissions Reduction vs Baseline
        ax2 = axes[0, 1]
        reductions = [0] + self.comparison['emissions_reduction_pct'].tolist()
        bars2 = ax2.bar(scenarios, reductions, color=colors, alpha=0.8, edgecolor='black')
        ax2.set_ylabel('Emissions Reduction (%)', fontweight='bold')
        ax2.set_title('CO₂ Reduction vs Baseline')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
        ax2.grid(axis='y', alpha=0.3)
        
        for bar in bars2:
            height = bar.get_height()
            if height != 0:
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1f}%',
                        ha='center', va='bottom' if height > 0 else 'top', 
                        fontweight='bold')
        
        # 3. Distance vs Emissions Trade-off
        ax3 = axes[1, 0]
        distances = [self.metrics.loc[s, 'total_distance_km'] for s in scenarios]
        
        ax3_twin = ax3.twinx()
        
        x_pos = np.arange(len(scenarios))
        width = 0.35
        
        bars3a = ax3.bar(x_pos - width/2, distances, width, 
                        label='Distance', color='#FF9800', alpha=0.8, edgecolor='black')
        bars3b = ax3_twin.bar(x_pos + width/2, emissions, width,
                             label='Emissions', color='#F44336', alpha=0.8, edgecolor='black')
        
        ax3.set_ylabel('Total Distance (km)', fontweight='bold', color='#FF9800')
        ax3_twin.set_ylabel('Total Emissions (kg CO₂)', fontweight='bold', color='#F44336')
        ax3.set_xlabel('Scenario', fontweight='bold')
        ax3.set_title('Distance vs Emissions Trade-off')
        ax3.set_xticks(x_pos)
        ax3.set_xticklabels(scenarios)
        ax3.tick_params(axis='y', labelcolor='#FF9800')
        ax3_twin.tick_params(axis='y', labelcolor='#F44336')
        ax3.grid(axis='y', alpha=0.3)
        
        # 4. Performance Metrics Heatmap
        ax4 = axes[1, 1]
        
        # Normalize metrics for heatmap
        metrics_subset = self.metrics[[
            'total_distance_km',
            'total_emissions_kg',
            'total_time_hours',
            'avg_emissions_per_delivery'
        ]].copy()
        
        # Normalize to 0-100 scale (lower is better, so invert)
        metrics_normalized = 100 - (metrics_subset - metrics_subset.min()) / (
            metrics_subset.max() - metrics_subset.min()
        ) * 100
        
        sns.heatmap(metrics_normalized.T, annot=True, fmt='.0f', cmap='RdYlGn',
                   cbar_kws={'label': 'Performance Score (higher is better)'},
                   ax=ax4, linewidths=0.5, linecolor='gray')
        ax4.set_title('Normalized Performance Metrics')
        ax4.set_xlabel('Scenario', fontweight='bold')
        ax4.set_ylabel('Metric', fontweight='bold')
        
        plt.tight_layout()
        return fig
    
    def create_vehicle_comparison(self, figsize=(14, 6)):
        """Compare emissions by vehicle across scenarios"""
        fig, axes = plt.subplots(1, 2, figsize=figsize)
        fig.suptitle('Emissions Comparison by Vehicle', fontsize=16, fontweight='bold')
        
        # Prepare data
        all_data = []
        for scenario, df in [('Baseline', self.baseline), 
                            ('Low-Emission', self.low_emission),
                            ('Balanced', self.balanced)]:
            temp = df[['vehicle_id', 'total_emissions_kg']].copy()
            temp['scenario'] = scenario
            all_data.append(temp)
        
        combined = pd.concat(all_data, ignore_index=True)
        
        # 1. Box plot
        ax1 = axes[0]
        combined.boxplot(column='total_emissions_kg', by='scenario', ax=ax1)
        ax1.set_title('Distribution of Emissions per Route')
        ax1.set_ylabel('CO₂ Emissions per Route (kg)', fontweight='bold')
        ax1.set_xlabel('Scenario', fontweight='bold')
        plt.sca(ax1)
        plt.xticks(rotation=0)
        
        # 2. Top 10 worst routes comparison
        ax2 = axes[1]
        
        baseline_top = self.baseline.nlargest(10, 'total_emissions_kg')[['vehicle_id', 'total_emissions_kg']]
        
        # Find corresponding routes in other scenarios
        comparison_data = []
        for vid in baseline_top['vehicle_id']:
            base_val = self.baseline[self.baseline['vehicle_id'] == vid]['total_emissions_kg'].values[0]
            low_val = self.low_emission[self.low_emission['vehicle_id'] == vid]['total_emissions_kg'].values
            bal_val = self.balanced[self.balanced['vehicle_id'] == vid]['total_emissions_kg'].values
            
            low_val = low_val[0] if len(low_val) > 0 else base_val
            bal_val = bal_val[0] if len(bal_val) > 0 else base_val
            
            comparison_data.append({
                'vehicle': vid,
                'Baseline': base_val,
                'Low-Emission': low_val,
                'Balanced': bal_val
            })
        
        comp_df = pd.DataFrame(comparison_data)
        
        x = np.arange(len(comp_df))
        width = 0.25
        
        ax2.bar(x - width, comp_df['Baseline'], width, label='Baseline', 
               color='#757575', alpha=0.8, edgecolor='black')
        ax2.bar(x, comp_df['Low-Emission'], width, label='Low-Emission',
               color='#4CAF50', alpha=0.8, edgecolor='black')
        ax2.bar(x + width, comp_df['Balanced'], width, label='Balanced',
               color='#2196F3', alpha=0.8, edgecolor='black')
        
        ax2.set_ylabel('CO₂ Emissions (kg)', fontweight='bold')
        ax2.set_xlabel('Vehicle ID', fontweight='bold')
        ax2.set_title('Top 10 Highest-Emission Routes (Baseline)')
        ax2.set_xticks(x)
        ax2.set_xticklabels(comp_df['vehicle'], rotation=45, ha='right')
        ax2.legend()
        ax2.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        return fig
    
    def generate_report(self, output_file='results/analysis_report.txt'):
        """Generate text report summarizing findings"""
        with open(output_file, 'w') as f:
            f.write("="*80 + "\n")
            f.write("CARBON FOOTPRINT OPTIMIZER - ANALYSIS REPORT\n")
            f.write("="*80 + "\n\n")
            
            f.write("EXECUTIVE SUMMARY\n")
            f.write("-"*80 + "\n")
            baseline_emissions = self.metrics.loc['baseline', 'total_emissions_kg']
            low_emission_emissions = self.metrics.loc['low_emission', 'total_emissions_kg']
            balanced_emissions = self.metrics.loc['balanced', 'total_emissions_kg']
            
            low_reduction = (baseline_emissions - low_emission_emissions) / baseline_emissions * 100
            balanced_reduction = (baseline_emissions - balanced_emissions) / baseline_emissions * 100
            
            f.write(f"\nTotal routes analyzed: {int(self.metrics.loc['baseline', 'total_vehicles'])}\n")
            f.write(f"Total deliveries: {int(self.metrics.loc['baseline', 'total_deliveries'])}\n\n")
            
            f.write("EMISSIONS SUMMARY:\n")
            f.write(f"  Baseline:      {baseline_emissions:.2f} kg CO₂\n")
            f.write(f"  Low-Emission:  {low_emission_emissions:.2f} kg CO₂ ({low_reduction:.1f}% reduction)\n")
            f.write(f"  Balanced:      {balanced_emissions:.2f} kg CO₂ ({balanced_reduction:.1f}% reduction)\n\n")
            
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
            f.write(f"1. The Low-Emission scenario reduces CO₂ emissions by {low_reduction:.1f}%\n")
            f.write(f"   compared to the traditional distance-based routing.\n\n")
            f.write(f"2. The Balanced scenario achieves {balanced_reduction:.1f}% emission reduction\n")
            f.write(f"   while maintaining better service time performance.\n\n")
            
            avg_emissions_per_delivery_baseline = self.metrics.loc['baseline', 'avg_emissions_per_delivery']
            avg_emissions_per_delivery_low = self.metrics.loc['low_emission', 'avg_emissions_per_delivery']
            
            f.write(f"3. Average emissions per delivery improved from {avg_emissions_per_delivery_baseline:.2f} kg\n")
            f.write(f"   (baseline) to {avg_emissions_per_delivery_low:.2f} kg (low-emission).\n\n")
            
            f.write("="*80 + "\n")
        
        print(f"✓ Report saved to {output_file}")
    
    def show_all_visualizations(self):
        """Display all visualizations"""
        # Create visualizations
        fig1 = self.create_comparison_chart()
        fig2 = self.create_vehicle_comparison()
        
        # Save figures
        fig1.savefig('results/scenario_comparison.png', dpi=300, bbox_inches='tight')
        fig2.savefig('results/vehicle_comparison.png', dpi=300, bbox_inches='tight')
        
        print("✓ Visualizations saved to results/")
        
        plt.show()


if __name__ == '__main__':
    dashboard = DashboardGenerator('results')
    dashboard.generate_report()
    dashboard.show_all_visualizations()
