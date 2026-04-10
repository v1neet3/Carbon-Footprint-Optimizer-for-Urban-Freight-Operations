"""
Emissions Prediction Model
Trains ML model to predict CO2 emissions based on route characteristics
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import pickle
import os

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
        # Define feature columns
        feature_cols = [
            'Total_Distance_km',
            'Avg_Speed_kmh',
            'Num_Segments',
            'Num_Deliveries',
            'Total_Demand_kg',
            'Capacity_kg',
            'Fuel_Consum',
            'Avg_Priority',
            'Avg_Window_Hours',
            'Num_Incidents'
        ]
        
        # Add traffic percentage columns if they exist
        traffic_cols = [col for col in df.columns if col.startswith('Pct_')]
        feature_cols.extend(traffic_cols)
        
        # Add vehicle type one-hot encoding
        if 'Type' in df.columns:
            vehicle_dummies = pd.get_dummies(df['Type'], prefix='Vehicle')
            df = pd.concat([df, vehicle_dummies], axis=1)
            feature_cols.extend(vehicle_dummies.columns.tolist())
        
        # Store feature columns
        self.feature_columns = [col for col in feature_cols if col in df.columns]
        
        return df[self.feature_columns]
    
    def train(self, route_data, target_col='Estimated_CO2_kg', test_size=0.2):
        """
        Train the emissions prediction model
        
        Args:
            route_data: DataFrame with route features and emissions target
            target_col: Name of target column (CO2 emissions)
            test_size: Proportion of data for testing
        """
        print(f"\n{'='*60}")
        print("TRAINING EMISSIONS PREDICTION MODEL")
        print(f"{'='*60}")
        
        # Prepare features
        X = self.prepare_features(route_data)
        y = route_data[target_col]
        
        print(f"\nDataset: {len(X)} routes")
        print(f"Features: {len(self.feature_columns)}")
        print(f"Target: {target_col}")
        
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
                random_state=42
            )
        elif self.model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42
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
            'test_r2': r2_score(y_test, y_pred_test)
        }
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train, y_train, 
                                    cv=5, scoring='neg_mean_absolute_error')
        self.metrics['cv_mae'] = -cv_scores.mean()
        self.metrics['cv_mae_std'] = cv_scores.std()
        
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
        print(f"\n{'='*60}")
        print("MODEL PERFORMANCE")
        print(f"{'='*60}")
        
        print(f"\nTrain Set:")
        print(f"  MAE:  {self.metrics['train_mae']:.2f} kg CO2")
        print(f"  RMSE: {self.metrics['train_rmse']:.2f} kg CO2")
        print(f"  R²:   {self.metrics['train_r2']:.3f}")
        
        print(f"\nTest Set:")
        print(f"  MAE:  {self.metrics['test_mae']:.2f} kg CO2")
        print(f"  RMSE: {self.metrics['test_rmse']:.2f} kg CO2")
        print(f"  R²:   {self.metrics['test_r2']:.3f}")
        
        print(f"\nCross-Validation (5-fold):")
        print(f"  MAE:  {self.metrics['cv_mae']:.2f} ± {self.metrics['cv_mae_std']:.2f} kg CO2")
        
        if hasattr(self, 'feature_importance'):
            print(f"\nTop 10 Most Important Features:")
            print(self.feature_importance.head(10).to_string(index=False))
        
        print(f"\n{'='*60}\n")
    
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
    route_data = pd.read_csv('data/processed/routes_dataset.csv')
    
    # Train model
    model = EmissionsModel(model_type='gradient_boosting')
    model.train(route_data)
    
    # Save model
    model.save_model('models/emissions_model.pkl')
    
    print("\n✓ Emissions model training complete!")
