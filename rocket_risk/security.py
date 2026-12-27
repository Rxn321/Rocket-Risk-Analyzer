"""Bound design imports and keep spreadsheet exports literal."""
from gzip import GzipFile
from io import BytesIO
from xml.etree.ElementTree import tostring, ParseError
from zipfile import ZipFile, BadZipFile, ZIP_DEFLATED, ZIP_STORED
from zlib import error as CompressionError

from defusedxml import ElementTree
from defusedxml.common import DefusedXmlException

MAX_UPLOAD = 10 * 1024**2
MAX_XML = 32 * 1024**2


def _read_design(data):
    if data.startswith(b"PK"):
        with ZipFile(BytesIO(data)) as archive:
            designs = [entry for entry in archive.infolist() if entry.filename == "rocket.ork"]
            if len(designs) != 1:
                raise ValueError("Expected one rocket.ork in the design archive.")
            entry = designs[0]
            if (entry.file_size > MAX_XML or entry.flag_bits & 1
                    or entry.compress_type not in (ZIP_STORED, ZIP_DEFLATED)):
                raise ValueError("Unsupported or oversized design archive.")
            # Never extract attachments or pass the original archive to Java.
            with archive.open(entry) as source:
                return source.read(MAX_XML + 1)
    if data.startswith(b"\x1f\x8b"):
        with GzipFile(fileobj=BytesIO(data)) as source:
            return source.read(MAX_XML + 1)
    return data


def design_xml(data):
    if len(data) > MAX_UPLOAD:
        raise ValueError("Design exceeds the 10 MiB upload limit.")
    try:
        xml = _read_design(data)
        if len(xml) > MAX_XML:
            raise ValueError("Expanded design exceeds 32 MiB.")
        depth = elements = 0
        for event, node in ElementTree.iterparse(
                BytesIO(xml), events=("start", "end"), forbid_dtd=True):
            if event == "start":
                depth += 1
                elements += 1
                if depth > 128 or elements > 250_000:
                    raise ValueError("Design exceeds XML complexity limits.")
                if node.tag.lower() in ("extension", "listener"):
                    raise ValueError("Remove simulation extensions and listeners before importing.")
            else:
                depth -= 1
    except (BadZipFile, EOFError, OSError, ParseError, DefusedXmlException, LookupError,
            CompressionError) as exc:
        raise ValueError("Invalid or unsupported OpenRocket document.") from exc
    if node.tag != "openrocket" or node.find("rocket") is None:
        raise ValueError("Expected an OpenRocket design.")
    return tostring(node, encoding="utf-8", xml_declaration=True)


def _literal(value):
    if isinstance(value, str) and value.lstrip().lstrip("\ufeff").lstrip().startswith(
            ("=", "+", "-", "@", "＝", "＋", "－", "＠")):
        return "'" + value
    return value


def spreadsheet_csv(frame, *, index=False):
    safe = frame.map(_literal)
    if index:
        safe.index = safe.index.map(_literal)
    return safe.to_csv(index=index)
