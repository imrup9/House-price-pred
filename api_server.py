"""
FastAPI server for House Price Prediction model.
Serves the HTML frontend and provides /api/predict endpoint.
"""
import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Optional
import uvicorn
import os
from typing import Any

# Load preprocessing info first to get model path
PREPROCESSING_PATH = "preprocessing_info.pkl"

# Global variables for model and preprocessing info
model = None
preprocessing_info = {}
numeric_features = []
categorical_features = []
all_feature_names = []


def load_model_and_preprocessing():
    """Load model and preprocessing info with proper error handling."""
    global model, preprocessing_info, numeric_features, categorical_features, all_feature_names

    if not os.path.exists(PREPROCESSING_PATH):
        raise FileNotFoundError(
            f"Preprocessing info not found at {PREPROCESSING_PATH}. "
            f"Run 'python train_model.py' first to train the model."
        )

    preprocessing_info = joblib.load(PREPROCESSING_PATH)

    # Get best model name from preprocessing info
    best_model_name = preprocessing_info.get('best_model', 'Gradient Boosting')
    model_filename = f"best_model_{best_model_name.replace(' ', '_').lower()}.pkl"

    if not os.path.exists(model_filename):
        # Fallback: try to find any best_model_*.pkl file
        model_files = [f for f in os.listdir('.') if f.startswith('best_model_') and f.endswith('.pkl')]
        if model_files:
            model_filename = model_files[0]
        else:
            raise FileNotFoundError(
                f"Model file not found: {model_filename}. "
                f"Run 'python train_model.py' first to train the model."
            )

    model = joblib.load(model_filename)

    numeric_features = preprocessing_info['numeric_features']
    categorical_features = preprocessing_info['categorical_features']
    all_feature_names = preprocessing_info['all_feature_names']

    print(f"Loaded model: {model_filename}")
    print(f"Best model: {best_model_name}")
    print(f"Reference year: {preprocessing_info.get('reference_year', 2010)}")


# Load on startup
load_model_and_preprocessing()

app = FastAPI(
    title="Ames House Price Predictor",
    description="Gradient Boosting model for predicting house prices",
    version="1.0.0"
)

# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Any, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response

# Serve static files
app.mount("/static", StaticFiles(directory="."), name="static")


class PredictionRequest(BaseModel):
    """Input features for prediction."""
    # Numeric features
    LotArea: float = Field(..., ge=1300, le=215245, description="Lot size in square feet")
    OverallCond: int = Field(..., ge=1, le=10, description="Overall condition rating (1-10)")
    YearBuilt: int = Field(..., ge=1872, le=2010, description="Original construction year")
    YearRemodAdd: int = Field(..., ge=1950, le=2010, description="Remodel year (same as YearBuilt if never remodeled)")
    BsmtFinSF2: float = Field(..., ge=0, le=1474, description="Type 2 finished basement square feet")
    TotalBsmtSF: float = Field(..., ge=0, le=6110, description="Total basement square feet")

    # Categorical features
    MSSubClass: str = Field(..., description="Building class")
    MSZoning: str = Field(..., description="Zoning classification")
    LotConfig: str = Field(..., description="Lot configuration")
    BldgType: str = Field(..., description="Building type")
    Exterior1st: str = Field(..., description="Exterior covering on house")

    # Optional: CondCategory is auto-computed from OverallCond if not provided
    CondCategory: Optional[str] = Field(None, description="Overall condition category (auto-computed from OverallCond if not provided)")

    # Optional: Reference year for YearsSinceRemod calculation (default from training data)
    reference_year: Optional[int] = Field(None, description="Reference year for YearsSinceRemod calculation (default: max year from training data)")


class PredictionResponse(BaseModel):
    """Prediction result."""
    predicted_price: float
    predicted_price_formatted: str
    model: str
    confidence_r2: float


def compute_cond_category(overall_cond: int, bins=None, labels=None) -> str:
    """Compute CondCategory from OverallCond using training bins."""
    if bins is None:
        bins = preprocessing_info.get('cond_bins', [0, 3, 5, 7, 10])
    if labels is None:
        labels = preprocessing_info.get('cond_labels', ['Poor', 'Fair', 'Good', 'Excellent'])

    # Use pandas cut for consistent binning
    cat = pd.cut([overall_cond], bins=bins, labels=labels, right=False)
    return str(cat[0]) if not pd.isna(cat[0]) else labels[-1]


def prepare_input_df(data: PredictionRequest) -> pd.DataFrame:
    """Convert request to DataFrame matching training format."""
    # Get reference year (from request, preprocessing info, or default 2010)
    reference_year = data.reference_year or preprocessing_info.get('reference_year', 2010)

    # Auto-compute CondCategory from OverallCond if not provided
    cond_category = data.CondCategory
    if cond_category is None:
        cond_category = compute_cond_category(data.OverallCond)

    # Custom validation: YearRemodAdd cannot be before YearBuilt
    if data.YearRemodAdd < data.YearBuilt:
        raise ValueError("Remodel year cannot be before build year")

    # Compute derived features
    house_age = max(0, data.YearRemodAdd - data.YearBuilt)
    years_since_remod = reference_year - data.YearRemodAdd
    bsmt_ratio = data.TotalBsmtSF / data.LotArea if data.LotArea > 0 else 0

    # Create row with all features in correct order
    row = {
        'LotArea': data.LotArea,
        'OverallCond': data.OverallCond,
        'YearBuilt': data.YearBuilt,
        'YearRemodAdd': data.YearRemodAdd,
        'BsmtFinSF2': data.BsmtFinSF2,
        'TotalBsmtSF': data.TotalBsmtSF,
        'HouseAge': house_age,
        'YearsSinceRemod': years_since_remod,
        'BsmtRatio': bsmt_ratio,
        'MSSubClass': data.MSSubClass,
        'MSZoning': data.MSZoning,
        'LotConfig': data.LotConfig,
        'BldgType': data.BldgType,
        'Exterior1st': data.Exterior1st,
        'CondCategory': cond_category
    }

    df = pd.DataFrame([row])

    # Ensure column order matches training
    df = df[numeric_features + categorical_features]

    return df


@app.get("/")
async def root():
    """Serve the HTML frontend."""
    return FileResponse("predict.html")


@app.get("/health")
async def health():
    """Health check endpoint."""
    best_model = preprocessing_info.get('best_model', 'Gradient Boosting')
    return {"status": "healthy", "model": best_model}


@app.get("/api/model-info")
async def model_info():
    """Return model metadata for the frontend."""
    best_model = preprocessing_info.get('best_model', 'Gradient Boosting')
    return {
        "model_name": best_model,
        "reference_year": preprocessing_info.get('reference_year', 2010),
        "test_r2": preprocessing_info.get('test_r2', 0.8683),
        "test_mae": preprocessing_info.get('test_mae', 20302),
        "numeric_features": preprocessing_info.get('numeric_features', []),
        "categorical_features": preprocessing_info.get('categorical_features', []),
        "cond_bins": preprocessing_info.get('cond_bins', [0, 3, 5, 7, 10]),
        "cond_labels": preprocessing_info.get('cond_labels', ['Poor', 'Fair', 'Good', 'Excellent'])
    }


@app.post("/api/predict", response_model=PredictionResponse)
async def predict(request: PredictionRequest):
    """Make a price prediction."""
    try:
        # Prepare input
        X = prepare_input_df(request)

        # Predict (model pipeline handles preprocessing)
        pred_log = model.predict(X)[0]
        pred_price = np.expm1(pred_log)

        # Get confidence R² from preprocessing info
        confidence_r2 = preprocessing_info.get('test_r2', 0.8683)
        best_model = preprocessing_info.get('best_model', 'Gradient Boosting')

        return PredictionResponse(
            predicted_price=float(pred_price),
            predicted_price_formatted=f"${pred_price:,.0f}",
            model=best_model,
            confidence_r2=float(confidence_r2)
        )
    except HTTPException:
        raise
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(ve)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during prediction")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)