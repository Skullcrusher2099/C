"""
BLE Receiver — Car Pollution Testing System
Listens for data from ESP32-S3 over Bluetooth BLE.
Run: python ble_server.py
"""
import asyncio
import json
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from bleak import BleakClient, BleakScanner
from bleak.exc import BleakError

sys.path.insert(0, os.path.dirname(__file__))
from pollution_agent import PollutionAnalysisAgent
from excel_reporter import ExcelReporter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("../output/ble_server.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("ble_server")

SERVICE_UUID        = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
CHARACTERISTIC_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"
DEVICE_NAME         = "PollutionTester"

OUTPUT_DIR = Path("../output")
DB_PATH    = OUTPUT_DIR / "pollution_database.xlsx"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

_reporter = ExcelReporter(str(DB_PATH))
_agent    = PollutionAnalysisAgent()


def process_packet(data: dict):
    car_number = str(data.get("car_number", "UNKNOWN")).upper().strip() or "UNKNOWN"

    logger.info("─" * 50)
    logger.info("Car: %s | CO: %.0f ppm | AQI: %.0f", car_number,
                data.get("co_ppm", 0), data.get("air_quality_index", 0))

    # Add timestamp if missing
    data["timestamp"] = datetime.now().isoformat()

    verdict      = _agent.analyse_from_dict(data, car_number=car_number)
    verdict_dict = _agent.verdict_to_dict(verdict)

    # Pretty print to terminal
    border = "=" * 52
    result = verdict_dict.get("result_label", "?")
    print(f"\n{border}")
    print(f"  CAR    : {verdict_dict['car_number']}")
    print(f"  CO     : {verdict_dict['co_ppm']:.0f} ppm  (limit: {verdict_dict['co_limit_ppm']:.0f})  "
          f"→ {'✅ PASS' if verdict_dict['co_pass'] else '❌ FAIL'}")
    print(f"  AQI    : {verdict_dict['air_quality_index']:.0f}        (limit: {verdict_dict['aqi_limit']:.0f})        "
          f"→ {'✅ PASS' if verdict_dict['aqi_pass'] else '❌ FAIL'}")
    print(f"  CATEGORY: {verdict_dict['aqi_category']}")
    print(f"  STANDARD: {verdict_dict['standard_applied']}")
    print(f"\n  OVERALL : {'✅  PASS' if result == 'PASS' else '❌  FAIL'}")
    print(f"{border}")
    if not verdict_dict["overall_pass"]:
        print("  Recommendations:")
        for rec in verdict_dict.get("recommendations", []):
            print(f"    • {rec}")
    print(f"{border}\n")

    serial = _reporter.append_verdict(verdict_dict)
    saved  = _reporter.save()
    logger.info("Saved as record #%d → %s", serial, saved)


def notification_handler(sender, raw_data: bytearray):
    try:
        data = json.loads(raw_data.decode("utf-8").strip())
        process_packet(data)
    except Exception as e:
        logger.error("Error processing packet: %s", e)


async def run():
    while True:
        print(f"\nScanning for '{DEVICE_NAME}'...")
        print("Make sure ESP32 warm-up is done (60s after power-on)\n")

        device = await BleakScanner.find_device_by_name(DEVICE_NAME, timeout=20.0)

        if device is None:
            print(f"'{DEVICE_NAME}' not found. Retrying in 5s...")
            await asyncio.sleep(5)
            continue

        print(f"Found! Connecting to {device.name} ({device.address})...")

        try:
            async with BleakClient(device, timeout=15.0) as client:
                print("\n✅ Connected to ESP32-S3 via Bluetooth!")
                print("Waiting for car tests...")
                print("(Type car number in Arduino Serial Monitor)\n")
                await client.start_notify(CHARACTERISTIC_UUID, notification_handler)
                while client.is_connected:
                    await asyncio.sleep(1.0)
                print("\nESP32 disconnected. Reconnecting...\n")
        except BleakError as e:
            print(f"BLE error: {e}\nRetrying in 5s...\n")
            await asyncio.sleep(5)
        except Exception as e:
            logger.error("Unexpected error: %s", e, exc_info=True)
            await asyncio.sleep(5)


def main():
    print("=" * 52)
    print("  Car Pollution Testing System — BLE Receiver")
    print("=" * 52)
    print(f"  Excel DB : {DB_PATH.resolve()}")
    print(f"  Device   : {DEVICE_NAME}")
    print("=" * 52)
    print("\nPress Ctrl+C to stop.\n")
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nStopped.")
        print(f"Stats: {_reporter.get_stats()}")
        print(f"Excel: {DB_PATH.resolve()}")


if __name__ == "__main__":
    main()
