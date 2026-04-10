"""
Emissions Prediction Model
Trains ML model to predict CO2 emissions based on route characteristics
Adapted for the actual Urban Freight dataset
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import os
import sys

class EmissionsModel:
    def __init__(self, model_type='gradient_boosting'):
        """
        Initialize emissions prediction model
        
        Args:
            model_type: 'gradient_boosting', 'random_forest', or 'ridge'
        """
        self.model_type = model_type
        self.model = None
        self.feature_columns = None
        self.metrics = {}
        
    def prepare_features(self, df):
        """
        Select and prepare features for training
        """
        # Define feature columns based on available data
        base_features = [
            'Total_Distance_km',
            'Avg_Speed_kmh',
            'Num_Segments',
            'Num_Deliveries',
            'Total_Demand_kg',
            'Capacity_kg',
            'Fuel_Consum',
            'Num_Incidents'
        ]
        
        # Optional features
        optional_features = [
            'Avg_Priority',
            'Avg_Window_Hours',
            'Avg_Confidence'
        ]
        
        # Start with base features
        feature_cols = [col for col in base_features if col in df.columns]
        
        # Add optional features if available
        feature_cols.extend([col for col in optional_features if col in df.columns])
        
        # Add traffic percentage columns if they exist
        traffic_cols = [col for col in df.columns if col.startswith('Pct_')]
        feature_cols.extend(traffic_cols)
        
        # Store feature columns
        self.feature_columns = feature_cols
        
        return df[self.feature_columns].copy()
    
    def train(self, route_data, target_col='Estimated_CO2_kg', test_size=0.2):
        """
        Train the emissions prediction model
        
        Args:
            route_data: DataFrame with route features and emissions target
            target_col: Name of target column (CO2 emissions)
            test_size: Proportion of data for testing
        """
        print(f"\n{'='*80}")
        print("TRAINING EMISSIONS PREDICTION MODEL")
        print(f"{'='*80}")
        
        # Prepare features
        X = self.prepare_features(route_data)
        y = route_data[target_col]
        
        print(f"\nDataset: {len(X)} routes")
        print(f"Features ({len(self.feature_columns)}):")
        for i, feat in enumerate(self.feature_columns, 1):
            print(f"  {i:2d}. {feat}")
        print(f"\nTarget: {target_col}")
        print(f"  Range: {y.min():.2f} - {y.max():.2f} kg CO2")
        print(f"  Mean: {y.mean():.2f} kg CO2")
        
        # Train-test split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        print(f"\nTrain set: {len(X_train)} routes")
        print(f"Test set: {len(X_test)} routes")
        
        # Initialize model
        if self.model_type == 'gradient_boosting':
            self.model = GradientBoostingRegressor(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42,
                verbose=0
            )
        elif self.model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                verbose=0
            )
        else:  # ridge
            self.model = Ridge(alpha=1.0)
        
        print(f"\nModel: {self.model_type}")
        print("Training...")
        
        # Train
        self.model.fit(X_train, y_train)
        
        # Predictions
        y_pred_train = self.model.predict(X_train)
        y_pred_test = self.model.predict(X_test)
        
        # Evaluate
        self.metrics = {
            'train_mae': mean_absolute_error(y_train, y_pred_train),
            'test_mae': mean_absolute_error(y_test, y_pred_test),
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_pred_train)),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_pred_test)),
            'train_r2': r2_score(y_train, y_pred_train),
            'test_r2': r2_score(y_test, y_pred_test),
            'train_mape': np.mean(np.abs((y_train - y_pred_train) / y_train)) * 100,
            'test_mape': np.mean(np.abs((y_test - y_pred_test) / y_test)) * 100
        }
        
        # Cross-validation (only if enough data)
        if len(X_train) >= 5:
            try:
                cv_scores = cross_val_score(self.model, X_train, y_train, 
                                          cv=min(5, len(X_train)), 
                                          scoring='neg_mean_absolute_error')
                self.metrics['cv_mae'] = -cv_scores.mean()
                self.metrics['cv_mae_std'] = cv_scores.std()
            except:
                print("  Warning: Could not perform cross-validation")
        
        # Feature importance (for tree-based models)
        if hasattr(self.model, 'feature_importances_'):
            importance_df = pd.DataFrame({
                'Feature': self.feature_columns,
                'Importance': self.model.feature_importances_
            }).sort_values('Importance', ascending=False)
            self.feature_importance = importance_df
        
        self._print_results()
        
        return self
    
    def _print_results(self):
        """Print training results"""
        print(f"\n{'='*80}")
        print("MODEL PERFORMANCE")
        print(f"{'='*80}")
        
        print(f"\nTrain Set:")
        print(f"  MAE:   {self.metrics['train_mae']:.2f} kg CO2")
        print(f"  RMSE:  {self.metrics['train_rmse']:.2f} kg CO2")
        print(f"  R²:    {self.metrics['train_r2']:.4f}")
        print(f"  MAPE:  {self.metrics['train_mape']:.2f}%")
        
        print(f"\nTest Set:")
        print(f"  MAE:   {self.metrics['test_mae']:.2f} kg CO2")
        print(f"  RMSE:  {self.metrics['test_rmse']:.2f} kg CO2")
        print(f"  R²:    {self.metrics['test_r2']:.4f}")
        print(f"  MAPE:  {self.metrics['test_mape']:.2f}%")
        
        if 'cv_mae' in self.metrics:
            print(f"\nCross-Validation:")
            print(f"  MAE:   {self.metrics['cv_mae']:.2f} ± {self.metrics['cv_mae_std']:.2f} kg CO2")
        
        if hasattr(self, 'feature_importance'):
            print(f"\nTop 10 Most Important Features:")
            display_df = self.feature_importance.head(10).copy()
            display_df['Importance'] = display_df['Importance'].apply(lambda x: f"{x:.4f}")
            print(display_df.to_string(index=False))
        
        print(f"\n{'='*80}\n")
    
    def predict(self, route_data):
        """
        Predict CO2 emissions for new routes
        
        Args:
            route_data: DataFrame with route features
            
        Returns:
            Array of predicted CO2 emissions in kg
        """
        X = self.prepare_features(route_data)
        return self.model.predict(X)
    
    def save_model(self, filepath='models/emissions_model.pkl'):
        """Save trained model to file"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'model_type': self.model_type,
            'feature_columns': self.feature_columns,
            'metrics': self.metrics
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"✓ Model saved to {filepath}")
    
    @classmethod
    def load_model(cls, filepath='models/emissions_model.pkl'):
        """Load trained model from file"""
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        instance = cls(model_type=model_data['model_type'])
        instance.model = model_data['model']
        instance.feature_columns = model_data['feature_columns']
        instance.metrics = model_data['metrics']
        
        print(f"✓ Model loaded from {filepath}")
        return instance


if __name__ == '__main__':
    # Test the model
    print("Loading route data...")
    
    if not os.path.exists('data/processed/routes_dataset.csv'):
        print("Error: Please run data/feature_engineering.py first!")
        sys.exit(1)
    
    route_data = pd.read_csv('data/processed/routes_dataset.csv')
    
    # Train model
    model = EmissionsModel(model_type='gradient_boosting')
    model.train(route_data)
    
    # Save model
    model.save_model('models/emissions_model.pkl')
    
    print("\n✓ Emissions model training complete!")
