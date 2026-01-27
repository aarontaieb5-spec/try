#!/usr/bin/env python3
"""
Israel Flight Radar Tracker
Monitors aircraft flying over Israel's airspace 24/7 using FlightRadar24 data.
"""

import time
import json
import argparse
from datetime import datetime
from typing import Optional
from FlightRadar24 import FlightRadar24API

# Israel's approximate bounding box coordinates
ISRAEL_BOUNDS = {
    "north": 33.35,  # Northern border (Lebanon)
    "south": 29.45,  # Southern tip (Eilat)
    "west": 34.20,   # Mediterranean coast
    "east": 35.90    # Eastern border (Jordan)
}


class IsraelFlightTracker:
    """Track flights over Israel's airspace in real-time."""

    def __init__(self, extended_bounds: bool = False):
        """
        Initialize the flight tracker.

        Args:
            extended_bounds: If True, extends the tracking area slightly beyond borders
        """
        self.fr_api = FlightRadar24API()
        self.bounds = ISRAEL_BOUNDS.copy()

        if extended_bounds:
            # Extend bounds by ~50km in each direction for approaching aircraft
            self.bounds["north"] += 0.5
            self.bounds["south"] -= 0.5
            self.bounds["west"] -= 0.5
            self.bounds["east"] += 0.5

    def get_flights(self) -> list:
        """
        Fetch all flights currently over Israel.

        Returns:
            List of flight objects in the defined airspace
        """
        try:
            bounds = self.fr_api.get_bounds(self.bounds)
            flights = self.fr_api.get_flights(bounds=bounds)
            return flights
        except Exception as e:
            print(f"[ERROR] Failed to fetch flights: {e}")
            return []

    def get_flight_details(self, flight) -> dict:
        """
        Extract relevant details from a flight object.

        Args:
            flight: Flight object from FlightRadar24API

        Returns:
            Dictionary with flight details
        """
        return {
            "callsign": flight.callsign or "N/A",
            "aircraft": flight.aircraft_code or "Unknown",
            "registration": flight.registration or "N/A",
            "origin": flight.origin_airport_iata or "N/A",
            "destination": flight.destination_airport_iata or "N/A",
            "altitude_ft": flight.altitude,
            "ground_speed_kts": flight.ground_speed,
            "heading": flight.heading,
            "latitude": flight.latitude,
            "longitude": flight.longitude,
            "airline": flight.airline_icao or "N/A",
            "squawk": flight.squawk or "N/A"
        }

    def get_statistics(self, flights: list) -> dict:
        """
        Calculate statistics about current flights.

        Args:
            flights: List of flight objects

        Returns:
            Dictionary with flight statistics
        """
        if not flights:
            return {
                "total_flights": 0,
                "commercial": 0,
                "private": 0,
                "military_possible": 0,
                "on_ground": 0,
                "in_air": 0,
                "average_altitude": 0
            }

        on_ground = sum(1 for f in flights if f.on_ground)
        in_air = len(flights) - on_ground
        altitudes = [f.altitude for f in flights if f.altitude and f.altitude > 0]
        avg_altitude = int(sum(altitudes) / len(altitudes)) if altitudes else 0

        # Rough categorization (not always accurate)
        military_possible = sum(1 for f in flights if self._is_possibly_military(f))

        return {
            "total_flights": len(flights),
            "on_ground": on_ground,
            "in_air": in_air,
            "military_possible": military_possible,
            "average_altitude_ft": avg_altitude,
            "highest_altitude_ft": max(altitudes) if altitudes else 0,
            "lowest_altitude_ft": min(altitudes) if altitudes else 0
        }

    def _is_possibly_military(self, flight) -> bool:
        """
        Check if a flight might be military (heuristic, not always accurate).

        Args:
            flight: Flight object

        Returns:
            True if flight might be military
        """
        # Military aircraft often have no callsign, squawk 7777, or specific patterns
        if flight.squawk == "7777":
            return True
        if flight.callsign and any(prefix in flight.callsign.upper()
                                    for prefix in ["IAF", "IDFAF", "MIL", "RCH", "RRR"]):
            return True
        if not flight.airline_icao and not flight.callsign:
            return True
        return False

    def print_status(self, flights: list, verbose: bool = False):
        """
        Print current flight status to console.

        Args:
            flights: List of flight objects
            verbose: If True, print details for each flight
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        stats = self.get_statistics(flights)

        print("\n" + "=" * 60)
        print(f"ISRAEL AIRSPACE MONITOR - {timestamp}")
        print("=" * 60)
        print(f"Total Aircraft:      {stats['total_flights']}")
        print(f"  In Air:            {stats['in_air']}")
        print(f"  On Ground:         {stats['on_ground']}")
        print(f"  Possible Military: {stats['military_possible']}")
        print("-" * 60)
        print(f"Average Altitude:    {stats['average_altitude_ft']:,} ft")
        print(f"Highest:             {stats['highest_altitude_ft']:,} ft")
        print(f"Lowest (airborne):   {stats['lowest_altitude_ft']:,} ft")
        print("=" * 60)

        if verbose and flights:
            print("\nFLIGHT DETAILS:")
            print("-" * 60)
            for flight in flights:
                details = self.get_flight_details(flight)
                print(f"\n  {details['callsign']:<10} | {details['aircraft']:<6} | "
                      f"{details['origin']} -> {details['destination']}")
                print(f"    Alt: {details['altitude_ft']:>6} ft | "
                      f"Speed: {details['ground_speed_kts']:>4} kts | "
                      f"Hdg: {details['heading']:>3}°")
                print(f"    Pos: {details['latitude']:.4f}°N, {details['longitude']:.4f}°E")

    def export_to_json(self, flights: list, filepath: str):
        """
        Export current flight data to JSON file.

        Args:
            flights: List of flight objects
            filepath: Path to output JSON file
        """
        data = {
            "timestamp": datetime.now().isoformat(),
            "bounds": self.bounds,
            "statistics": self.get_statistics(flights),
            "flights": [self.get_flight_details(f) for f in flights]
        }

        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"[INFO] Data exported to {filepath}")

    def run_continuous(self, interval: int = 30, verbose: bool = False,
                       export_path: Optional[str] = None):
        """
        Run continuous monitoring of Israel's airspace.

        Args:
            interval: Seconds between updates (minimum 10 to avoid rate limiting)
            verbose: If True, show detailed flight info
            export_path: If provided, export data to this JSON file each update
        """
        interval = max(10, interval)  # Minimum 10 seconds to be respectful to API

        print("\n" + "=" * 60)
        print("STARTING ISRAEL AIRSPACE 24/7 MONITOR")
        print(f"Update interval: {interval} seconds")
        print(f"Bounds: N{self.bounds['north']}° S{self.bounds['south']}° "
              f"W{self.bounds['west']}° E{self.bounds['east']}°")
        print("Press Ctrl+C to stop")
        print("=" * 60)

        try:
            while True:
                flights = self.get_flights()
                self.print_status(flights, verbose)

                if export_path:
                    self.export_to_json(flights, export_path)

                time.sleep(interval)

        except KeyboardInterrupt:
            print("\n[INFO] Monitoring stopped by user.")
        except Exception as e:
            print(f"\n[ERROR] Monitoring stopped due to error: {e}")


def main():
    """Main entry point for the flight tracker."""
    parser = argparse.ArgumentParser(
        description="Monitor aircraft flying over Israel's airspace 24/7"
    )
    parser.add_argument(
        "-i", "--interval",
        type=int,
        default=30,
        help="Update interval in seconds (default: 30, minimum: 10)"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Show detailed information for each flight"
    )
    parser.add_argument(
        "-e", "--extended",
        action="store_true",
        help="Use extended bounds (includes approaching aircraft)"
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="Export data to JSON file on each update"
    )
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run once and exit (instead of continuous monitoring)"
    )

    args = parser.parse_args()

    tracker = IsraelFlightTracker(extended_bounds=args.extended)

    if args.once:
        flights = tracker.get_flights()
        tracker.print_status(flights, args.verbose)
        if args.output:
            tracker.export_to_json(flights, args.output)
    else:
        tracker.run_continuous(
            interval=args.interval,
            verbose=args.verbose,
            export_path=args.output
        )


if __name__ == "__main__":
    main()
