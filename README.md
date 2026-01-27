# Israel Flight Radar Tracker

A real-time tool to monitor aircraft flying over Israel's airspace 24/7 using FlightRadar24 data.

## Features

- Real-time aircraft count over Israel
- Continuous 24/7 monitoring mode
- Flight details including callsign, aircraft type, origin/destination
- Statistics: total flights, altitude data, possible military aircraft
- JSON export for data logging/analysis
- Extended bounds option to track approaching aircraft

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd try

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Basic monitoring (updates every 30 seconds)

```bash
python israel_flight_tracker.py
```

### Verbose mode with flight details

```bash
python israel_flight_tracker.py -v
```

### Custom update interval (60 seconds)

```bash
python israel_flight_tracker.py -i 60
```

### Single snapshot (run once and exit)

```bash
python israel_flight_tracker.py --once
```

### Export data to JSON

```bash
python israel_flight_tracker.py -o flights.json
```

### Extended bounds (includes approaching aircraft)

```bash
python israel_flight_tracker.py -e
```

### Full example with all options

```bash
python israel_flight_tracker.py -v -i 60 -e -o israel_flights.json
```

## Command Line Options

| Option | Description |
|--------|-------------|
| `-i, --interval` | Update interval in seconds (default: 30, minimum: 10) |
| `-v, --verbose` | Show detailed information for each flight |
| `-e, --extended` | Use extended bounds (~50km beyond borders) |
| `-o, --output` | Export data to JSON file on each update |
| `--once` | Run once and exit instead of continuous monitoring |

## Coverage Area

Default bounds (Israel's approximate borders):
- North: 33.35°N (Lebanon border)
- South: 29.45°N (Eilat)
- West: 34.20°E (Mediterranean coast)
- East: 35.90°E (Jordan border)

## Sample Output

```
============================================================
ISRAEL AIRSPACE MONITOR - 2024-01-15 14:30:45
============================================================
Total Aircraft:      47
  In Air:            42
  On Ground:         5
  Possible Military: 3
------------------------------------------------------------
Average Altitude:    28,450 ft
Highest:             41,000 ft
Lowest (airborne):   2,500 ft
============================================================
```

## JSON Export Format

```json
{
  "timestamp": "2024-01-15T14:30:45.123456",
  "bounds": {
    "north": 33.35,
    "south": 29.45,
    "west": 34.2,
    "east": 35.9
  },
  "statistics": {
    "total_flights": 47,
    "in_air": 42,
    "on_ground": 5,
    "military_possible": 3,
    "average_altitude_ft": 28450
  },
  "flights": [
    {
      "callsign": "ELY315",
      "aircraft": "B738",
      "origin": "TLV",
      "destination": "LHR",
      "altitude_ft": 35000,
      "ground_speed_kts": 485,
      "heading": 315
    }
  ]
}
```

## Notes

- Data is sourced from FlightRadar24's public API
- Minimum update interval is 10 seconds to avoid rate limiting
- Military aircraft detection is heuristic-based and not always accurate
- Some aircraft (especially military) may not appear on FlightRadar24

## License

MIT License
