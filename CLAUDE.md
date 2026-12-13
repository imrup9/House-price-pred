# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **House Price Prediction** project using the Ames Housing dataset. It implements a complete ML workflow including data exploration, feature engineering, model training, hyperparameter tuning, and deployment via FastAPI + HTML frontend.

**Key components:**
- `train_model.py` — Training script that evaluates 10+ models, performs CV, hyperparameter tuning, saves best model + preprocessing info
- `predict.py` — CLI inference script for making predictions
- `api_server.py` — FastAPI server with `/api/predict` endpoint
- `predict.html` — Modern responsive frontend (dark/light mode, validation, animations)
- `House_Price_Prediction_Refined.ipynb` — Complete analysis notebook (1042 lines)
- `best_model_*.pkl` — Serialized trained model (Gradient Boosting currently)
- `preprocessing_info.pkl` — Feature metadata for inference

## Development Commands

### Setup
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: for XGBoost/LightGBM (faster training)
pip install xgboost lightgbm
```

### Training
```bash
# Full training pipeline (CV, tuning, evaluation, saves model)
python train_model.py
```

### Inference
```bash
# CLI prediction with example data
python predict.py

# Custom prediction via CLI args (key=value pairs)
python predict.py LotArea=8450 OverallCond=5 YearBuilt=2003 YearRemodAdd=2003 MSZoning=RL LotConfig=Inside BldgType=1Fam Exterior1st=VinylSd BsmtFinSF2=0 TotalBsmtSF=856 MSSubClass=60 CondCategory=Good
```

### API Server
```bash
# Start FastAPI server (serves HTML at /, API at /api/predict)
python api_server.py

# Or with uvicorn directly
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

### Notebook
```bash
jupyter notebook House_Price_Prediction_Refined.ipynb
```

## Architecture & Data Flow

### Training Pipeline (`train_model.py`)
1. **Load data** — Reads `HousePricePrediction.xlsx`, filters to 1,460 labeled rows (excludes Kaggle test set)
2. **Feature engineering** — Creates: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`, `CondCategory`, converts `MSSubClass` to string
3. **Train/Val/Test split** — 70% / 15% / 15% with fixed random_state=42
4. **Preprocessing** — ColumnTransformer:
   - Numeric: Median imputation + RobustScaler
   - Categorical: Mode imputation + OneHotEncoder(handle_unknown='ignore')
5. **Model evaluation** — 5-fold CV on 10+ models (Linear, Ridge, Lasso, ElasticNet, RF, GB, SVR, KNN, XGBoost, LightGBM)
6. **Hyperparameter tuning** — GridSearchCV on top 3 models by CV MAE
7. **Final evaluation** — On validation and test sets, selects best by test MAE
8. **Persistence** — Saves best model pipeline + preprocessing metadata

### Inference Pipeline
Both `predict.py` and `api_server.py`:
1. Load model + `preprocessing_info.pkl`
2. Accept raw features (including `CondCategory` as input)
3. Compute derived features: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`
4. Pass through model pipeline (preprocessing + model)
5. Apply `np.expm1()` to convert from log-space back to dollars

### Feature Definitions

**Numeric (9):**
- `LotArea`, `OverallCond`, `YearBuilt`, `YearRemodAdd`, `BsmtFinSF2`, `TotalBsmtSF`
- Derived: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`

**Categorical (7):**
- `MSSubClass`, `MSZoning`, `LotConfig`, `BldgType`, `Exterior1st`, `CondCategory`
- Note: `CondCategory` is binned from `OverallCond` (Poor/Fair/Good/Excellent)

**Target:** `SalePrice` (log1p-transformed during training)

## Model Performance (Current Best)

| Model | Test MAE | Test RMSE | Test R² |
|-------|----------|-----------|---------|
| **Gradient Boosting** | ~$20,302 | ~$31,000 | ~0.87 |

Saved as: `best_model_gradient_boosting.pkl`

## Key Design Decisions

1. **Log-transform target** — SalePrice is right-skewed; `log1p` normalizes distribution
2. **RobustScaler** — Resistant to outliers in features like `LotArea`, `TotalBsmtSF`
3. **OneHotEncoder with `handle_unknown='ignore'`** — Handles unseen categories at inference
4. **70/15/15 split** — Separate validation set for hyperparameter tuning, test for final evaluation
5. **Derived features at inference** — `HouseAge`, `YearsSinceRemod`, `BsmtRatio` computed on-the-fly in `prepare_input_df()` (api_server.py) and `computeDerivedFeatures()` (predict.html JS)
6. **`YearsSinceRemod` uses 2010** — Max year in training data (not current year) for consistency

## Extending the Project

### Adding a New Model
1. Import in `train_model.py`
2. Add to `models` dict with preprocessing pipeline
3. Add param grid in `param_grids` if tuning desired
4. Re-run `python train_model.py`

### Adding Features
1. Add to feature engineering section in `train_model.py`
2. Update `numeric_features`/`categorical_features` detection
3. Update `api_server.py` → `PredictionRequest` model + `prepare_input_df()`
4. Update `predict.html` → form fields + `CATEGORICAL_OPTIONS` + `NUMERIC_RANGES` + `computeDerivedFeatures()` + `prepareFeatures()`
5. Retrain: `python train_model.py`

### Custom Validation Split
Modify the split ratios in `train_model.py` lines 92-97.

## File Structure

```
House price pred/
├── CLAUDE.md                          # This file
├── README.md                          # Project documentation
├── requirements.txt                   # Python dependencies
├── HousePricePrediction.xlsx          # Raw dataset (2,919 rows, 13 features + target)
├── House_Price_Prediction.ipynb       # Original notebook (586 lines)
├── House_Price_Prediction_Refined.ipynb  # Refined notebook (1,042 lines)
├── train_model.py                     # Training pipeline
├── predict.py                         # CLI inference
├── api_server.py                      # FastAPI server
├── predict.html                       # Frontend (served at /)
├── best_model_gradient_boosting.pkl   # Trained model (generated)
└── preprocessing_info.pkl             # Feature metadata (generated)
```

## Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: xgboost` | `pip install xgboost` or remove from models dict |
| `ValueError: X has N features, but model expects M` | Re-run training after feature changes; ensure `preprocessing_info.pkl` is regenerated |
| `KeyError: 'CondCategory'` at inference | Ensure `CondCategory` is in categorical_features and passed in request |
| Prediction wildly off | Check input ranges match training data (see `NUMERIC_RANGES` in predict.html) |
| Port 8000 in use | Change port in `api_server.py` or `uvicorn` command |

## Testing Changes

After modifying training pipeline:
```bash
python train_model.py
python predict.py  # Verify CLI works
python api_server.py  # Test API at http://localhost:8000
```

## Git Commit Message Format

Use conventional commits with emojis:
- `🚀 feat: add XGBoost model support`
- `🐛 fix: handle unseen categories in OneHotEncoder`
- `📝 docs: update README with API usage`
- `♻️ refactor: extract feature engineering to separate module`
- `⚡ perf: optimize hyperparameter grid search`

Co-Authored-By: Claude Code <noreply@anthropic.com>