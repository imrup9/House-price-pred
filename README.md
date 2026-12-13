# House Price Prediction Project

A comprehensive machine learning pipeline for predicting house prices using the Ames Housing dataset.

## Project Overview

This project implements a complete ML workflow for house price prediction, including:
- Data exploration and visualization
- Feature engineering
- Robust preprocessing pipelines
- Multiple model comparison with cross-validation
- Hyperparameter tuning
- Model evaluation and interpretation
- Model persistence for deployment
- **FastAPI REST API** with interactive HTML frontend

## Quick Start

### Prerequisites
- Python 3.8+
- Virtual environment recommended

### Installation
```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install core dependencies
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
- `best_model_<model_name>.pkl` - Trained pipeline (Gradient Boosting by default)
- `preprocessing_info.pkl` - Feature metadata for inference

### Inference Options

**1. CLI (Quick Test)**
```bash
# Example prediction
python predict.py

# Custom prediction
python predict.py LotArea=8450 OverallCond=5 YearBuilt=2003 YearRemodAdd=2003 MSZoning=RL LotConfig=Inside BldgType=1Fam Exterior1st=VinylSd BsmtFinSF2=0 TotalBsmtSF=856 MSSubClass=60
```

**2. API Server (Production Ready)**
```bash
# Start server
python api_server.py
# Or with auto-reload for development:
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

Access:
- **Frontend**: http://localhost:8000
- **API Endpoint**: http://localhost:8000/api/predict
- **Interactive API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

**3. Jupyter Notebook (Analysis)**
```bash
jupyter notebook House_Price_Prediction_Refined.ipynb
```

## Documentation

| Document | Description |
|----------|-------------|
| [API Documentation](docs/API_DOCUMENTATION.md) | Complete API reference with endpoints, schemas, examples |
| [Project Documentation](docs/PROJECT_DOCUMENTATION.md) | Architecture, configuration, extending the project |
| [Troubleshooting Guide](docs/TROUBLESHOOTING.md) | Common issues, errors, and solutions |
| [CLAUDE.md](CLAUDE.md) | Development guidelines for Claude Code |

## Files

| File | Description |
|------|-------------|
| `train_model.py` | Training pipeline with CV, tuning, evaluation |
| `predict.py` | CLI inference script |
| `api_server.py` | FastAPI server with `/api/predict` endpoint |
| `predict.html` | Modern responsive frontend (dark/light mode) |
| `House_Price_Prediction_Refined.ipynb` | Complete analysis notebook (1,042 lines) |
| `HousePricePrediction.xlsx` | Original dataset (Ames Housing, 2,919 rows) |
| `requirements.txt` | Python dependencies |
| `best_model_*.pkl` | Trained model (generated after running) |
| `preprocessing_info.pkl` | Preprocessing metadata (generated after running) |

## Key Features

### Data Preprocessing
- **Missing Value Handling**: Median for numerical, mode for categorical
- **Feature Scaling**: RobustScaler (outlier-resistant)
- **Categorical Encoding**: OneHotEncoder with `handle_unknown='ignore'`
- **Target Transformation**: Log transform (log1p) for skewed price distribution

### Feature Engineering
- `HouseAge`: Years since built
- `YearsSinceRemod`: Years since last remodel (configurable reference year)
- `BsmtRatio`: Basement area / lot area ratio
- `CondCategory`: Binned overall condition (Poor/Fair/Good/Excellent) - **auto-computed from OverallCond**
- `MSSubClass`: Converted to categorical

### Models Evaluated
| Model Type | Algorithms |
|------------|------------|
| Linear | LinearRegression, Ridge, Lasso, ElasticNet |
| Tree-based | RandomForest, GradientBoosting |
| Boosting | XGBoost, LightGBM (optional) |
| Others | SVR, KNN |

### Evaluation Metrics
- **MAE** (Mean Absolute Error) - Primary metric
- **RMSE** (Root Mean Squared Error)
- **MAPE** (Mean Absolute Percentage Error)
- **R²** (Coefficient of Determination)

### Validation Strategy
- 70% Train / 15% Validation / 15% Test split
- 5-fold Cross-Validation on training set
- GridSearchCV for hyperparameter tuning (top 3 models)

## Results

The training pipeline outputs:
- Model comparison charts
- Cross-validation scores with standard deviations
- Predicted vs Actual plots
- Residual analysis
- Feature importance (for tree-based models)
- Final test set performance

### Current Best Model

| Model | Test MAE | Test RMSE | Test R² |
|-------|----------|-----------|---------|
| **Gradient Boosting** | ~$20,302 | ~$31,000 | ~0.87 |

Saved as: `best_model_gradient_boosting.pkl`

## API Usage Examples

### cURL
```bash
curl -X POST http://localhost:8000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "LotArea": 8450,
    "OverallCond": 5,
    "YearBuilt": 2003,
    "YearRemodAdd": 2003,
    "BsmtFinSF2": 0,
    "TotalBsmtSF": 856,
    "MSSubClass": "60",
    "MSZoning": "RL",
    "LotConfig": "Inside",
    "BldgType": "1Fam",
    "Exterior1st": "VinylSd"
  }'
```

### Python
```python
import requests

response = requests.post(
    "http://localhost:8000/api/predict",
    json={
        "LotArea": 8450,
        "OverallCond": 5,
        "YearBuilt": 2003,
        "YearRemodAdd": 2003,
        "BsmtFinSF2": 0,
        "TotalBsmtSF": 856,
        "MSSubClass": "60",
        "MSZoning": "RL",
        "LotConfig": "Inside",
        "BldgType": "1Fam",
        "Exterior1st": "VinylSd"
    }
)
print(response.json())
# {'predicted_price': 201440.40, 'predicted_price_formatted': '$201,440', 'model': 'Gradient Boosting', 'confidence_r2': 0.8683}
```

### JavaScript (fetch)
```javascript
const response = await fetch('/api/predict', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    LotArea: 8450,
    OverallCond: 5,
    YearBuilt: 2003,
    YearRemodAdd: 2003,
    BsmtFinSF2: 0,
    TotalBsmtSF: 856,
    MSSubClass: '60',
    MSZoning: 'RL',
    LotConfig: 'Inside',
    BldgType: '1Fam',
    Exterior1st: 'VinylSd'
  })
});
const data = await response.json();
console.log(data.predicted_price_formatted); // "$201,440"
```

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

## Common Issues

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: xgboost` | `pip install xgboost` or remove from models dict |
| `ValueError: X has N features, but model expects M` | Re-run training after feature changes; ensure `preprocessing_info.pkl` is regenerated |
| `KeyError: 'CondCategory'` at inference | Now auto-computed from `OverallCond` if not provided |
| Prediction wildly off | Check input ranges match training data (see `NUMERIC_RANGES` in predict.html) |
| Port 8000 in use | Change port in `api_server.py` or `uvicorn` command |
| LightGBM TypeError | Fix `verbosity=-1` → `verbose=-1` in `train_model.py:183` |

See [Troubleshooting Guide](docs/TROUBLESHOOTING.md) for more.

## Requirements

- Python 3.8+
- See `requirements.txt` for full list

## Dataset

The Ames Housing dataset contains 2,919 observations with 13 features:
- 4 categorical features
- 6 integer features
- 3 float features
- Target: SalePrice

Only 1,460 rows have SalePrice labels (used for training). The remaining 1,459 are the Kaggle test set.

## License

MIT License - Feel free to use for learning and projects.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `python train_model.py && python predict.py`
5. Submit a pull request

### Git Commit Message Format
Use conventional commits with emojis:
- `🚀 feat: add XGBoost model support`
- `🐛 fix: handle unseen categories in OneHotEncoder`
- `📝 docs: update README with API usage`
- `♻️ refactor: extract feature engineering to separate module`
- `⚡ perf: optimize hyperparameter grid search`