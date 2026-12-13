#!/usr/bin/env python3
"""
House Price Prediction - Inference Script
Use this script to make predictions with the saved model.
"""

import pandas as pd
import numpy as np
import joblib
import sys
import os


def load_model(model_path):
    """Load the trained model."""
    if not os.path.exists(model_path):
        print(f"Error: Model file not found: {model_path}")
        sys.exit(1)
    return joblib.load(model_path)


def load_preprocessing_info(info_path):
    """Load preprocessing information."""
    if not os.path.exists(info_path):
        print(f"Error: Preprocessing info not found: {info_path}")
        sys.exit(1)
    return joblib.load(info_path)


def compute_cond_category(overall_cond: int, bins=None, labels=None) -> str:
    """Compute CondCategory from OverallCond using training bins."""
    if bins is None:
        bins = [0, 3, 5, 7, 10]
    if labels is None:
        labels = ['Poor', 'Fair', 'Good', 'Excellent']

    # Manual binning to match pd.cut with right=False
    for i in range(len(bins) - 1):
        if bins[i] <= overall_cond < bins[i + 1]:
            return labels[i]
    # Handle edge case: overall_cond == 10 (falls in last bin with right=False)
    if overall_cond >= bins[-1]:
        return labels[-1]
    return labels[0]


def prepare_input(data_dict, expected_columns, reference_year=2010):
    """
    Prepare input data for prediction.
    Computes derived features: HouseAge, YearsSinceRemod, BsmtRatio, CondCategory
    Ensures all expected columns are present and in correct order.
    """
    # Start with a copy of input data
    input_data = dict(data_dict)

    # Compute derived features
    # HouseAge = YearRemodAdd - YearBuilt (clipped at 0)
    if 'YearRemodAdd' in input_data and 'YearBuilt' in input_data:
        year_remod = int(input_data['YearRemodAdd'])
        year_built = int(input_data['YearBuilt'])
        input_data['HouseAge'] = max(0, year_remod - year_built)

    # YearsSinceRemod = reference_year - YearRemodAdd
    if 'YearRemodAdd' in input_data:
        year_remod = int(input_data['YearRemodAdd'])
        input_data['YearsSinceRemod'] = reference_year - year_remod

    # BsmtRatio = TotalBsmtSF / LotArea
    if 'TotalBsmtSF' in input_data and 'LotArea' in input_data:
        lot_area = float(input_data['LotArea'])
        total_bsmt = float(input_data['TotalBsmtSF'])
        input_data['BsmtRatio'] = total_bsmt / lot_area if lot_area > 0 else 0

    # CondCategory from OverallCond (if not provided)
    if 'CondCategory' not in input_data and 'OverallCond' in input_data:
        overall_cond = int(input_data['OverallCond'])
        input_data['CondCategory'] = compute_cond_category(overall_cond)

    # Ensure MSSubClass is string
    if 'MSSubClass' in input_data:
        input_data['MSSubClass'] = str(input_data['MSSubClass'])

    # Create DataFrame
    df = pd.DataFrame([input_data])

    # Add missing columns with NaN
    for col in expected_columns:
        if col not in df.columns:
            df[col] = np.nan

    # Reorder columns to match training
    df = df[expected_columns]

    return df


def predict(model, input_df):
    """Make prediction and convert from log scale."""
    pred_log = model.predict(input_df)
    pred = np.expm1(pred_log)
    return pred[0]


def main():
    # Find the latest model file
    model_files = [f for f in os.listdir('.') if f.startswith('best_model_') and f.endswith('.pkl')]

    if not model_files:
        print("No trained model found. Run train_model.py first.")
        sys.exit(1)

    # Use the first (should be only one) model file
    model_file = model_files[0]
    info_file = 'preprocessing_info.pkl'

    print(f"Loading model: {model_file}")
    model = load_model(model_file)

    print(f"Loading preprocessing info: {info_file}")
    info = load_preprocessing_info(info_file)

    expected_columns = info['numeric_features'] + info['categorical_features']
    reference_year = info.get('reference_year', 2010)

    print("\n=== Expected Features ===")
    print(f"Numeric ({len(info['numeric_features'])}): {info['numeric_features']}")
    print(f"Categorical ({len(info['categorical_features'])}): {info['categorical_features']}")
    print(f"Reference year for YearsSinceRemod: {reference_year}")

    # Example input (modify as needed)
    print("\n=== Example Prediction ===")
    sample_input = {
        'MSSubClass': '60',
        'MSZoning': 'RL',
        'LotArea': 8450,
        'LotConfig': 'Inside',
        'BldgType': '1Fam',
        'OverallCond': 5,
        'YearBuilt': 2003,
        'YearRemodAdd': 2003,
        'Exterior1st': 'VinylSd',
        'BsmtFinSF2': 0,
        'TotalBsmtSF': 856
    }

    # Prepare input
    input_df = prepare_input(sample_input, expected_columns, reference_year)

    # Predict
    predicted_price = predict(model, input_df)

    print(f"\nInput: {sample_input}")
    print(f"Predicted Price: ${predicted_price:,.2f}")

    # If command line arguments provided, use those
    if len(sys.argv) > 1:
        print("\n=== Custom Prediction ===")
        # Parse command line args as key=value pairs
        custom_input = {}
        for arg in sys.argv[1:]:
            if '=' in arg:
                key, value = arg.split('=', 1)
                # Try to convert to appropriate type
                try:
                    value = float(value)
                    if value == int(value):
                        value = int(value)
                except ValueError:
                    pass  # Keep as string
                custom_input[key] = value

        if custom_input:
            input_df = prepare_input(custom_input, expected_columns, reference_year)
            predicted_price = predict(model, input_df)
            print(f"Input: {custom_input}")
            print(f"Predicted Price: ${predicted_price:,.2f}")


if __name__ == '__main__':
    main()