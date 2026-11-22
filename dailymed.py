# Cargamos las herramientas de Python para consultar y leer la respuesta de DailyMed.
import json
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen
from uuid import UUID
from xml.etree import ElementTree

# Usamos las direcciones oficiales y pedimos una sola página de hasta 25 fichas.
SPL_URL = "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls"
API_URL = f"{SPL_URL}.json"
LABEL_URL = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm"
RESULT_LIMIT = 25

# Los códigos de la FDA identifican los apartados aunque sus títulos cambien.
SPL_NAMESPACE = {"spl": "urn:hl7-org:v3"}
SECTION_GROUPS = {
    "34067-9": "uses",
    "34070-3": "avoid",
    "50570-1": "avoid",
    "34066-1": "warnings",
    "34071-1": "warnings",
    "43685-7": "warnings",
    "50566-9": "warnings",
    "50565-1": "warnings",
    "34072-9": "precautions",
    "50567-7": "precautions",
    "50568-5": "precautions",
    "50569-3": "precautions",
    "53414-9": "precautions",
}
TEXT_BLOCKS = {"paragraph", "item", "tr", "br", "caption"}


def search_labels(drug_name, page=1):
    # Preparamos los parámetros para que los espacios y otros caracteres viajen bien.
    query = urlencode({"drug_name": drug_name, "pagesize": RESULT_LIMIT, "page": page})
    try:
        with urlopen(f"{API_URL}?{query}", timeout=10) as response:
            payload = json.load(response)
    except HTTPError as error:
        # DailyMed puede devolver 404 cuando la consulta no encuentra fichas.
        if error.code == 404 and page == 1:
            return [], 0
        raise

    # De cada ficha tomamos su nombre oficial y armamos el enlace con su identificador.
    labels = [
        (record["title"], f"{LABEL_URL}?{urlencode({'setid': record['setid']})}")
        for record in payload["data"][:RESULT_LIMIT]
    ]
    total_pages = int(payload["metadata"]["total_pages"]) if labels else 0
    return labels, total_pages


def _text_lines(element):
    # Separamos los párrafos y las filas del XML para que el texto sea legible.
    yield element.text or ""
    for child in element:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag in TEXT_BLOCKS:
            yield "\n"
        yield from _text_lines(child)
        if tag in TEXT_BLOCKS:
            yield "\n"
        elif tag in {"td", "th"}:
            yield " | "
        yield child.tail or ""


def _read_sections(section, groups, parent_group=None):
    # Leemos el apartado y sus hijos. Una subsección puede tener su propio grupo.
    code = section.find("spl:code", SPL_NAMESPACE)
    group = SECTION_GROUPS.get(code.get("code"), parent_group) if code is not None else parent_group
    title = section.find("spl:title", SPL_NAMESPACE)
    text = section.find("spl:text", SPL_NAMESPACE)
    if group and text is not None:
        lines = [" ".join(line.split()) for line in "".join(_text_lines(text)).splitlines()]
        body = "\n\n".join(line for line in lines if line)
        if body:
            heading = "".join(title.itertext()).strip() if title is not None else ""
            groups.setdefault(group, []).append((heading, body))

    # Buscamos también apartados dentro de encabezados de venta libre y con receta.
    for child in section.findall("spl:component/spl:section", SPL_NAMESPACE):
        _read_sections(child, groups, group)


def fetch_label_sections(label_url):
    # Extraemos el identificador y consultamos solo la dirección fija de la API.
    set_id = UUID(parse_qs(urlsplit(label_url).query)["setid"][0])
    with urlopen(f"{SPL_URL}/{set_id}.xml", timeout=10) as response:
        root = ElementTree.parse(response).getroot()

    # Leemos los apartados de la ficha completa para evitar duplicar los destacados.
    sections = root.findall("spl:component/spl:structuredBody/spl:component/spl:section", SPL_NAMESPACE)
    groups = {}
    for section in sections:
        _read_sections(section, groups)
    return groups
