# Offline dataset sources

The `.json.gz` files in this directory are gzip-compressed JSON snapshots
served by the same origin as the app. The browser decompresses and searches
these files locally, so bundled places remain available offline. When online,
users can optionally request additional place results by pressing the search
button. Dataset files are parsed in batches while streaming; the app does not
write a second expanded copy to persistent storage. The service worker keeps
the compressed files for offline use, and parsed search records live in memory
only while the app is open.

## Sources and licenses

- `cities.json.gz` is derived from the GeoNames `cities500` global extract.
  GeoNames data is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Attribution: [GeoNames](https://www.geonames.org/).
- `airports.json.gz` is derived from the [OurAirports airport dataset](https://ourairports.com/data/),
  released into the public domain.
- `railway-stations.json.gz` and `railway-routes.json.gz` are derived from
  [OpenStreetMap](https://www.openstreetmap.org/) and licensed under the
  [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/).
  Attribution: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
  These railway extracts form part of an adapted OSM database and are made
  available under ODbL.
- The app bundles [Leaflet 1.9.4](https://leafletjs.com/) under the
  [2-Clause BSD License](https://github.com/Leaflet/Leaflet/blob/main/LICENSE).
- Optional online place results are requested from
  [Nominatim](https://nominatim.openstreetmap.org/), using OpenStreetMap data
  under ODbL. Results are fetched only after an explicit search-button click,
  never as-you-type, with at least one second between requests per app tab,
  a persistent 30-day cache of up to 30 searches, and a 10-second timeout.
  The URL can be changed in the app to another Nominatim-compatible service
  without updating the code. Use is subject to the
  [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/);
  the public service is not guaranteed, and its one-request-per-second limit
  applies across all users of this website, which this static app cannot
  enforce globally. Use the public service only at moderate traffic; switch
  to an appropriate provider if usage grows. The offline snapshots remain
  the fallback. Queries are sent to the selected provider; don't enter personal
  or confidential data. When changing providers, verify that provider's license,
  attribution, and usage policy.
- The MIT license at the repository root applies only to project-authored code.
  Full CC BY 4.0 and ODbL 1.0 license texts are in `../licenses/`; Leaflet's
  full BSD 2-Clause license is in `../vendor/leaflet/LICENSE`. See
  `../THIRD_PARTY_NOTICES.md` for scope and attribution details.

## Coverage and limits

These are open-data snapshots, not a guarantee that every named place,
airport, station, or service worldwide is present or current:

- GeoNames `cities500` includes populated places with a population above 500
  or administrative-seat status; it is not an exhaustive list of every
  settlement.
- OurAirports includes its listed large, medium, and small airport records
  with usable coordinates.
- OSM coverage varies by region. Railway stations include named station/halt,
  public-transport station, and named stop/platform features used as members
  of named train, subway, light-rail, and tram route relations. Route geometry,
  timetables, and untagged routes are not included.
- The data is stored locally for offline searching. The base map still uses
  online OpenStreetMap tiles and therefore requires a network connection.
  Open the app while online and reload it once after the service worker has
  installed to ensure the data files are cached for subsequent offline use; the
  map background and online search will be unavailable offline.

Regenerate the snapshots with Python 3 (standard library only):

```powershell
python scripts\build_datasets.py
```

The generator records generation time, source links, OSM snapshot timestamps,
and record counts in `metadata.json`.
