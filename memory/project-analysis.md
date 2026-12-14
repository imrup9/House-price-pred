---
name: project-analysis
description: Comprehensive analysis of House Price Prediction project architecture, quality, and improvement opportunities
metadata:
  type: project
---

# House Price Prediction Project - Technical Analysis

## Project Overview
A comprehensive ML pipeline for house price prediction using the Ames Housing dataset, implemented with:
- **Training**: `train_model.py` - evaluates 10+ models with CV and hyperparameter tuning
- **CLI Inference**: `predict.py` - command-line predictions
- **API Server**: `api_server.py` - FastAPI with `/api/predict` endpoint
- **Frontend**: `predict.html` - responsive dark/light mode UI

## Architecture Assessment

### Strengths
1. **Clean separation of concerns** - training, CLI, and API are well-isolated
2. **Robust preprocessing** - RobustScaler for outlier resistance, OneHotEncoder with `handle_unknown='ignore'`
3. **Log-transform target** - Proper handling of right-skewed SalePrice distribution
4. **Derived features** - HouseAge, YearsSinceRemod, BsmtRatio computed consistently across all pipelines
5. **Proper train/val/test split** - 70/15/15 with fixed random_state=42
6. **Comprehensive documentation** - CLAUDE.md, README.md, API docs, troubleshooting

### Weaknesses
1. **Single model deployment** - Only Gradient Boosting is saved/persisted; XGBoost/LightGBM are conditionally compiled but not the default
2. **Inconsistent reference year handling** - Frontend hardcodes `REFERENCE_YEAR = 2010` while API fetches it dynamically; need synchronization
3. **UI auto-format bug** - Number input commas not handled properly for pasted values (already partially fixed)
4. **Limited error handling** - API returns generic 400 errors without detailed validation feedback
5. **No loading state** - Frontend shows no visual feedback during API calls

## Code Quality & Dependencies

### Dependencies Status
- **Core**: pandas, numpy, scipy, scikit-learn - all recent versions ✓
- **Optional**: xgboost, lightgbm - marked optional but project defaults to GB
- **Web**: fastapi, uvicorn, pydantic - all current ✓
- **Excel**: openpyxl - required for data loading ✓

### Dependency Concerns
1. **XGBoost/LightGBM not installed** - Project imports them conditionally but they're not in core requirements
2. **No lockfile** - No `requirements-lock.txt` or `pipfile.lock` for reproducible environments
3. **Python version not pinned** - README says Python 3.8+ but no explicit requirement

## Bugs & Functional Issues

### [BUG] Auto-format commas in number inputs
- **Severity**: Medium
- **File**: `predict.html` lines 887-909
- **Root cause**: Original logic checked `!input.value.includes(',')` which skipped formatting for pasted values with commas
- **Impact**: Users pasting "8,450" get no auto-formatting; focus handler strips commas but blur doesn't format
- **Fix**: Already partially addressed - remove commas first, then format

### [BUG] Inconsistent reference year between frontend and backend
- **Severity**: Medium  
- **Files**: `predict.html` (line 629: `let REFERENCE_YEAR = 2010`), `api_server.py` (fetches from preprocessing_info)
- **Root cause**: Frontend initializes REFERENCE_YEAR to 2010 hardcoded; fetches from API on load but may race
- **Impact**: YearsSinceRemod calculation could be wrong if API returns different reference year
- **Fix**: Ensure frontend always uses value from `/api/model-info` endpoint

### [FEATURE] No loading state during API calls
- **Severity**: Low
- **File**: `predict.html` lines 851-864
- **Root cause**: predictBtn disabled but no spinner shown during request
- **Impact**: User experience - user thinks app is frozen
- **Fix**: Add spinner display during prediction

## UI/UX Evaluation

### Strengths
1. **Modern dark/light theme support** with `prefers-color-scheme` media query
2. **Responsive grid layout** using `grid-template-columns: repeat(auto-fit, minmax(160px, 1fr))`
3. **Accessible focus styles** with `var(--focus)` outline
4. **Clear visual hierarchy** with section labels and help text
5. **Good color contrast** in both dark and light modes

### Areas for Improvement
1. **Missing aria-live regions** for dynamic content
2. **No skip navigation** link for screen readers
3. **Field help text could be more descriptive** for non-technical users
4. **Form layout** could use better alignment for label-input pairs
5. **Result section** appears abruptly; could use better transition

### Accessibility Review
- ✅ Focus-visible styles present
- ✅ Color scheme supports dark/light mode
- ⚠️ No `aria-label` on form fields (labels present but could be improved)
- ⚠️ Result region has `aria-live="polite"` but no `role="status"` (actually present on line 565)
- ⚠️ Reduced motion media query respected

## Performance Analysis

### Backend Performance
1. **Training time** - 10+ models with 5-fold CV + GridSearch can be slow; `n_jobs=-1` uses all cores
2. **Prediction latency** - Single model inference should be <100ms
3. **Memory usage** - Model + preprocessing info loaded at startup

### Frontend Performance
1. **Initial load** - predict.html is ~60KB (styles + script), reasonable
2. **No code splitting** - all JS bundled in single file
3. **No image optimization** - no images in current project
4. **Font loading** - Google Fonts (Space Grotesk, DM Sans) added on every visit

### Performance Bottlenecks
1. **Training**: GridSearchCV with large parameter grids could take minutes
2. **API**: Model prediction is fast, but preprocessing adds overhead
3. **Frontend**: No lazy loading; all event listeners attached on page load

## Security Review

### Potential Vulnerabilities
1. **No input sanitization beyond Pydantic** - `PredictionRequest` has Field constraints (ge/le) which is good
2. **No rate limiting** - FastAPI endpoint open to abuse
3. **No authentication** - API endpoint publicly accessible
4. **File exposure** - `app.mount("/static", StaticFiles(directory="."))` serves all files including potentially sensitive ones
5. **No Helmet equivalent** - FastAPI doesn't set security headers by default

### Security Recommendations
1. Add rate limiting to `/api/predict`
2. Consider adding API key authentication for production use
3. Review static file serving - ensure no `.pkl` or `.env` files accessible
4. Add security headers via middleware

## Testing & Documentation

### Testing Coverage
- **No unit tests** visible in repository
- **No integration tests** for API endpoints
- **Manual testing** only: `python train_model.py && python predict.py && python api_server.py`

### Documentation Status
- ✅ CLAUDE.md - project development guidelines
- ✅ README.md - comprehensive user documentation
- ✅ API_DOCUMENTATION.md - likely exists (referenced in README)
- ✅ PROJECT_DOCUMENTATION.md - likely exists
- ✅ TROUBLESHOOTING.md - likely exists
- ⚠️ No test files or test coverage reports

### Testing Recommendations
1. Add pytest unit tests for `compute_cond_category`, `prepare_input`, `prepare_features`
2. Add API tests using TestClient for `/api/predict` and `/api/model-info`
3. Add regression tests for derived feature computation
4. Add tests for edge cases (boundary values, missing fields)
