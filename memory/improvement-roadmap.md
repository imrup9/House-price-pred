---
name: improvement-roadmap
description: Comprehensive improvement roadmap for House Price Prediction project
metadata:
  type: project
---

# House Price Prediction Project - Improvement Roadmap

## Executive Summary
This roadmap outlines priority improvements across the House Price Prediction project, covering UI/UX, backend reliability, security, testing, and documentation. The project has a solid ML foundation but needs polish in user experience and robustness.

---

## Phase 1: Critical UI/UX Fixes (Immediate Impact)

### [BUG] Auto-format Number Input Commas
- **File**: `predict.html` lines 887-909
- **Status**: Already fixed — code correctly removes commas first, then formats
- **Verification**: The blur handler now:
  1. Trims whitespace
  2. Removes existing commas with `.replace(/,/g, '')`
  3. Parses the raw number
  4. Formats with `toLocaleString('en-US')`
- **Focus handler**: Continues to strip commas for clean API submission
- **Test scenarios covered**:
  - Typed "8450" → "8,450" ✓
  - Pasted "8,450" → "8,450" ✓ (was broken before fix)
  - Pasted "8450" → "8,450" ✓
  - Focus strips commas regardless of input format ✓

### [BUG] No Loading State During Prediction
- **File**: `predict.html` lines 850-864
- **Issue**: Predict button disables but no spinner shows; user sees frozen UI
- **Fix**: Display spinner during API call, hide after completion/failure
- **Implementation**: 
  - Show `.btn__spinner` (display: block) when request starts
  - Hide spinner in `.finally()` block
  - Keep `.btn__text` hidden during loading
- **Related CSS**: Already defined (lines 273-286), just needs JS integration

### [FEATURE] Enhanced Form Validation Feedback
- **File**: `predict.html` lines 737-770
- **Issue**: Validation errors disappear on form reset but no inline field highlighting persistence
- **Fix**: Improve error messages and ensure they restore correctly on reset
- **Additional**: Add help text restoration on error clear

---

## Phase 2: Backend Reliability & Consistency

### [BUG] Reference Year Synchronization Between Frontend and Backend
- **Files**: `predict.html` (line 629), `api_server.py` (line 125), `/api/model-info` endpoint (line 177)
- **Issue**: Frontend initializes `REFERENCE_YEAR = 2010` hardcoded; fetches from `/api/model-info` on load. Race condition possible if API call hasn't completed before user interaction.
- **Root Cause**: `fetchModelInfo()` is called on page load (line 875) but is async — user could interact before data arrives
- **Fix**: 
  1. Show loading indicator while fetching model info
  2. Display reference year in UI once fetched
  3. Fall back gracefully to 2010 if fetch fails
- **Verification**: Test that YearsSinceRemod calculation uses correct reference year from API

### [IMPROVE] API Error Handling & Validation
- **File**: `api_server.py` lines 193-215
- **Issue**: Generic 400 errors with `str(e)` — doesn't distinguish validation vs. model errors
- **Fix**: Add specific error handling for validation errors vs. prediction errors
- **Add**: Detailed error messages for missing fields, out-of-range values

### [IMPROVE] Security Headers Middleware
- **File**: `api_server.py` lines 68-75
- **Issue**: No security headers set; static file serving could expose sensitive files
- **Fix**: Add middleware for:
  - X-Content-Type-Options: nosniff
  - X-Frame-Options: DENY
  - Referrer-Policy: strict-origin-when-cross-origin
- **Note**: Static file mount at line 75 serves all `.` directory files — verify no `.pkl` or sensitive files accessible

### [FEATURE] Rate Limiting on Prediction Endpoint
- **File**: `api_server.py`
- **Issue**: No rate limiting; open to abuse
- **Fix**: Add slowapi or custom rate limiting to `/api/predict`
- **Priority**: Medium (production concern)

---

## Phase 3: Testing & Quality Assurance

### [MISSING] Unit Tests
- **Files**: Create `tests/` directory with pytest tests
- **Test Categories**:
  1. **Feature engineering tests**:
     - `compute_cond_category()` with boundary values (0, 3, 5, 7, 10, 11+)
     - `prepare_input()` derived feature computation
     - `prepare_input_df()` DataFrame column ordering
  2. **API endpoint tests**:
     - `/api/model-info` returns correct metadata
     - `/api/predict` valid request returns prediction
     - `/api/predict` invalid request returns proper error
     - Missing required fields validation
     - Out-of-range numeric values
  3. **Integration tests**:
     - End-to-end flow: form submit → API → display result
     - Reference year consistency across frontend/backend
     - CondCategory auto-computation consistency

- **Test Data**: Use sample inputs from `predict.py` example and edge cases

### [IMPROVE] Code Quality
- **Type hints**: Add return types to all public functions
- **Docstrings**: Expand docstrings following NumPy docstring format
- **Linting**: Add `.flake8` or `.pylint` config
- **Imports**: Organize alphabetically, remove unused imports

---

## Phase 4: Documentation & Deployment

### [UPDATE] Comprehensive README
- **File**: `README.md`
- **Current state**: Good coverage but missing deployment steps
- **Add**: 
  - Dockerfile for containerized deployment
  - Production startup commands with `--workers` flag
  - Environment variable configuration
  - Health check endpoint description

### [ADD] API Documentation
- **File**: `API_DOCUMENTATION.md` (create if missing)
- **Include**:
  - All endpoint methods and parameters
  - Response schemas
  - Error code table
  - Example curl commands
  - Authentication (if added)

### [ADD] Testing Guide
- **File**: `TESTING_GUIDE.md`
- **Cover**:
  - How to run unit tests
  - Manual testing steps
  - How to verify reference year consistency
  - Browser testing across devices

---

## Phase 5: Optional Enhancements

### [FEATURE] Multiple Model Support
- **Files**: `train_model.py`, `api_server.py`, `predict.html`
- **Current**: Only Gradient Boosting saved/persisted
- **Enhance**: 
  - Allow user to select model at inference time
  - Save multiple model files with metadata
  - Add model selector to frontend

### [FEATURE] Interactive Data Exploration
- **File**: `predict.html`
- **Add**: 
  - Sample data loader
  - Feature distribution visualizations
  - Model comparison tool

### [IMPROVE] Accessibility Enhancements
- **File**: `predict.html`
- **Add**:
  - `aria-describedby` on form fields
  - `role="alertdialog"` for prediction errors
  - Skip link at top of page
  - All interactive elements reachable via Tab

### [FEATURE] Prediction History
- **Files**: `api_server.py` (persistent storage), `predict.html`
- **Store**: Last N predictions in memory or lightweight DB
- **Display**: History section in frontend

---

## Success Criteria

### Phase 1 (This Session)
- ✅ Auto-format commas working for all input scenarios
- ✅ Loading spinner visible during API calls
- ✅ Reference year fetched and displayed from API

### Phase 2 (Next Sprint)
- ✅ API error handling improved
- ✅ Security headers added
- ✅ Unit test suite created (minimum 20 tests)

### Phase 3 (Release Candidate)
- ✅ Comprehensive documentation
- ✅ Accessibility audit passing
- ✅ Performance benchmarks documented
- ✅ Deployment scripts verified

---

## Files Modified Tracker

| File | Phase | Change Type |
|------|-------|-------------|
| `predict.html` | 1 | Auto-format fix, loading spinner, validation improvements |
| `api_server.py` | 2 | Error handling, security headers, reference year sync |
| `tests/` | 3 | New pytest test suite (20+ tests) |
| `README.md` | 4 | Deployment docs, Docker, environment vars |
| `API_DOCUMENTATION.md` | 4 | New file: API reference |
| `TESTING_GUIDE.md` | 4 | New file: testing procedures |
