"""
India Vehicle Emission Standards — BS4 / BS6 / PUC limits
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class EmissionLimit:
    co_max_ppm: Optional[float] = None
    aqi_max: Optional[float] = None
    standard_name: str = ""
    notes: str = ""


INDIA_PUC_LIMITS = {
    ("passenger_car", "petrol", "bs6"): EmissionLimit(
        co_max_ppm=300, aqi_max=150,
        standard_name="BS6 Petrol PUC",
        notes="CO < 0.3% vol at idle; HC < 200 ppm"
    ),
    ("passenger_car", "petrol", "bs4"): EmissionLimit(
        co_max_ppm=3000, aqi_max=200,
        standard_name="BS4 Petrol PUC",
        notes="CO < 3.0% vol at idle"
    ),
    ("passenger_car", "diesel", "bs6"): EmissionLimit(
        co_max_ppm=None, aqi_max=200,
        standard_name="BS6 Diesel PUC",
        notes="Smoke opacity < 25%"
    ),
    ("two_wheeler", "petrol", "bs6"): EmissionLimit(
        co_max_ppm=3500, aqi_max=200,
        standard_name="BS6 2W Petrol PUC"
    ),
    ("passenger_car", "cng", "bs6"): EmissionLimit(
        co_max_ppm=500, aqi_max=150,
        standard_name="BS6 CNG PUC"
    ),
}

AQI_CATEGORIES = [
    (0,   50,  "Good",         "green"),
    (51,  100, "Satisfactory", "lightgreen"),
    (101, 200, "Moderate",     "yellow"),
    (201, 300, "Poor",         "orange"),
    (301, 400, "Very Poor",    "red"),
    (401, 500, "Severe",       "darkred"),
]


def get_aqi_category(aqi: float) -> tuple:
    for low, high, label, color in AQI_CATEGORIES:
        if low <= aqi <= high:
            return label, color
    return "Hazardous", "maroon"


def get_emission_limits(vehicle_category="passenger_car", fuel_type="petrol", bs_norm="bs6") -> EmissionLimit:
    key = (vehicle_category, fuel_type, bs_norm)
    return INDIA_PUC_LIMITS.get(key, INDIA_PUC_LIMITS[("passenger_car", "petrol", "bs6")])
