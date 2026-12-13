# Troubleshooting Guide

## Common Issues & Solutions

---

### 1. Module Import Errors

#### `ModuleNotFoundError: No module named 'xgboost'`
```bash
# Solution 1: Install XGBoost
pip install xgboost

# Solution 2: Remove from models dict in train_model.py
# The script handles missing imports gracefully (HAS_XGB = False)
```

#### `ModuleNotFoundError: No module named 'lightgbm'`
```bash
# Solution 1: Install LightGBM
pip install lightgbm

# Solution 2: Remove from models dict in train_model.py
# The script handles missing imports gracefully (HAS_LGBM = False)
```

#### `ModuleNotFoundError: No module named 'sklearn'`
```bash
pip install scikit-learn
```

#### `ModuleNotFoundError: No module named 'fastapi'`
```bash
pip install fastapi uvicorn
```

---

### 2. Model Loading Errors

#### `FileNotFoundError: [Errno 2] No such file or directory: 'best_model_gradient_boosting.pkl'`
```bash
# Cause: Model not trained yet
# Solution: Run training first
python train_model.py
```

#### `FileNotFoundError: [Errno 2] No such file or directory: 'preprocessing_info.pkl'`
```bash
# Cause: Preprocessing metadata not generated
# Solution: Run training first
python train_model.py
```

#### `ValueError: X has N features, but model expects M`
```bash
# Cause: Feature mismatch between training and inference
# Common causes:
# 1. Feature engineering changed but model not retrained
# 2. Categorical categories differ (new unseen values)
# 3. Column order mismatch

# Solution:
# 1. Re-run training after any feature changes
python train_model.py

# 2. Ensure preprocessing_info.pkl is regenerated
# 3. Check that all expected features are present
python -c "
import joblib
info = joblib.load('preprocessing_info.pkl')
print('Numeric:', info['numeric_features'])
print('Categorical:', info['categorical_features'])
"
```

---

### 3. Training Errors

#### `KeyError: 'CondCategory'` during training
```bash
# Cause: CondCategory not properly created in feature engineering
# Solution: Check train_model.py feature engineering section
# Ensure pd.cut is applied correctly:
df_feat['CondCategory'] = pd.cut(
    df_feat['OverallCond'],
    bins=[0, 3, 5, 7, 10],
    labels=['Poor', 'Fair', 'Good', 'Excellent']
)
```

#### `ValueError: could not convert string to float` during training
```bash
# Cause: Categorical column detected as numeric or vice versa
# Solution: Check column type detection in train_model.py
# Lines 103-110: numeric_features / categorical_features detection
```

#### `LightGBM TypeError: __init__() got unexpected keyword argument 'verbosity'`
```bash
# Cause: LightGBM >= 3.3 uses 'verbose' not 'verbosity'
# Fix in train_model.py line 183:
# Change: verbosity=-1
# To: verbose=-1
```

#### Memory Error during training
```bash
# Cause: Dataset too large for available RAM
# Solutions:
# 1. Reduce CV folds from 5 to 3
# 2. Reduce n_estimators in models dict
# 3. Use smaller param grids
# 4. Train models sequentially (not parallel n_jobs=-1)
```

---

### 4. Inference Errors

#### `KeyError: 'CondCategory'` at inference (API/CLI)
```bash
# Cause: CondCategory not provided and auto-binning failed
# Current behavior: Auto-computed from OverallCond if missing
# Check api_server.py prepare_input_df() function

# If still failing, ensure OverallCond is provided and valid (1-10)
```

#### Prediction wildly off / unreasonable values
```bash
# Common causes:
# 1. Input values outside training range
# 2. Categorical values not seen during training
# 3. Feature engineering mismatch

# Debug:
# 1. Check input ranges against NUMERIC_RANGES in predict.html
# 2. Verify categorical values match CATEGORICAL_OPTIONS
# 3. Check derived features computation

# Test with known good example:
python predict.py LotArea=8450 OverallCond=5 YearBuilt=2003 YearRemodAdd=2003 MSZoning=RL LotConfig=Inside BldgType=1Fam Exterior1st=VinylSd BsmtFinSF2=0 TotalBsmtSF=856 MSSubClass=60
# Expected: ~$201,440
```

#### `Remodel year cannot be before build year`
```bash
# Cause: YearRemodAdd < YearBuilt in input
# Solution: Ensure YearRemodAdd >= YearBuilt
# (Same value if never remodeled)
```

---

### 5. API Server Errors

#### Port 8000 already in use
```bash
# Option 1: Kill existing process
# Windows:
taskkill /f /im python.exe

# Option 2: Change port in api_server.py
# Line 132: uvicorn.run(app, host="0.0.0.0", port=8000)
# Change to: port=8001

# Option 3: Use uvicorn with different port
uvicorn api_server:app --host 0.0.0.0 --port 8001 --reload
```

#### `ModuleNotFoundError` when running `python api_server.py`
```bash
# Cause: Missing dependencies
# Solution: Install requirements
pip install -r requirements.txt
pip install xgboost lightgbm  # Optional but recommended
```

#### CORS errors when calling from browser
```bash
# Current: No CORS middleware configured
# Solution: Add to api_server.py:
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### Model loads but predictions fail
```bash
# Check model compatibility:
python -c "
import joblib
model = joblib.load('best_model_gradient_boosting.pkl')
print('Model type:', type(model).__name__)
print('Steps:', [name for name, _ in model.steps])

# Test with sample data
import pandas as pd
import numpy as np
info = joblib.load('preprocessing_info.pkl')
expected = info['numeric_features'] + info['categorical_features']
print('Expected features:', len(expected))
"
```

---

### 6. Frontend Issues

#### Page doesn't load / blank screen
```bash
# Check browser console (F12) for JavaScript errors
# Common issues:
# 1. API endpoint wrong (should be /api/predict)
# 2. CORS blocking request
# 3. JavaScript syntax error

# Verify API is running:
curl http://localhost:8000/health
```

#### Form validation not working
```bash
# Check browser console
# Ensure predict.html is served from FastAPI (not opened as file://)
# API calls only work via HTTP, not file:// protocol
```

#### Dark/Light mode not switching
```bash
# Uses CSS prefers-color-scheme media query
# Test: Change OS theme or browser dev tools rendering tab
# No JavaScript toggle implemented (by design)
```

#### Number formatting issues (commas)
```bash
# Inputs auto-format with commas on blur
# On focus, commas removed for editing
# If broken: Check blur/focus event handlers in predict.html lines 849-861
```

---

### 7. Data Issues

#### Excel file not found / wrong path
```bash
# Ensure HousePricePrediction.xlsx is in project root
ls -la HousePricePrediction.xlsx

# If missing, download from Kaggle Ames Housing competition
```

#### Dataset has different columns than expected
```bash
# Check columns:
python -c "
import pandas as pd
df = pd.read_excel('HousePricePrediction.xlsx')
print('Shape:', df.shape)
print('Columns:', list(df.columns))
print('dtypes:', df.dtypes.to_dict())
"
```

#### SalePrice missing for many rows
```bash
# Expected: Original dataset has 2,919 rows, 1,460 with SalePrice
# 1,459 rows are Kaggle test set (no labels)
# Training script filters: df[df['SalePrice'].notna()]
```

---

### 8. Performance Issues

#### Training too slow
```bash
# Options:
# 1. Install XGBoost/LightGBM (much faster)
pip install xgboost lightgbm

# 2. Reduce CV folds in train_model.py
cv = KFold(n_splits=3, shuffle=True, random_state=RANDOM_STATE)  # Was 5

# 3. Reduce param grids
# 4. Use n_jobs=1 for debugging (parallel can overhead)
```

#### API response slow
```bash
# Check:
# 1. Model size (Gradient Boosting ~600KB)
# 2. Preprocessing pipeline overhead
# 3. Network latency

# Optimize:
# 1. Use uvicorn with workers: --workers 4
# 2. Consider ONNX export for faster inference
# 3. Add caching for repeated predictions
```

---

### 9. Version Compatibility

#### Python Version
- **Minimum**: Python 3.8
- **Recommended**: Python 3.10+
- **Tested**: Python 3.11

#### Key Package Versions
```text
pandas>=1.5.0
numpy>=1.21.0
scikit-learn>=1.2.0
fastapi>=0.100.0
uvicorn>=0.23.0
pydantic>=2.0.0
xgboost>=1.7.0 (optional)
lightgbm>=3.3.0 (optional)
```

#### Breaking Changes to Watch
- **scikit-learn 1.3+**: `OneHotEncoder(sparse_output=False)` replaces `sparse=False`
- **pydantic 2.0+**: Major API changes from v1
- **LightGBM 3.3+**: `verbose` parameter replaces `verbosity`

---

### 10. Getting Help

#### Debug Checklist
1. Run `python train_model.py` - does it complete successfully?
2. Check `best_model_*.pkl` and `preprocessing_info.pkl` exist
3. Run `python predict.py` - does example prediction work?
4. Run `python api_server.py` - does server start?
5. Test API: `curl http://localhost:8000/health`
6. Test prediction: `curl -X POST http://localhost:8000/api/predict -H "Content-Type: application/json" -d '{"LotArea": 8450, ...}'`

#### Logs to Check
- Terminal output from `train_model.py` (CV scores, best params)
- Terminal output from `api_server.py` (startup, request logs)
- Browser dev tools console (frontend errors)
- Browser dev tools network tab (API requests/responses)

#### Common Fixes Summary
| Problem | Fix |
|---------|-----|
| Model not found | Run `python train_model.py` |
| Feature mismatch | Re-run training after any changes |
| Port in use | Change port or kill process |
| Import errors | `pip install -r requirements.txt` |
| LightGBM error | Fix `verbosity` → `verbose` in train_model.py |
| Prediction wrong | Check input ranges, categorical values |
| API 400 error | Check request format matches PredictionRequest |

---

### 11. Known Limitations

1. **`YearsSinceRemod` uses 2010** - Fixed reference year from training data max. If predicting for years beyond 2010, this feature becomes less meaningful. Consider updating `reference_year` in preprocessing_info.pkl.

2. **`CondCategory` auto-binning** - Uses bins [0, 3, 5, 7, 10] with labels ['Poor', 'Fair', 'Good', 'Excellent']. If OverallCond distribution changes significantly, binning may not be optimal.

3. **No authentication/rate limiting** - API is open. Add middleware for production use.

4. **Single model deployment** - Only serves the best model from last training. For A/B testing, extend API to support multiple models.

5. **Feature drift detection** - No monitoring for input distribution shifts. Consider adding drift detection for production.

6. **No model versioning** - Each training overwrites previous artifacts. Implement versioning for production ML pipelines.