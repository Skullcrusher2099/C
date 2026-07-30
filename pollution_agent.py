"""
AI Agent — Car Pollution Analysis
Evaluates sensor readings against India BS6/PUC norms.
"""
import json
import logging
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Optional

from pollution_standards import get_emission_limits, get_aqi_category, EmissionLimit

logger = logging.getLogger(__name__)


@dataclass
class PollutionVerdict:
    car_number: str
    timestamp: str
    co_ppm: float
    air_quality_index: float
    vehicle_detected: bool
    co_percent_vol: float
    aqi_category: str
    aqi_color: str
    standard_applied: str
    co_limit_ppm: float
    aqi_limit: float
    co_pass: bool
    aqi_pass: bool
    overall_pass: bool
    result_label: str
    remarks: str
    recommendations: list
    image_path: Optional[str] = None


class PollutionAnalysisAgent:
    def __init__(self, vehicle_category="passenger_car", fuel_type="petrol", bs_norm="bs6"):
        self.vehicle_category = vehicle_category
        self.fuel_type = fuel_type
        self.bs_norm = bs_norm
        self.limits: EmissionLimit = get_emission_limits(vehicle_category, fuel_type, bs_norm)
        logger.info("Agent ready | Standard: %s", self.limits.standard_name)

    def analyse_from_dict(self, data: dict, car_number="UNKNOWN", image_path=None) -> PollutionVerdict:
        co_ppm = float(data.get("co_ppm", 0))
        aqi    = float(data.get("air_quality_index", 0))
        vehicle_detected = bool(data.get("vehicle_detected", True))
        timestamp = data.get("timestamp", datetime.now().isoformat())
        if not isinstance(timestamp, str):
            timestamp = datetime.now().isoformat()

        co_limit  = self.limits.co_max_ppm  if self.limits.co_max_ppm  else float("inf")
        aqi_limit = self.limits.aqi_max     if self.limits.aqi_max     else float("inf")

        co_pass  = co_ppm <= co_limit
        aqi_pass = aqi    <= aqi_limit
        overall  = co_pass and aqi_pass

        aqi_cat, aqi_color = get_aqi_category(aqi)

        remarks = []
        if co_pass:
            remarks.append(f"CO {co_ppm:.0f} ppm within {co_limit:.0f} ppm limit.")
        else:
            pct = ((co_ppm - co_limit) / co_limit) * 100
            remarks.append(f"CO {co_ppm:.0f} ppm EXCEEDS limit of {co_limit:.0f} ppm by {pct:.0f}%.")

        if aqi_pass:
            remarks.append(f"AQI {aqi:.0f} within limit of {aqi_limit:.0f}.")
        else:
            pct = ((aqi - aqi_limit) / aqi_limit) * 100
            remarks.append(f"AQI {aqi:.0f} EXCEEDS limit of {aqi_limit:.0f} by {pct:.0f}%.")

        recs = []
        if not co_pass:
            recs += ["Engine tuning required — high CO indicates rich fuel mixture.",
                     "Check oxygen sensor and catalytic converter.",
                     "Inspect air filter and fuel injectors."]
        if not aqi_pass:
            recs += ["High AQI — check PCV valve and EGR valve.",
                     "Service engine to reduce HC and particulate matter."]
        if co_pass and aqi_pass:
            recs.append("Emissions within BS6/PUC norms. No action required.")

        return PollutionVerdict(
            car_number=car_number,
            timestamp=timestamp,
            co_ppm=round(co_ppm, 2),
            air_quality_index=round(aqi, 2),
            vehicle_detected=vehicle_detected,
            co_percent_vol=round(co_ppm / 10000.0, 4),
            aqi_category=aqi_cat,
            aqi_color=aqi_color,
            standard_applied=self.limits.standard_name,
            co_limit_ppm=co_limit,
            aqi_limit=aqi_limit,
            co_pass=co_pass,
            aqi_pass=aqi_pass,
            overall_pass=overall,
            result_label="PASS" if overall else "FAIL",
            remarks=" | ".join(remarks),
            recommendations=recs,
            image_path=image_path,
        )

    def verdict_to_dict(self, v: PollutionVerdict) -> dict:
        return asdict(v)
