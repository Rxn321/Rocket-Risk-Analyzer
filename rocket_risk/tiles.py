"""Fetch a bounded Web Mercator image for the local SVG map."""
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
from io import BytesIO
from math import asinh, cos, floor, log2, pi, radians, tan

from PIL import Image
import requests

SATELLITE_URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"


@lru_cache(maxsize=96)
def fetch(z, x, y):
    url = SATELLITE_URL.format(z=z, x=x, y=y)
    response = requests.get(url, timeout=(3, 5))
    response.raise_for_status()
    image = Image.open(BytesIO(response.content))
    if image.size != (256, 256):
        raise ValueError("Unexpected map tile dimensions")
    return image.convert("RGB")


def mosaic(lat, lon, extent):
    # Centre a square over the launch site. The local axes are east/north metres.
    span = 2*pi*6371008.8*cos(radians(lat))
    zoom = max(0, min(18, floor(log2(span / extent))))
    n = 2**zoom
    tile_m = span / n
    cx = (lon+180)/360*n
    cy = (1-asinh(tan(radians(lat)))/pi)*n/2
    left, top = floor(cx-extent/tile_m), floor(cy-extent/tile_m)
    cols = floor(cx+extent/tile_m)-left+1
    rows = floor(cy+extent/tile_m)-top+1
    image = Image.new("RGB", (256*cols, 256*rows), "#28394b")
    missing = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        jobs = {(i,j): pool.submit(fetch, zoom, (left+i)%n, top+j)
                for i in range(cols) for j in range(rows) if 0 <= top+j < n}
        for (i,j), job in jobs.items():
            try:
                image.paste(job.result(), (256*i, 256*j))
            except (requests.RequestException, OSError, ValueError):
                missing += 1
    missing += cols*rows - len(jobs)
    layer = dict(source=image, xref="x", yref="y", x=(left-cx)*tile_m,
                 y=(cy-top)*tile_m, sizex=cols*tile_m, sizey=rows*tile_m,
                 sizing="stretch", layer="below")
    return layer, missing, cols*rows
