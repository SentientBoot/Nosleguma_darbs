"""OpenAPI apraksts trīs GET darbību importēšanai MCPCore."""


def atsauce(nosaukums):
    return {"$ref": "#/components/schemas/" + nosaukums}


def atbilde(nosaukums):
    return {"description": "Rezultāts; atrasts=false nozīmē, ka atbilstoša ieraksta nav.",
            "content": {"application/json": {"schema": atsauce(nosaukums)}}}


def atbildes(nosaukums):
    return {
        "200": atbilde(nosaukums),
        "400": {"description": "Nederīgi ievades parametri.", "content": {"application/json": {"schema": atsauce("Kluda")}}},
        "503": {"description": "Dati īslaicīgi nav pieejami.", "content": {"application/json": {"schema": atsauce("Kluda")}}},
    }


def objekts(lauki):
    return {"type": "object", "required": list(lauki), "properties": lauki, "additionalProperties": False}


def izveidot_openapi_aprakstu(servera_adrese):
    skaits = {"type": "integer", "minimum": 0}
    teksts = {"type": "string"}
    inventars = {"type": "string", "minLength": 3, "maxLength": 40, "pattern": "^[A-Za-z0-9][A-Za-z0-9-]{2,39}$"}
    statuss = {"type": "string", "enum": ["pieejams", "aiznemts"]}
    kopigs = {"atrasts": {"type": "boolean"}, "pazinojums": teksts}
    veida_lauki = {
        "id": {"type": "integer", "minimum": 1},
        "nosaukums": teksts, "razotajs": teksts, "modelis": teksts, "kategorija": teksts,
    }
    pieejamibas_lauki = {"kopa": skaits, "brivi": skaits, "aiznemti": skaits}
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "Instrumentu aprites datu nolasīšana",
            "version": "1.0.0",
            "description": "Trīs darbības kopīgās mājaslapas datubāzes nolasīšanai. Dati ir izdomāti. Šīs darbības datus nemaina.",
        },
        "servers": [{"url": servera_adrese}],
        "security": [],
        "paths": {
            "/api/instrumenti": {"get": {
                "operationId": "meklet_instrumentus",
                "summary": "Meklēt instrumentus pēc frāzes un atrast to veidu ID.",
                "description": "Lieto, ja jāatrod instruments pēc nosaukuma, modeļa, ražotāja vai inventāra numura. Vārdu secībai, reģistram un diakritiskajām zīmēm nav nozīmes. ID izmanto instrumenta_pieejamiba rīkā. Tikai nolasīšana; ja nav rezultātu, atrasts=false un saraksts ir tukšs.",
                "parameters": [
                    {"name": "fraze", "in": "query", "required": False, "description": "Meklēšanas frāze. Tukša vērtība atlasa visus instrumentu veidus.", "schema": {"type": "string", "maxLength": 200, "default": ""}},
                    {"name": "tikai_brivie", "in": "query", "required": False, "description": "true atlasa tikai veidus, kam ir vismaz viens brīvs eksemplārs.", "schema": {"type": "boolean", "default": False}},
                    {"name": "limits", "in": "query", "required": False, "description": "Atgriežamo instrumentu veidu maksimālais skaits. Ja rezultātu ir vairāk, precizē frāzi.", "schema": {"type": "integer", "minimum": 1, "maximum": 50, "default": 20}},
                ],
                "responses": atbildes("MeklesanasAtbilde"),
            }},
            "/api/instrumenti/{veida_id}/pieejamiba": {"get": {
                "operationId": "instrumenta_pieejamiba",
                "summary": "Pārbaudīt instrumenta veida brīvos un aizņemtos eksemplārus.",
                "description": "Lieto, ja jānoskaidro, cik viena instrumenta veida eksemplāru ir brīvi vai aizņemti un kādi ir to inventāra numuri. veida_id iegūsti ar meklet_instrumentus. Tikai nolasīšana; nezināmam ID atrasts=false.",
                "parameters": [{"name": "veida_id", "in": "path", "required": True, "description": "Instrumenta veida ID no meklēšanas rezultāta.", "schema": {"type": "integer", "minimum": 1, "maximum": 2147483647}}],
                "responses": atbildes("PieejamibasAtbilde"),
            }},
            "/api/eksemplari/{inventara_numurs}/lietotajs": {"get": {
                "operationId": "eksemplara_lietotajs",
                "summary": "Noskaidrot, kurš darbinieks pašlaik izmanto konkrētu eksemplāru.",
                "description": "Lieto jautājumam par konkrēta inventāra numura pašreizējo lietotāju. Atgriež tikai darbinieka publiski redzamo vārdu. Brīvam eksemplāram darbinieks=null; nezināmam numuram atrasts=false. Tikai nolasīšana.",
                "parameters": [{"name": "inventara_numurs", "in": "path", "required": True, "description": "Eksemplāra inventāra numurs. Mazos burtus pieņem un pārvērš par lielajiem.", "schema": inventars}],
                "responses": atbildes("LietotajaAtbilde"),
            }},
        },
        "components": {"schemas": {
            "Kluda": objekts({"kluda": teksts}),
            "InstrumentaVeids": objekts(veida_lauki),
            "Pieejamiba": objekts(pieejamibas_lauki),
            "MeklesanasIeraksts": objekts({**veida_lauki, "pieejamiba": atsauce("Pieejamiba")}),
            "MeklesanasAtbilde": objekts({
                **kopigs, "veidu_skaits": skaits, "atgriezti": skaits, "limits": {"type": "integer", "minimum": 1, "maximum": 50},
                "instrumenti": {"type": "array", "items": atsauce("MeklesanasIeraksts")},
            }),
            "PieejamibasAtbilde": objekts({
                **kopigs,
                "instruments": {**objekts(veida_lauki), "nullable": True},
                "pieejamiba": {**objekts(pieejamibas_lauki), "nullable": True},
                "eksemplari": {"type": "array", "items": objekts({"inventara_numurs": inventars, "statuss": statuss})},
            }),
            "LietotajaAtbilde": objekts({
                **kopigs,
                "eksemplars": {**objekts({"inventara_numurs": inventars, "instruments": atsauce("InstrumentaVeids")}), "nullable": True},
                "statuss": {"type": "string", "enum": ["pieejams", "aiznemts", None], "nullable": True},
                "darbinieks": {"type": "string", "nullable": True},
            }),
        }},
    }
