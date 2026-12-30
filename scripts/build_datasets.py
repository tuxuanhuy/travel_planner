#!/usr/bin/env python3
"""Download open global gazetteers and build the static JSON datasets."""

from __future__ import annotations

import argparse
import csv
import gzip
import http.client
import io
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

GEONAMES_CITIES_URL = "https://download.geonames.org/export/dump/cities500.zip"
GEONAMES_COUNTRIES_URL = "https://download.geonames.org/export/dump/countryInfo.txt"
OURAIRPORTS_URL = "https://davidmegginson.github.io/ourairports-data/airports.csv"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "WorldRoutePlanner-open-data-builder/1.0"
WORLD_BBOX = "(-90,-180,90,180)"
ROUTE_TYPES = {"train", "subway", "light_rail", "tram"}
STOP_ROLES = {"stop", "platform", "stop_entry_only", "stop_exit_only"}


def download(url: str, timeout: int = 180) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except (http.client.IncompleteRead, TimeoutError, urllib.error.URLError, OSError) as error:
            if attempt == 2:
                raise RuntimeError(f"Download failed after 3 attempts: {url}") from error
            print(f"Download attempt {attempt + 1} failed; retrying: {error}")
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"Download failed: {url}")


def query_overpass(query: str) -> dict:
    url = f"{OVERPASS_URL}?{urllib.parse.urlencode({'data': query})}"
    payload = download(url, timeout=600)
    return json.loads(payload)


def write_json(path: Path, records: object) -> None:
    payload = json.dumps(
        records, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    if path.suffix == ".gz":
        payload = gzip.compress(payload, compresslevel=9, mtime=0)
    path.write_bytes(payload)
    print(f"Wrote {path}: {path.stat().st_size:,} bytes")


def country_names() -> dict[str, str]:
    text = download(GEONAMES_COUNTRIES_URL).decode("utf-8")
    names = {}
    for row in csv.reader(text.splitlines(), delimiter="\t"):
        if len(row) > 4 and row[0] and not row[0].startswith("#"):
            names[row[0].upper()] = row[4]
    return names


def build_cities(countries: dict[str, str]) -> list[dict]:
    archive = zipfile.ZipFile(io.BytesIO(download(GEONAMES_CITIES_URL)))
    source_name = next(name for name in archive.namelist() if name.endswith(".txt"))
    text = io.TextIOWrapper(archive.open(source_name), encoding="utf-8")
    cities = []
    for row in csv.reader(text, delimiter="\t"):
        if len(row) < 15 or row[6] != "P":
            continue
        try:
            latitude, longitude = float(row[4]), float(row[5])
            population = int(row[14] or 0)
        except ValueError:
            continue
        country_code = row[8].upper()
        name, ascii_name = row[1], row[2]
        cities.append(
            {
                "id": row[0],
                "title": name or ascii_name,
                "aliases": [ascii_name] if ascii_name and ascii_name != name else [],
                "subtitle": countries.get(country_code, country_code),
                "countryCode": country_code.lower(),
                "kind": "Thành phố",
                "lat": latitude,
                "lng": longitude,
                "population": population,
                "importance": min(1, 0.5 + population / 10_000_000),
                "hasEn": bool(ascii_name),
            }
        )
    return cities


def build_airports(countries: dict[str, str]) -> list[dict]:
    text = download(OURAIRPORTS_URL).decode("utf-8-sig")
    airports = []
    for row in csv.DictReader(io.StringIO(text)):
        if row.get("type") not in {"large_airport", "medium_airport", "small_airport"}:
            continue
        name = (row.get("name") or "").strip()
        try:
            latitude = float(row["latitude_deg"])
            longitude = float(row["longitude_deg"])
        except (KeyError, TypeError, ValueError):
            continue
        if not name:
            continue
        country_code = (row.get("iso_country") or "").upper()
        municipality = (row.get("municipality") or "").strip()
        country = countries.get(country_code, country_code)
        iata = (row.get("iata_code") or "").strip()
        airports.append(
            {
                "id": row.get("id", ""),
                "title": f"{name} ({iata})" if iata else name,
                "aliases": [name] if iata else [],
                "subtitle": ", ".join(part for part in (municipality, country) if part),
                "countryCode": country_code.lower(),
                "kind": "Sân bay",
                "lat": latitude,
                "lng": longitude,
                "importance": {"large_airport": 0.85, "medium_airport": 0.72, "small_airport": 0.55}[
                    row["type"]
                ],
                "hasEn": True,
            }
        )
    return airports


def osm_coordinate(element: dict) -> tuple[float, float] | None:
    location = element if "lat" in element else element.get("center", {})
    try:
        latitude, longitude = float(location["lat"]), float(location["lon"])
    except (KeyError, TypeError, ValueError):
        return None
    return latitude, longitude


def osm_title(tags: dict) -> str:
    return tags.get("name:en") or tags.get("int_name") or tags.get("name", "")


def build_stations(*datasets: dict) -> list[dict]:
    stations = []
    seen_ids = set()
    for osm in datasets:
        for element in osm.get("elements", []):
            osm_id = f"{element['type']}/{element['id']}"
            if osm_id in seen_ids:
                continue
            tags = element.get("tags", {})
            name = osm_title(tags)
            coordinate = osm_coordinate(element)
            if not name or not coordinate:
                continue
            aliases = list(
                dict.fromkeys(
                    value
                    for value in (tags.get("name"), tags.get("name:en"), tags.get("int_name"))
                    if value and value != name
                )
            )
            country_code = tags.get("addr:country", "")
            if len(country_code) != 2 or not country_code.isalpha():
                country_code = ""
            city = tags.get("addr:city") or tags.get("is_in:city") or ""
            country = tags.get("addr:country") or ""
            subtitle = ", ".join(part for part in (city, country) if part)
            stations.append(
                {
                    "osmId": osm_id,
                    "title": name,
                    "aliases": aliases,
                    "subtitle": subtitle,
                    "countryCode": country_code.lower(),
                    "kind": "Nhà ga tàu",
                    "lat": coordinate[0],
                    "lng": coordinate[1],
                    "importance": 0.65,
                    "hasEn": bool(tags.get("name:en") or tags.get("int_name")),
                }
            )
            seen_ids.add(osm_id)
    return stations


def build_routes(osm: dict) -> list[dict]:
    routes = []
    for element in osm.get("elements", []):
        tags = element.get("tags", {})
        route_type = tags.get("route", "")
        title = osm_title(tags)
        if route_type not in ROUTE_TYPES or not (title or tags.get("ref")):
            continue
        station_ids = []
        for member in element.get("members", []):
            if member.get("role") in STOP_ROLES and member.get("type") in {"node", "way", "relation"}:
                station_ids.append(f"{member['type']}/{member['ref']}")
        routes.append(
            {
                "id": element["id"],
                "title": title or tags["ref"],
                "aliases": [tags["ref"]] if tags.get("ref") and tags["ref"] != title else [],
                "kind": "Tuyến tàu",
                "mode": route_type,
                "network": tags.get("network", ""),
                "operator": tags.get("operator", ""),
                "stationIds": list(dict.fromkeys(station_ids)),
            }
        )
    return routes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data"), help="Output directory")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    print("Downloading GeoNames country names and city gazetteer...")
    countries = country_names()
    cities = build_cities(countries)
    print(f"Prepared {len(cities):,} populated places")

    print("Downloading OurAirports...")
    airports = build_airports(countries)
    print(f"Prepared {len(airports):,} airports")

    station_query = (
        f'[out:json][timeout:300];('
        f'node["railway"~"^(station|halt)$"]["name"]{WORLD_BBOX};'
        f'way["railway"~"^(station|halt)$"]["name"]{WORLD_BBOX};'
        f'node["public_transport"="station"]["name"]{WORLD_BBOX};'
        f'way["public_transport"="station"]["name"]{WORLD_BBOX};'
        f'relation["public_transport"="station"]["name"]{WORLD_BBOX};'
        f');out tags center;'
    )
    print("Querying named OSM railway stations worldwide...")
    station_osm = query_overpass(station_query)
    stations = build_stations(station_osm)
    print(f"Prepared {len(stations):,} railway stations")

    route_query = (
        f'[out:json][timeout:300];'
        f'relation["route"~"^(train|subway|light_rail|tram)$"]["name"]{WORLD_BBOX};'
        f'out body;'
    )
    print("Querying named OSM rail route relations worldwide...")
    route_osm = query_overpass(route_query)
    routes = build_routes(route_osm)
    print(f"Prepared {len(routes):,} named routes")

    route_stops_query = (
        f'[out:json][timeout:300];'
        f'relation["route"~"^(train|subway|light_rail|tram)$"]["name"]{WORLD_BBOX}->.routes;'
        f'('
        f'node(r.routes)["railway"~"^(station|halt|tram_stop|stop|platform)$"]["name"];'
        f'way(r.routes)["railway"~"^(station|halt|tram_stop|stop|platform)$"]["name"];'
        f'node(r.routes)["public_transport"~"^(station|platform|stop_position)$"]["name"];'
        f'way(r.routes)["public_transport"~"^(station|platform|stop_position)$"]["name"];'
        f'relation(r.routes)["public_transport"="station"]["name"];'
        f');out tags center;'
    )
    print("Querying named OSM route stop and platform members...")
    route_stops_osm = query_overpass(route_stops_query)
    stations = build_stations(station_osm, route_stops_osm)
    print(f"Prepared {len(stations):,} railway stations and stops")

    write_json(args.output / "cities.json.gz", cities)
    write_json(args.output / "airports.json.gz", airports)
    write_json(args.output / "railway-stations.json.gz", stations)
    write_json(args.output / "railway-routes.json.gz", routes)
    metadata = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "cities": {"url": GEONAMES_CITIES_URL, "license": "CC BY 4.0"},
            "airports": {"url": OURAIRPORTS_URL, "license": "Public Domain"},
            "railway": {
                "url": "https://www.openstreetmap.org/",
                "license": "Open Data Commons Open Database License (ODbL)",
                "osmDataTimestamp": station_osm.get("osm3s", {}).get("timestamp_osm_base"),
                "routeDataTimestamp": route_osm.get("osm3s", {}).get("timestamp_osm_base"),
                "routeStopDataTimestamp": route_stops_osm.get("osm3s", {}).get("timestamp_osm_base"),
            },
        },
        "counts": {
            "cities": len(cities),
            "airports": len(airports),
            "railwayStations": len(stations),
            "railwayRoutes": len(routes),
        },
    }
    write_json(args.output / "metadata.json", metadata)


if __name__ == "__main__":
    main()
