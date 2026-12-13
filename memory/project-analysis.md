---
name: project-analysis
description: Comprehensive analysis of House Price Prediction project state
metadata:
  type: project
---

## Project Overview

This is a **House Price Prediction** project using the Ames Housing dataset. It implements a complete ML workflow including data exploration, feature engineering, model training, hyperparameter tuning, and deployment via FastAPI + HTML frontend.

### Current State (as of 2026-12-13)

- **Model**: Gradient Boosting Pipeline with preprocessing (best MAE: ~$20,302 on test set)
- **Data**: 1,460 labeled rows from Ames Housing dataset (2,919 total including Kaggle test set)
- **Features**: 9 numeric + 6 categorical (15 OneHotEncoded categories = 39 total features)
- **Target**: log1p-transformed SalePrice

### Key Files

| File | Status |
|------|--------|
| `train_model.py` | ✅ Working - trains and saves model |
| `predict.py` | ✅ Working - CLI inference |
| `api_server.py` | ✅ Working - FastAPI with /api/predict |
| `predict.html` | ✅ Working - responsive frontend with dark/light mode |
| `best_model_gradient_boosting.pkl` | ✅ Generated |
| `preprocessing_info.pkl` | ✅ Generated |
| `House_Price_Prediction_Refined.ipynb` | ✅ 1,042 lines |
| `HousePricePrediction.xlsx` | ✅ Raw dataset (2,919 rows) |
| `requirements.txt` | ✅ Core deps listed |

## Architecture & Data Flow

### Training Pipeline (`train_model.py`)
1. Loads data, filters to 1,460 labeled rows
2. Feature engineering: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`, `CondCategory`, `MSSubClass`→str
3. 70/15/15 split with fixed random_state=42
4. ColumnTransformer: Median imputation + RobustScaler (numeric); Mode imputation + OneHotEncoder (categorical)
5. Evaluates 10+ models via 5-fold CV
6. GridSearchCV on top 3 models
7. Final evaluation on val/test sets
8. Saves best model + preprocessing metadata

### Inference Pipeline
Both `predict.py` and `api_server.py`:
1. Load model + preprocessing_info.pkl
2. Accept raw features (including `CondCategory` as input)
3. Compute derived features: `HouseAge`, `YearsSinceRemod`, `BsmtRatio`
4. Pass through model pipeline (preprocessing + model)
5. Apply `np.expm1()` to convert from log-space back to dollars

### Feature Definitions

**Numeric (9):** `LotArea`, `OverallCond`, `YearBuilt`, `YearRemodAdd`, `BsmtFinSF2`, `TotalBsmtSF`, `HouseAge`, `YearsSinceRemod`, `BsmtRatio`

**Categorical (7):** `MSSubClass`, `MSZoning`, `LotConfig`, `BldgType`, `Exterior1st`, `CondCategory` + target `SalePrice`

**Target:** `SalePrice` (log1p-transformed during training)

## Current Performance

| Model | Test MAE | Test RMSE | Test R² |
|-------|----------|-----------|---------|
| **Gradient Boosting** | ~$20,302 | ~$31,000 | ~0.87 |

Saved as: `best_model_gradient_boosting.pkl`

## Issues & Observations

### 1. **XGBoost/LightGBM Not Installed**
- `requirements.txt` lists them as optional
- `train_model.py` has try/except guards
- But `HAS_XGB = False` and `HAS_LGBM = False`
- Could improve performance if installed

### 2. **`YearsSinceRemod` Uses Fixed Year 2010**
- Both `train_model.py` line 75 and `api_server.py` line 68 and `predict.html` line 631 use `2010 - YearRemodAdd`
- Comment says "Max year in training data (not current year) for consistency"
- This is consistent but potentially outdated if used beyond 2010

### 3. **No Error Handling for Missing Model Files**
- `predict.py` exits with error if model not found
- Could provide better UX

### 4. **Frontend Validation Could Be Stricter**
- `predict.html` has numeric range validation
- But doesn't validate year relationships (build <= remodel) on the frontend alone
- Form validation JavaScript handles this, but API could provide better error messages

### 5. **`CondCategory` Must Be Provided at Inference**
- `CondCategory` is binned from `OverallCond` during training
- But inference requires user to provide it explicitly
- Could automatically bin it from `OverallCond` to improve UX

### 6. **Model Persistence Could Include More Metadata**
- Only saves `numeric_features`, `categorical_features`, `all_feature_names`, `target_transform`, `best_model`
- Could add feature importances, training date, CV scores

### 7. **No API Documentation/OpenAPI Beyond Basic Pydantic Models**
- FastAPI generates auto-docs at `/docs`
- But no formal OpenAPI schema or examples

### 8. **No Test Suite**
- No unit tests for `prepare_input_df()`, `prepare_features()`, or training functions
- Critical inference functions not tested

### 9. **Data Leakage Potential in `YearsSinceRemod`**
- Uses fixed `2010` max year across all predictions
- If project is used in 2025+, this derived feature becomes less meaningful
- Consider making this configurable or using current year with documentation

### 10. **Frontend Mobile Responsiveness Could Be Tested**
- CSS uses `clamp()` for responsive typography
- Form grid layout may need testing on actual mobile devices

## Plugins & Skills to Use

Based on the project analysis, here are the recommended plugins and skills:

### Trusted Plugins (minimal token consumption)

1. **code-review:code-review** - For reviewing any code changes and suggesting improvements at important level and above
2. **test-writer-fixer:test-writer-fixer** - To write tests after making improvements
3. **debugger:debugger** - For debugging any issues during implementation
4. **frontend-developer:frontend-developer** - For frontend/UI improvements to predict.html
5. **perf:perf-analyzer** - For performance analysis if needed

### Skills (will invoke via /skill)

1. **code-review:code-review** - Review code changes
2. **test-writer-fixer:test-writer-fixer** - Write tests
3. **simplify:simplify** - Code simplification suggestions

## Prioritized Improvement Plan

### P0 (Critical - Fix existing bugs, ensure stability)

1. **Add unit tests for inference functions**
   - Test `prepare_input_df()` in api_server.py
   - Test `prepare_features()` in predict.html JS
   - Test CLI prediction flow
   - **Plugin**: test-writer-fixer:test-writer-fixer

2. **Fix `CondCategory` automatic binning**
   - Modify `api_server.py` to automatically bin `OverallCond` → `CondCategory` if not provided
   - Update `predict.html` to optionally auto-compute or provide select
   - Update `train_model.py` documentation
   - **Why**: Improves UX - users don't need to know the binning scheme

3. **Add XGBoost/LightGBM support**
   - Install packages: `pip install xgboost lightgbm`
   - Verify they work with the project
   - Could potentially improve performance beyond GB's 0.87 R²
   - **Plugin**: None needed - straightforward dependency installation

### P1 (Important - Enhance functionality, improve UX)

4. **Make `YearsSinceRemod` configurable**
   - Allow current year override or use dynamic year
   - Add parameter to API with backward compatibility
   - Document the 2010 max year rationale
   - **Why**: If project is used beyond 2010, derived feature becomes less meaningful

5. **Add API OpenAPI/schematic improvements**
   - Add response examples to Pydantic models
   - Add description to all fields
   - Consider adding rate limiting middleware
   - **Plugin**: None directly, but could use general-purpose agent

6. **Improve frontend error handling**
   - Add more descriptive error messages from API
   - Add loading state improvements
   - Enhance form validation feedback
   - **Plugin**: frontend-developer:frontend-developer

### P2 (Nice-to-have - Polish and optimize)

7. **Add feature importance visualization**
   - Extract and display feature importances from best model
   - Add to API response or HTML frontend
   - **Plugin**: None directly

8. **Add model versioning metadata**
   - Include training date, scikit-learn version, etc. in preprocessing_info.pkl
   - Add to API response
   - **Why**: Helps with model lifecycle management

9. **Add CLI argument support for all features**
   - Enhance `predict.py` to accept all 15 features via CLI args
   - **Why**: More flexible than interactive input
   - **Plugin**: None

10. **Document known limitations and edge cases**
    - Add README sections for common issues
    - Document the `YearsSinceRemod` 2010 constraint
    - Document `CondCategory` requirement
    - **Plugin**: documentation-generator:documentation-generator

## Success Metrics

- [ ] Unit tests pass for all inference code paths
- [ ] `CondCategory` can be auto-binned from `OverallCond` without errors
- [ ] XGBoost/LightGBM optionally installable and evaluable
- [ ] API responds correctly with and without explicit `CondCategory`
- [ ] Frontend works on mobile and desktop
- [ ] No regressions in existing model performance ($20,302 MAE)

---