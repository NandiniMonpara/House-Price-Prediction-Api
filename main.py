import io
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException ,UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI()
model = joblib.load("house_model.joblib")
features = joblib.load("house_features.joblib")

#input schema
class HouseFeatures(BaseModel):
    MedInc: float = Field(ge=0, description="Median income in the area Neighborhood")
    HouseAge: float = Field(gt=0, description="Median house age in the area Neighborhood")
    AveRooms: float = Field(gt=0, description="Average number of rooms per household Neighborhood")
    AveBedrooms: float = Field(gt=0, description="Average number of bedrooms per household Neighborhood")
    Population: int = Field(gt=0, description="Population of the area Neighborhood")
    AveOccup: float = Field(gt=0, description="Average number of occupants per household Neighborhood")
    Latitude: float = Field(ge=32, le=42, description="Latitude of the area Neighborhood")
    Longitude: float = Field(ge=-125, le=114, description="Longitude of the area Neighborhood")

#home
@app.get("/")
def home():
    return {
        "message": "Welcome to the House Price Prediction API",
        "status": "running",
        "endpoints": "send POST request to /predict"
    }

#health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy and running",
        "model": "RandomForestRegressor",
        "features": features,
        "avg_error":"$39,000"
    }

#predict
@app.post("/predict")
def predict(house: HouseFeatures):
    try:
        input_datav=pd.DataFrame([{
            "MedInc": house.MedInc,
            "HouseAge": house.HouseAge,
            "AveRooms": house.AveRooms,
            "AveBedrms": house.AveBedrooms,
            "Population": house.Population,
            "AveOccup": house.AveOccup,
            "Latitude": house.Latitude,
            "Longitude": house.Longitude
            }])
        predicted_price = model.predict(input_datav)[0]
        price_usd = predicted_price * 100000
        return {
            "predicted_price":f"${price_usd:,.0f}",
            "predicted_price_short" : f"${predicted_price:,.2f} hundred thousand dollars",
            "fidence_range": f"${price_usd - 39000:,.0f} hundred thousand dollars to ${price_usd + 39000:,.0f} hundred thousand dollars",
           
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

#predict from file
@app.post("/predict-file")
async def predict_file(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    contents=await file.read()
    # b'name,age'\nJohn,35\nJane,25\n
    
    df = pd.read_csv(io.BytesIO(contents))
    if "AveBedrooms" in df.columns and "AveBedrms" not in df.columns:
        df = df.rename(columns={"AveBedrooms": "AveBedrms"})

    required_columns = ["MedInc", "HouseAge", "AveRooms", "AveBedrms", "Population",
                        "AveOccup", "Latitude", "Longitude"]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]
    if missing_columns:
        raise HTTPException(status_code=400, detail=f"CSV file must contain all required columns: {', '.join(missing_columns)}")

    if len(df) == 0:
        raise HTTPException(status_code=400, detail="CSV file must contain at least one row")
    try:
        predictions = model.predict(df[required_columns])
        df["predicted_price_usd"] = (predictions * 100000).round(0).astype(int)
        df["predicted_price_usd"] = df["predicted_price_usd"].apply(lambda x: f"${x:,.0f}")
        output =df.to_csv(index=False)
       
        return StreamingResponse(
            io.StringIO(output),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=predictions.csv"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")
