# Cargamos las herramientas de Python para consultar y leer la respuesta de DailyMed.
import json
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

# Usamos las direcciones oficiales y pedimos una sola página de hasta 25 fichas.
API_URL = "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json"
LABEL_URL = "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm"
RESULT_LIMIT = 25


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
