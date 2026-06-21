# House Price Prediction API

A FastAPI service that predicts California housing prices using a trained **Random Forest** model. Send a single house's features via JSON, or upload a CSV to get batch predictions.

## Features

- Single-house predictions via JSON (`POST /predict`)
- Batch predictions from CSV upload (`POST /predict-file`)
- Interactive API docs at `/docs` (Swagger UI)
- Health check endpoint with model metadata

## Project Structure

```
├── main.py                 # FastAPI application
├── train.py                # Train and save the model
├── house_model.joblib      # Trained RandomForestRegressor
├── house_features.joblib   # Feature column names used by the model
├── test_house.csv          # Sample CSV for batch predictions
└── README.md
```

## Requirements

- Python 3.10+
- Dependencies: `fastapi`, `uvicorn`, `pandas`, `scikit-learn`, `joblib`, `python-multipart`

## Setup

1. **Create and activate a virtual environment** (optional but recommended):

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies**:

   ```powershell
   pip install fastapi uvicorn pandas scikit-learn joblib python-multipart
   ```

3. **Train the model** (if `house_model.joblib` is missing):

   ```powershell
   python train.py
   ```

   This downloads the [California Housing dataset](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.fetch_california_housing.html), trains a `RandomForestRegressor`, and saves the model files.

## Running the API

```powershell
uvicorn main:app --reload
```

The server starts at **http://127.0.0.1:8000**.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## API Endpoints

### `GET /`

Returns a welcome message and basic API status.

### `GET /health`

Returns health status, model type, feature list, and approximate average error (~$39,000).

### `POST /predict`

Predict the price for a single house.

**Request body (JSON):**

| Field        | Type  | Description                                      |
|--------------|-------|--------------------------------------------------|
| `MedInc`     | float | Median income in the block group                 |
| `HouseAge`   | float | Median house age in the block group              |
| `AveRooms`   | float | Average number of rooms per household            |
| `AveBedrooms`| float | Average number of bedrooms per household         |
| `Population` | int   | Block group population                           |
| `AveOccup`   | float | Average number of household members              |
| `Latitude`   | float | Block group latitude (32–42)                     |
| `Longitude`  | float | Block group longitude (-125 to -114)             |

**Example request:**

```bash
curl -X POST "http://127.0.0.1:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "MedInc": 8.5,
    "HouseAge": 25,
    "AveRooms": 6.8,
    "AveBedrooms": 1.1,
    "Population": 1200,
    "AveOccup": 2.8,
    "Latitude": 37.33,
    "Longitude": -121.89
  }'
```

**Example response:**

```json
{
  "predicted_price": "$470,112",
  "predicted_price_short": "$4.70 hundred thousand dollars",
  "fidence_range": "$431,112 hundred thousand dollars to $509,112 hundred thousand dollars"
}
```

> **Note:** Prices are in USD. The model outputs values in hundreds of thousands; the API converts them for display.

### `POST /predict-file`

Upload a CSV file with one or more rows to get predictions for all houses. Returns a CSV file with an added `predicted_price_usd` column.

**Required CSV columns:**

`MedInc`, `HouseAge`, `AveRooms`, `AveBedrms` (or `AveBedrooms`), `Population`, `AveOccup`, `Latitude`, `Longitude`

**Example request:**

```bash
curl -X POST "http://127.0.0.1:8000/predict-file" \
  -F "file=@test_house.csv"
```

Use `test_house.csv` in this folder as a reference. The column `AveBedrooms` is automatically mapped to `AveBedrms` if needed.

## Model Details

| Property        | Value                    |
|-----------------|--------------------------|
| Algorithm       | RandomForestRegressor    |
| Estimators      | 100                      |
| Training data   | California Housing (sklearn) |
| Target          | Median house value (block group) |
| Approx. MAE     | ~$39,000                 |

Retrain anytime with:

```powershell
python train.py
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `Form data requires "python-multipart"` | Run `pip install python-multipart` |
| `CSV file must contain all required columns` | Ensure all 8 feature columns are present; use `AveBedrooms` or `AveBedrms` |
| Model file not found | Run `python train.py` to generate `house_model.joblib` |

## License

This project is for learning and development purposes.
