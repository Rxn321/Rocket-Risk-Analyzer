import csv
import gzip
import unittest
from io import BytesIO, StringIO
from unittest.mock import patch
from zipfile import ZipFile

import pandas as pd
from PIL import Image

from rocket_risk import engine, security, tiles


class SecurityTests(unittest.TestCase):
    def test_design_formats(self):
        xml = b"<openrocket><rocket/></openrocket>"
        archive = BytesIO()
        with ZipFile(archive, "w") as z:
            z.writestr("rocket.ork", xml)
            z.writestr("decals/logo.png", b"unused")
        for data in (xml, gzip.compress(xml), archive.getvalue()):
            self.assertEqual(security.design_xml(data), security.design_xml(xml))

    def test_invalid_designs(self):
        for data in (b"PK", b"<other/>", b"<!DOCTYPE openrocket><openrocket><rocket/></openrocket>",
                     b"<openrocket><rocket/><extension/></openrocket>"):
            with self.assertRaises(ValueError):
                security.design_xml(data)
        with patch.object(security, "MAX_UPLOAD", 1), self.assertRaises(ValueError):
            security.design_xml(b"xx")
        with patch.object(security, "MAX_XML", 8), self.assertRaises(ValueError):
            security.design_xml(gzip.compress(b"<openrocket><rocket/></openrocket>"))

    def test_csv(self):
        frame = pd.DataFrame({"name": [" =text", "@name"], "distance": [-2, 3]},
                             index=["+run", "second"])
        rows = list(csv.reader(StringIO(security.spreadsheet_csv(frame, index=True))))
        self.assertEqual(rows[1], ["'+run", "' =text", "-2"])
        self.assertEqual(rows[2], ["second", "'@name", "3"])
        self.assertEqual(frame.index[0], "+run")

    def test_trial_limit(self):
        with self.assertRaises(ValueError):
            next(engine.flights(None, engine.MAX_TRIALS + 1, 0, 1, 42))

    @patch("rocket_risk.tiles.requests.get")
    def test_tiles(self, get):
        response = get.return_value.__enter__.return_value
        response.headers = {}
        response.status_code = 302
        with self.assertRaises(ValueError):
            tiles.fetch(1, 0, 0)
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
        response.status_code = 200
        response.iter_content.return_value = [b"x" * (1024**2 + 1)]
        with self.assertRaises(ValueError):
            tiles.fetch(1, 0, 0)
        buffer = BytesIO()
        Image.new("RGB", (256, 256)).save(buffer, "JPEG")
        response.iter_content.return_value = [buffer.getvalue()]
        self.assertEqual(tiles.fetch(1, 0, 0).size, (256, 256))
        tiles.fetch.cache_clear()
        with self.assertRaises(ValueError):
            tiles.mosaic(0, 0, 1e10)


if __name__ == "__main__":
    unittest.main()
