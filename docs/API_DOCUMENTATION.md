# API Documentation

## House Price Prediction API

**Base URL**: `http://localhost:8000`  
**Content-Type**: `application/json`  
**Version**: 1.0.0

---

## Endpoints

### 1. Health Check

```
GET /health
```

**Response** (200 OK):
```json
{
  "status": "healthy",
  "model": "Gradient Boosting"
}
```

**Purpose**: Verify the API server is running and model is loaded.

---

### 2. Prediction

```
POST /api/predict
```

**Request Body** (`PredictionRequest`):

| Field | Type | Required | Description | Constraints |
|-------|------|----------|-------------|-------------|
| `LotArea` | float | Yes | Lot size in square feet | 1300 - 215,245 |
| `OverallCond` | integer | Yes | Overall condition rating | 1 - 10 |
| `YearBuilt` | integer | Yes | Original construction year | 1872 - 2010 |
| `YearRemodAdd` | integer | Yes | Remodel year (same as YearBuilt if never remodeled) | 1950 - 2010 |
| `BsmtFinSF2` | float | Yes | Type 2 finished basement square feet | 0 - 1,474 |
| `TotalBsmtSF` | float | Yes | Total basement square feet | 0 - 6,110 |
| `MSSubClass` | string | Yes | Building class | See [Categorical Values](#categorical-values) |
| `MSZoning` | string | Yes | Zoning classification | See [Categorical Values](#categorical-values) |
| `LotConfig` | string | Yes | Lot configuration | See [Categorical Values](#categorical-values) |
| `BldgType` | string | Yes | Building type | See [Categorical Values](#categorical-values) |
| `Exterior1st` | string | Yes | Exterior covering on house | See [Categorical Values](#categorical-values) |
| `CondCategory` | string | No* | Overall condition category | See [Categorical Values](#categorical-values) |

> *CondCategory is auto-computed from OverallCond if not provided.

**Request Example**:
```json
{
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
  "Exterior1st": "VinylSd",
  "CondCategory": "Good"
}
```

**Response** (200 OK) - `PredictionResponse`:

| Field | Type | Description |
|-------|------|-------------|
| `predicted_price` | float | Predicted house price in USD |
| `predicted_price_formatted` | string | Formatted price (e.g., "$201,440") |
| `model` | string | Model name used for prediction |
| `confidence_r2` | float | Model R² score on test set |

**Response Example**:
```json
{
  "predicted_price": 201440.40,
  "predicted_price_formatted": "$201,440",
  "model": "Gradient Boosting",
  "confidence_r2": 0.8683
}
```

**Error Responses**:

| Status | Code | Description |
|--------|------|-------------|
| 400 | VALIDATION_ERROR | Invalid input values or missing required fields |
| 400 | PREDICTION_ERROR | Internal prediction failure |
| 500 | INTERNAL_ERROR | Server error (model not loaded, etc.) |

**Error Example**:
```json
{
  "detail": "Remodel year cannot be before build year"
}
```

---

### 3. Frontend

```
GET /
```

**Response**: Serves `predict.html` - Interactive prediction web interface.

---

### 4. Static Files

```
GET /static/{path}
```

Serves static assets from the project root directory.

---

## Categorical Values

### MSSubClass (Building Class)
| Value | Description |
|-------|-------------|
| `20` | 1-Story 1946 & Newer |
| `30` | 1-Story 1945 & Older |
| `40` | 1-Story w/ Finished Attic |
| `45` | 1½-Story Unfinished |
| `50` | 1½-Story Finished |
| `60` | 2-Story 1946 & Newer |
| `70` | 2-Story 1945 & Older |
| `75` | 2½-Story All Ages |
| `80` | Split/Multi-Level |
| `85` | Split Foyer |
| `90` | Duplex All Styles |
| `120` | 1-Story PUD 1946 & Newer |
| `160` | 1-Story PUD 1945 & Older |
| `180` | 2-Story PUD 1946 & Newer |
| `190` | 2-Story PUD 1945 & Older |

### MSZoning (Zoning Classification)
| Value | Description |
|-------|-------------|
| `RL` | Residential Low Density |
| `RM` | Residential Medium Density |
| `RH` | Residential High Density |
| `FV` | Floating Village Residential |
| `C (all)` | Commercial |

### LotConfig (Lot Configuration)
| Value | Description |
|-------|-------------|
| `Inside` | Inside Lot |
| `Corner` | Corner Lot |
| `CulDSac` | Cul-de-sac |
| `FR2` | Frontage on 2 Sides |
| `FR3` | Frontage on 3 Sides |

### BldgType (Building Type)
| Value | Description |
|-------|-------------|
| `1Fam` | Single Family Detached |
| `2fmCon` | Two Family Conversion |
| `Duplex` | Duplex |
| `Twnhs` | Townhouse End Unit |
| `TwnhsE` | Townhouse Inside Unit |

### Exterior1st (Exterior Material)
| Value | Description |
|-------|-------------|
| `VinylSd` | Vinyl Siding |
| `MetalSd` | Metal Siding |
| `Wd Sdng` | Wood Siding |
| `HdBoard` | Hard Board |
| `BrkFace` | Brick Face |
| `WdShing` | Wood Shingles |
| `CemntBd` | Cement Board |
| `Plywood` | Plywood |
| `AsbShng` | Asbestos Shingles |
| `AsphShn` | Asphalt Shingles |
| `Stucco` | Stucco |
| `BrkComm` | Brick Common |
| `Stone` | Stone |
| `CBlock` | Cinder Block |

### CondCategory (Condition Category)
| Value | OverallCond Range |
|-------|-------------------|
| `Poor` | 1 - 3 |
| `Fair` | 4 - 5 |
| `Good` | 6 - 7 |
| `Excellent` | 8 - 10 |

---

## Data Pipeline

### Feature Engineering (Applied Automatically)

The API computes derived features before prediction:

| Derived Feature | Formula |
|-----------------|---------|
| `HouseAge` | `max(0, YearRemodAdd - YearBuilt)` |
| `YearsSinceRemod` | `2010 - YearRemodAdd` (configurable) |
| `BsmtRatio` | `TotalBsmtSF / LotArea` (0 if LotArea = 0) |

### Preprocessing Pipeline

1. **Numeric Features** (9): Median imputation → RobustScaler
2. **Categorical Features** (6): Mode imputation → OneHotEncoder(handle_unknown='ignore')

### Target Transformation

- Training: `log1p(SalePrice)` 
- Prediction: `np.expm1(model_output)`

---

## Model Information

| Metric | Value |
|--------|-------|
| Algorithm | Gradient Boosting Regressor |
| Training Samples | 1,022 (70% of 1,460) |
| Validation Samples | 219 (15%) |
| Test Samples | 219 (15%) |
| Test MAE | ~$20,302 |
| Test RMSE | ~$31,000 |
| Test R² | ~0.87 |
| Features | 9 numeric + 6 categorical → 39 after OneHot |

---

## Usage Examples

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

---

## Running the API Server

### Development
```bash
python api_server.py
# Or with auto-reload:
uvicorn api_server:app --host 0.0.0.0 --port 8000 --reload
```

### Production
```bash
uvicorn api_server:app --host 0.0.0.0 --port 8000 --workers 4
```

### Docker (Optional)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Error Handling

The API returns structured errors:

| HTTP Status | Error Type | When |
|-------------|------------|------|
| 400 | Validation Error | Pydantic validation failed (range, type, missing) |
| 400 | Prediction Error | Feature engineering or model inference failed |
| 500 | Internal Server Error | Model not loaded, file missing, unexpected error |

All errors follow format:
```json
{
  "detail": "Human-readable error message"
}
```

---

## Rate Limiting & Security

**Current**: No rate limiting implemented.

**Recommended for Production**:
- Add `slowapi` for rate limiting
- Add authentication (API keys, OAuth)
- Add CORS middleware for specific origins
- Add request validation middleware
- Use HTTPS in production

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-12-13 | Initial release with Gradient Boosting model |