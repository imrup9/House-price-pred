# House Price Prediction - Project Documentation

## Overview

A complete machine learning pipeline for predicting house prices using the Ames Housing dataset. Implements data exploration, feature engineering, model training, hyperparameter tuning, and deployment via FastAPI + HTML frontend.

## Project Structure

```
House price pred/
├── CLAUDE.md                          # Claude Code instructions
├── README.md                          # Project overview
├── requirements.txt                   # Python dependencies
├── HousePricePrediction.xlsx          # Raw dataset (2,919 rows)
├── House_Price_Prediction.ipynb       # Original notebook (586 lines)
├── House_Price_Prediction_Refined.ipynb  # Refined notebook (1,042 lines)
├── train_model.py                     # Training pipeline
├── predict.py                         # CLI inference
├── api_server.py                      # FastAPI server
├── predict.html                       # Frontend (served at /)
├── best_model_gradient_boosting.pkl   # Trained model (generated)
├── preprocessing_info.pkl             # Feature metadata (generated)
└── docs/
    ├── API_DOCUMENTATION.md           # API reference
    ├── PROJECT_DOCUMENTATION.md       # This file
    └── TROUBLESHOOTING.md             # Common issues & solutions
```

## Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment recommended

### Installation
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Optional: For XGBoost/LightGBM (faster training, better performance)
pip install xgboost lightgbm
```

### Training the Model
```bash
# Full training pipeline (CV, tuning, evaluation, saves model)
python train_model.py
```

Output:
- `best_model_<model_name>.pkl` - Trained pipeline
- `preprocessing_info.pkl` - Feature metadata for inference

### Inference

**CLI (example prediction)**:
```bash
python predict.py
```

**CLI (custom prediction)**:
```bash
python predict.py LotArea=8450 OverallCond=5 YearBuilt=2003 YearRemodAdd=2003 MSZoning=RL LotConfig=Inside BldgType=1Fam Exterior1st=VinylSd BsmtFinSF2=0 TotalBsmtSF=856 MSSubClass=60
```

**API Server**:
```bash
python api_server.py
# Or with uvicorn:
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

Access:
- Frontend: http://localhost:8000
- API: http://localhost:8000/api/predict
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

**Notebook**:
```bash
jupyter notebook House_Price_Prediction_Refined.ipynb
```

## Architecture

### Training Pipeline (`train_model.py`)

1. **Load Data**: Reads `HousePricePrediction.xlsx`, filters to 1,460 labeled rows
2. **Feature Engineering**: Creates `HouseAge`, `YearsSinceRemod`, `BsmtRatio`, `CondCategory`, converts `MSSubClass` to string
3. **Train/Val/Test Split**: 70% / 15% / 15% with fixed `random_state=42`
4. **Preprocessing**: ColumnTransformer with:
   - Numeric: Median imputation + RobustScaler
   - Categorical: Mode imputation + OneHotEncoder(handle_unknown='ignore')
5. **Model Evaluation**: 5-fold CV on 10+ models
6. **Hyperparameter Tuning**: GridSearchCV on top 3 models by CV MAE
7. **Final Evaluation**: On validation and test sets
8. **Persistence**: Saves best model pipeline + preprocessing metadata

### Inference Pipeline

Both `predict.py` and `api_server.py`:
1. Load model + `preprocessing_info.pkl`
2. Accept raw features (including optional `CondCategory`)
3. Compute derived features: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`
4. Auto-compute `CondCategory` from `OverallCond` if not provided
5. Pass through model pipeline (preprocessing + model)
6. Apply `np.expm1()` to convert from log-space back to dollars

### Feature Definitions

**Numeric (9)**:
- `LotArea`, `OverallCond`, `YearBuilt`, `YearRemodAdd`, `BsmtFinSF2`, `TotalBsmtSF`
- Derived: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`

**Categorical (6)**:
- `MSSubClass`, `MSZoning`, `LotConfig`, `BldgType`, `Exterior1st`
- `CondCategory` (auto-binned from `OverallCond` if not provided)

**Target**: `SalePrice` (log1p-transformed during training)

## Model Performance

| Model | Test MAE | Test RMSE | Test R² |
|-------|----------|-----------|---------|
| **Gradient Boosting** | ~$20,302 | ~$31,000 | ~0.87 |

Saved as: `best_model_gradient_boosting.pkl`

### Key Design Decisions

1. **Log-transform target** — SalePrice is right-skewed; `log1p` normalizes distribution
2. **RobustScaler** — Resistant to outliers in features like `LotArea`, `TotalBsmtSF`
3. **OneHotEncoder with `handle_unknown='ignore'`** — Handles unseen categories at inference
4. **70/15/15 split** — Separate validation set for hyperparameter tuning, test for final evaluation
5. **Derived features at inference** — Computed on-the-fly in `prepare_input_df()` (API) and `computeDerivedFeatures()` (HTML JS)
6. **`YearsSinceRemod` uses 2010** — Max year in training data (configurable via `reference_year` in preprocessing_info.pkl)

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

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `MODEL_PATH` | `best_model_gradient_boosting.pkl` | Path to model file |
| `PREPROCESSING_PATH` | `preprocessing_info.pkl` | Path to preprocessing metadata |
| `API_HOST` | `0.0.0.0` | Server host |
| `API_PORT` | `8000` | Server port |
| `REFERENCE_YEAR` | `2010` | Max year for YearsSinceRemod calculation |

### Model Selection

The training script automatically selects the best model by test MAE. The model name is saved in `preprocessing_info.pkl` and used by the API server to load the correct model file.

## Testing

After modifying training pipeline:
```bash
python train_model.py
python predict.py  # Verify CLI works
python api_server.py  # Test API at http://localhost:8000
```

### Running Tests (if added)
```bash
pytest tests/ -v
```

## Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: xgboost` | `pip install xgboost` or remove from models dict |
| `ValueError: X has N features, but model expects M` | Re-run training after feature changes; ensure `preprocessing_info.pkl` is regenerated |
| `KeyError: 'CondCategory'` at inference | Ensure `CondCategory` is in categorical_features; now auto-computed from OverallCond |
| Prediction wildly off | Check input ranges match training data (see `NUMERIC_RANGES` in predict.html) |
| Port 8000 in use | Change port in `api_server.py` or `uvicorn` command |
| `FileNotFoundError: best_model_*.pkl` | Run `python train_model.py` first |
| LightGBM TypeError | Fix `verbosity=-1` → `verbose=-1` in `train_model.py:183` |

## Git Commit Message Format

Use conventional commits with emojis:
- `🚀 feat: add XGBoost model support`
- `🐛 fix: handle unseen categories in OneHotEncoder`
- `📝 docs: update README with API usage`
- `♻️ refactor: extract feature engineering to separate module`
- `⚡ perf: optimize hyperparameter grid search`

Co-Authored-By: Claude Code <noreply@anthropic.com>

## License

MIT License - Feel free to use for learning and projects.