"""Local nearest-place lookup, independent of satellite tile access."""
from functools import lru_cache

import numpy as np
from geonamescache import GeonamesCache


@lru_cache(maxsize=1)
def places():
    db = GeonamesCache(min_city_population=1000)
    countries = db.get_countries()
    cities = db.get_cities().values()
    coords = np.radians([(c["latitude"], c["longitude"]) for c in cities])
    labels = [(c["name"], countries.get(c["countrycode"], {}).get("name", c["countrycode"]))
              for c in cities]
    return coords, labels


def nearest(lat, lon):
    coords, labels = places()
    phi, lam = np.radians([lat, lon])
    a = (np.sin((coords[:, 0] - phi) / 2)**2 +
         np.cos(phi)*np.cos(coords[:, 0])*np.sin((coords[:, 1] - lam) / 2)**2)
    i = int(np.argmin(a))
    distance = 12742.0176 * np.arcsin(np.sqrt(np.clip(a[i], 0, 1)))
    return *labels[i], float(distance)


def coordinates(lat, lon):
    return (f"{abs(lat):.6f}° {'S' if lat < 0 else 'N'}  ·  "
            f"{abs(lon):.6f}° {'W' if lon < 0 else 'E'}")
