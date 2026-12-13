#!/usr/bin/env python3
"""
House Price Prediction - Training Script
Run this script to train and save the best model.
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Scikit-learn
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, KFold
from sklearn.preprocessing import OneHotEncoder, StandardScaler, RobustScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    mean_absolute_percentage_error,
    r2_score,
)

# Models
from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor

# Try to import XGBoost and LightGBM
try:
    from xgboost import XGBRegressor
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

try:
    from lightgbm import LGBMRegressor
    HAS_LGBM = True
except ImportError:
    HAS_LGBM = False

import joblib

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# ============================================================
# 1. LOAD DATA
# ============================================================
print("Loading data...")
df = pd.read_excel("HousePricePrediction.xlsx")
print(f"Dataset shape: {df.shape}")

# CRITICAL FIX: Only use labeled data (1460 rows with SalePrice)
# The original 2919 includes 1459 test rows without labels
df_labeled = df[df['SalePrice'].notna()].copy()
print(f"Labeled rows: {len(df_labeled)}")

# ============================================================
# 2. FEATURE ENGINEERING
# ============================================================
print("Engineering features...")
df_feat = df_labeled.copy()

if 'Id' in df_feat.columns:
    df_feat = df_feat.drop('Id', axis=1)

target = 'SalePrice'

# Create new features
df_feat['HouseAge'] = df_feat['YearRemodAdd'] - df_feat['YearBuilt']
df_feat['HouseAge'] = df_feat['HouseAge'].clip(lower=0)
# Use max year in training data as reference year for YearsSinceRemod
REFERENCE_YEAR = int(df_feat['YearRemodAdd'].max())
df_feat['YearsSinceRemod'] = REFERENCE_YEAR - df_feat['YearRemodAdd']
df_feat['BsmtRatio'] = df_feat['TotalBsmtSF'] / df_feat['LotArea'].replace(0, np.nan)
df_feat['CondCategory'] = pd.cut(
    df_feat['OverallCond'],
    bins=[0, 3, 5, 7, 10],
    labels=['Poor', 'Fair', 'Good', 'Excellent']
)
df_feat['MSSubClass'] = df_feat['MSSubClass'].astype(str)

# ============================================================
# 3. TRAIN/VAL/TEST SPLIT
# ============================================================
X = df_feat.drop(target, axis=1)
y = df_feat[target]
y_log = np.log1p(y)

# 70/15/15 split
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y_log, test_size=0.3, random_state=RANDOM_STATE
)
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp, test_size=0.5, random_state=RANDOM_STATE
)

print(f"Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")

# Identify column types
# CondCategory is created as categorical (from pd.cut with string labels)
numeric_features = X_train.select_dtypes(include=[np.number]).columns.tolist()
categorical_features = X_train.select_dtypes(include=['object', 'string', 'category']).columns.tolist()

# Ensure CondCategory is treated as categorical
if 'CondCategory' in numeric_features:
    numeric_features.remove('CondCategory')
if 'CondCategory' not in categorical_features:
    categorical_features.append('CondCategory')

print(f"Numeric features: {len(numeric_features)}")
print(f"Categorical features: {len(categorical_features)}")

# ============================================================
# 4. PREPROCESSING PIPELINE
# ============================================================
numeric_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler', RobustScaler())
])

categorical_transformer = Pipeline(steps=[
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('encoder', OneHotEncoder(handle_unknown='ignore', sparse_output=False))
])

preprocessor = ColumnTransformer(
    transformers=[
        ('num', numeric_transformer, numeric_features),
        ('cat', categorical_transformer, categorical_features),
    ],
    remainder='passthrough'
)

# ============================================================
# 5. DEFINE MODELS
# ============================================================
models = {
    'Linear Regression': Pipeline([
        ('preprocessor', preprocessor),
        ('model', LinearRegression())
    ]),
    'Ridge': Pipeline([
        ('preprocessor', preprocessor),
        ('model', Ridge(alpha=1.0, random_state=RANDOM_STATE))
    ]),
    'Lasso': Pipeline([
        ('preprocessor', preprocessor),
        ('model', Lasso(alpha=0.1, random_state=RANDOM_STATE, max_iter=10000))
    ]),
    'ElasticNet': Pipeline([
        ('preprocessor', preprocessor),
        ('model', ElasticNet(alpha=0.1, l1_ratio=0.5, random_state=RANDOM_STATE, max_iter=10000))
    ]),
    'Random Forest': Pipeline([
        ('preprocessor', preprocessor),
        ('model', RandomForestRegressor(n_estimators=100, random_state=RANDOM_STATE, n_jobs=-1))
    ]),
    'Gradient Boosting': Pipeline([
        ('preprocessor', preprocessor),
        ('model', GradientBoostingRegressor(n_estimators=100, random_state=RANDOM_STATE))
    ]),
    'SVR': Pipeline([
        ('preprocessor', preprocessor),
        ('model', SVR(kernel='rbf', C=1.0, epsilon=0.1))
    ]),
    'KNN': Pipeline([
        ('preprocessor', preprocessor),
        ('model', KNeighborsRegressor(n_neighbors=5, n_jobs=-1))
    ]),
}

if HAS_XGB:
    models['XGBoost'] = Pipeline([
        ('preprocessor', preprocessor),
        ('model', XGBRegressor(n_estimators=100, random_state=RANDOM_STATE, n_jobs=-1, verbosity=0))
    ])

if HAS_LGBM:
    models['LightGBM'] = Pipeline([
        ('preprocessor', preprocessor),
        ('model', LGBMRegressor(n_estimators=100, random_state=RANDOM_STATE, n_jobs=-1, verbose=-1))
    ])

print(f"Models: {list(models.keys())}")

# ============================================================
# 6. CROSS-VALIDATION
# ============================================================
def evaluate_model(model, X, y, cv=5):
    scoring = {
        'MAE': 'neg_mean_absolute_error',
        'RMSE': 'neg_root_mean_squared_error',
        'MAPE': 'neg_mean_absolute_percentage_error',
        'R2': 'r2'
    }
    results = {}
    for metric_name, scoring_name in scoring.items():
        scores = cross_val_score(model, X, y, cv=cv, scoring=scoring_name, n_jobs=-1)
        if metric_name in ['MAE', 'RMSE', 'MAPE']:
            scores = -scores
        results[metric_name] = {'mean': scores.mean(), 'std': scores.std()}
    return results

cv_results = {}
cv = KFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

print("\n=== Cross-Validation Results ===")
for name, model in models.items():
    print(f"Evaluating {name}...")
    try:
        cv_results[name] = evaluate_model(model, X_train, y_train, cv=cv)
        print(f"  MAE: {cv_results[name]['MAE']['mean']:.4f} (+/- {cv_results[name]['MAE']['std']:.4f})")
        print(f"  RMSE: {cv_results[name]['RMSE']['mean']:.4f} (+/- {cv_results[name]['RMSE']['std']:.4f})")
        print(f"  MAPE: {cv_results[name]['MAPE']['mean']:.4f} (+/- {cv_results[name]['MAPE']['std']:.4f})")
        print(f"  R²: {cv_results[name]['R2']['mean']:.4f} (+/- {cv_results[name]['R2']['std']:.4f})")
    except Exception as e:
        print(f"  Error: {e}")
        cv_results[name] = None

# ============================================================
# 7. HYPERPARAMETER TUNING
# ============================================================
# Select top 3 by CV MAE
valid_results = {k: v for k, v in cv_results.items() if v is not None}
top_models = sorted(valid_results.keys(), key=lambda k: valid_results[k]['MAE']['mean'])[:3]
print(f"\nTop 3 models for tuning: {top_models}")

param_grids = {
    'Random Forest': {
        'model__n_estimators': [100, 200],
        'model__max_depth': [10, 20, None],
        'model__min_samples_split': [2, 5],
        'model__min_samples_leaf': [1, 2]
    },
    'Gradient Boosting': {
        'model__n_estimators': [100, 200],
        'model__learning_rate': [0.05, 0.1],
        'model__max_depth': [3, 5],
        'model__subsample': [0.8, 1.0]
    },
    'Ridge': {
        'model__alpha': [0.1, 1.0, 10.0, 100.0]
    },
    'XGBoost': {
        'model__n_estimators': [100, 200],
        'model__learning_rate': [0.05, 0.1],
        'model__max_depth': [3, 5],
        'model__subsample': [0.8, 1.0],
    },
    'LightGBM': {
        'model__n_estimators': [100, 200],
        'model__learning_rate': [0.05, 0.1],
        'model__max_depth': [3, 5, -1],
        'model__subsample': [0.8, 1.0],
    }
}

tuned_models = {}
for name in top_models:
    if name in param_grids:
        print(f"\nTuning {name}...")
        grid_search = GridSearchCV(
            models[name],
            param_grids[name],
            cv=3,
            scoring='neg_mean_absolute_error',
            n_jobs=-1,
            verbose=1
        )
        grid_search.fit(X_train, y_train)
        tuned_models[name] = grid_search.best_estimator_
        print(f"  Best params: {grid_search.best_params_}")
        print(f"  Best CV MAE: {-grid_search.best_score_:.4f}")
    else:
        print(f"\nNo param grid for {name}, fitting default...")
        models[name].fit(X_train, y_train)
        tuned_models[name] = models[name]

# ============================================================
# 8. FINAL EVALUATION
# ============================================================
def evaluate_on_set(model, X, y):
    y_pred_log = model.predict(X)
    y_pred = np.expm1(y_pred_log)
    y_true = np.expm1(y)
    return {
        'MAE': mean_absolute_error(y_true, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_true, y_pred)),
        'MAPE': mean_absolute_percentage_error(y_true, y_pred),
        'R2': r2_score(y_true, y_pred),
        'y_pred': y_pred,
        'y_true': y_true
    }

print("\n=== Final Evaluation ===")
final_results = {}
for name, model in tuned_models.items():
    val_results = evaluate_on_set(model, X_val, y_val)
    test_results = evaluate_on_set(model, X_test, y_test)
    final_results[name] = {'validation': val_results, 'test': test_results}
    print(f"\n{name}:")
    print(f"  Val - MAE: {val_results['MAE']:.2f}, RMSE: {val_results['RMSE']:.2f}, MAPE: {val_results['MAPE']:.4f}, R²: {val_results['R2']:.4f}")
    print(f"  Test - MAE: {test_results['MAE']:.2f}, RMSE: {test_results['RMSE']:.2f}, MAPE: {test_results['MAPE']:.4f}, R²: {test_results['R2']:.4f}")

# ============================================================
# 9. SAVE BEST MODEL
# ============================================================
best_model_name = min(final_results.keys(), key=lambda k: final_results[k]['test']['MAE'])
best_model = tuned_models[best_model_name]

print(f"\n=== Best Model: {best_model_name} ===")
print(f"Test MAE: {final_results[best_model_name]['test']['MAE']:.2f}")
print(f"Test RMSE: {final_results[best_model_name]['test']['RMSE']:.2f}")
print(f"Test MAPE: {final_results[best_model_name]['test']['MAPE']*100:.2f}%")
print(f"Test R²: {final_results[best_model_name]['test']['R2']:.4f}")

# Save model
model_filename = f"best_model_{best_model_name.replace(' ', '_').lower()}.pkl"
joblib.dump(best_model, model_filename)
print(f"\nModel saved as: {model_filename}")

# Save preprocessing info
# Get the preprocessor from the best model pipeline
best_preprocessor = best_model.named_steps['preprocessor']
cat_encoder = best_preprocessor.named_transformers_['cat'].named_steps['encoder']
cat_feature_names = cat_encoder.get_feature_names_out(categorical_features)
all_feature_names = numeric_features + list(cat_feature_names)

# Get test R² for the best model
best_test_r2 = final_results[best_model_name]['test']['R2']

preprocessing_info = {
    'numeric_features': numeric_features,
    'categorical_features': categorical_features,
    'all_feature_names': all_feature_names,
    'target_transform': 'log1p',
    'best_model': best_model_name,
    'reference_year': REFERENCE_YEAR,
    'test_r2': best_test_r2,
    'cond_bins': [0, 3, 5, 7, 10],
    'cond_labels': ['Poor', 'Fair', 'Good', 'Excellent']
}
joblib.dump(preprocessing_info, 'preprocessing_info.pkl')
print("Preprocessing info saved as: preprocessing_info.pkl")

print("\nDone!")