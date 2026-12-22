import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

# Load the data files that sit next to this script.
BASE_DIR = Path(__file__).resolve().parent


def load_json(name):
    with open(BASE_DIR / name, "r", encoding="utf-8") as f:
        return json.load(f)


jsonData1 = load_json("data-1.json")
jsonData2 = load_json("data-2.json")
jsonExpectedResult = load_json("data-result.json")


def convertFromFormat1(jsonObject):
    """Convert telemetry format 1 into the unified format."""
    locationParts = jsonObject["location"].split("/")

    return {
        "deviceID": jsonObject["deviceID"],
        "deviceType": jsonObject["deviceType"],
        "timestamp": jsonObject["timestamp"],
        "location": {
            "country": locationParts[0],
            "city": locationParts[1],
            "area": locationParts[2],
            "factory": locationParts[3],
            "section": locationParts[4],
        },
        "data": {
            "status": jsonObject["operationStatus"],
            "temperature": jsonObject["temp"],
        },
    }


def convertFromFormat2(jsonObject):
    """Convert telemetry format 2 into the unified format."""
    # Parse the ISO-8601 UTC timestamp and convert it to epoch milliseconds.
    isoTimestamp = jsonObject["timestamp"].replace("Z", "+00:00")
    parsedTimestamp = datetime.fromisoformat(isoTimestamp)

    # Treat timestamps without an explicit timezone as UTC.
    if parsedTimestamp.tzinfo is None:
        parsedTimestamp = parsedTimestamp.replace(tzinfo=timezone.utc)

    # round() avoids losing a millisecond to floating-point truncation.
    timestamp = round(parsedTimestamp.timestamp() * 1000)

    return {
        "deviceID": jsonObject["device"]["id"],
        "deviceType": jsonObject["device"]["type"],
        "timestamp": timestamp,
        "location": {
            "country": jsonObject["country"],
            "city": jsonObject["city"],
            "area": jsonObject["area"],
            "factory": jsonObject["factory"],
            "section": jsonObject["section"],
        },
        "data": jsonObject["data"],
    }


def main(jsonObject):
    if jsonObject.get("device") is None:
        return convertFromFormat1(jsonObject)
    return convertFromFormat2(jsonObject)


class TestSolution(unittest.TestCase):
    def test_sanity(self):
        result = json.loads(json.dumps(jsonExpectedResult))
        self.assertEqual(result, jsonExpectedResult)

    def test_dataType1(self):
        self.assertEqual(main(jsonData1), jsonExpectedResult,
                         "Converting from Type 1 failed")

    def test_dataType2(self):
        self.assertEqual(main(jsonData2), jsonExpectedResult,
                         "Converting from Type 2 failed")


if __name__ == "__main__":
    unittest.main()
