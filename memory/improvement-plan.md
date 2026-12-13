---
name: improvement-plan
description: Prioritized improvement plan for House Price Prediction project
metadata:
  type: project
---

## Prioritized Improvement Plan

### P0 (Critical - Fix existing bugs, ensure stability)

#### 1. Add Unit Tests for Inference Functions
**Files**: `predict.py`, `api_server.py`, `predict.html`  
**Status**: Not implemented  
**Why**: Critical inference functions have no test coverage, risking regressions when making changes.  
**How**: Write tests using pytest that cover:
- `prepare_input_df()` with valid and invalid inputs
- Missing feature handling
- Derived feature computation
- API endpoint flow
**Plugin**: `test-writer-fixer:test-writer-fixer`

#### 2. Fix `CondCategory` Automatic Binning
**Files**: `api_server.py`, `predict.html`, `train_model.py`  
**Current issue**: Users must manually provide `CondCategory`, but it's derived from `OverallCond` during training.  
**Solution**:
- Modify `api_server.py` `prepare_input_df()` to auto-bin `OverallCond` → `CondCategory` if not provided
- Update `predict.html` to either auto-compute or make CondCategory optional with auto-binning
- Update documentation in `train_model.py`
**Why**: Improves UX significantly - users don't need to know the binning scheme (0-3=Poor, 4-5=Fair, 6-7=Good, 8-10=Excellent)
**How**: 
```python
# In api_server.py prepare_input_df()
if not data.CondCategory and data.OverallCond:
    bins = [0, 3, 5, 7, 10]
    labels = ['Poor', 'Fair', 'Good', 'Excellent']
    data.CondCategory = pd.cut(data.OverallCond, bins=bins, labels=labels, right=False).astype(str)
```

#### 3. Add XGBoost/LightGBM Support
**Files**: `requirements.txt`, `train_model.py`  
**Current issue**: Packages not installed, project only uses Gradient Boosting.  
**Solution**: 
- `pip install xgboost lightgbm`
- Verify they import successfully
- They'll be auto-added to models dict in `train_model.py` if available
**Why**: Could potentially improve performance beyond GB's 0.87 R² score.  
**How**: Simple dependency installation, then re-run `python train_model.py`

### P1 (Important - Enhance functionality, improve UX)

#### 4. Make `YearsSinceRemod` Configurable
**Files**: `api_server.py`, `predict.py`, `predict.html`, `train_model.py`  
**Current issue**: Fixed year 2010 used everywhere. If project used beyond 2010, derived feature becomes less meaningful.  
**Solution**:
- Add optional `reference_year` parameter to API with default 2010 for backward compatibility
- Update `predict.html` to allow year override
- Document the 2010 max year rationale in CLAUDE.md
- Add `reference_year` to preprocessing_info.pkl metadata
**Why**: Ensures longevity of the project if used in different timeframes.  
**How**: Add `reference_year: int = Field(2010, ...)` to API, use it in derived feature computation.

#### 5. Improve Frontend Error Handling & UX
**Files**: `predict.html`  
**Current issue**: Form validation works but could be more descriptive; error messages from API could be better displayed.  
**Solution**:
- Add more descriptive error messages from API responses
- Improve loading state visuals
- Add inline validation on blur
- Enhance form reset to clear all states properly
**Plugin**: `frontend-developer:frontend-developer`

#### 6. Add API Response Model Improvements
**Files**: `api_server.py`  
**Current issue**: `PredictionResponse` has fixed `confidence_r2=0.8683` hardcoded.  
**Solution**: 
- Compute actual R² from the model's performance or pass it from training metadata
- Add model version/info to response
- **Why**: More accurate representation of model confidence
**How**: Load R² from preprocessing_info or compute from validation set

### P2 (Nice-to-have - Polish and optimize)

#### 7. Add Feature Importance Visualization
**Files**: `api_server.py`, `predict.html`  
**Current issue**: Feature importances not exposed or visualized.  
**Solution**:
- Extract feature importances from the trained pipeline
- Add endpoint `/api/feature-importances` or include in prediction response
- Add chart to HTML frontend
**Why**: Helps users understand what drives predictions.

#### 8. Add Model Versioning Metadata
**Files**: `train_model.py`, `preprocessing_info.pkl`  
**Current issue**: No version info in saved artifacts.  
**Solution**:
- Add `training_date`, `scikit_learn_version`, `python_version` to preprocessing_info
- Include in API responses
**Why**: Model lifecycle management, reproducibility.

#### 9. Enhance `predict.py` CLI Arguments
**Files**: `predict.py`  
**Current issue**: Only accepts a subset of features via CLI; must edit code for full feature control.  
**Solution**: 
- Enhance to accept all 15 features via `key=value` args
- Add type validation
- Add `--help` flag showing available features
**Why**: More flexible for command-line users.

#### 10. Document Known Limitations & Edge Cases
**Files**: `README.md`, `CLAUDE.md`  
**Current issue**: No centralized documentation of caveats.  
**Solution**:
- Add sections for: `YearsSinceRemod` 2010 constraint, `CondCategory` auto-binning, XGBoost/LightGBM optional, common errors and solutions
- Update `Common Issues` table in CLAUDE.md
**Why**: Helps users troubleshoot without asking.

---