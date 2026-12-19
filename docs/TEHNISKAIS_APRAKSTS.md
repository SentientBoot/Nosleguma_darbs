# Instrumentu aprites uzskaites sistēma — tehniskais apraksts

Sagatavots 2026. gada 19. decembrī. Aprakstīta lietotnes koda versija `9744818` (`11_majaslapas_dizains`) un tās izvietojums Render. Pārbaužu rezultāti attiecas uz dokumentā norādīto pārbaudes brīdi.

## 1. Mērķis un pieejamās saites

Sistēma ļauj atrast instrumentu, apskatīt pieejamos eksemplārus un noskaidrot, kurš darbinieks izmanto konkrēto eksemplāru. Darbinieks savā kontā var paņemt brīvu eksemplāru un atgriezt savu instrumentu. Administrators papildina instrumentu katalogu. Projekts izmanto izdomātus demonstrācijas datus.

| Resurss | Adrese |
| --- | --- |
| Mājaslapa | [Instrumentu aprites sistēma](https://instrumentu-aprite-lwui.onrender.com) |
| Pirmkods un versiju vēsture | [GitHub repozitorijs](https://github.com/SentientBoot/Nosleguma_darbs) |
| MCP pieslēgums | [MCPCore MCP adrese](https://instrumentu-aprite.mcpcore.io/mcp) |
| API tehniskā specifikācija | [OpenAPI JSON](https://instrumentu-aprite-lwui.onrender.com/openapi.json) |
| Lietotnes gatavības pārbaude | [Health pārbaude](https://instrumentu-aprite-lwui.onrender.com/health) |

MCP adrese paredzēta MCP klientam; atverot to pārlūkā, nav jāparādās mājaslapai. MCP pārbaude veikta ar ChatGPT, saņemot pasniedzēja atļauju izmantot to Claude vietā.

## 2. Sistēmas uzbūve

```mermaid
flowchart LR
    Browser["Lietotāja pārlūks"] <-->|HTTPS| Web["HTML lapas un veidlapas"]
    ChatGPT["ChatGPT — MCP klients"] <-->|"MCP pār HTTPS"| MCPCore["MCPCore — MCP serveris"]
    MCPCore -->|"HTTPS: trīs GET rīki"| API["Publiskais lasīšanas API"]
    subgraph RenderWeb["Viena Flask lietotne Render / Waitress"]
        Web
        API
        Logic["SQLAlchemy un aprites noteikumi"]
        Web <--> Logic
        API --> Logic
    end
    Logic <-->|"Privātais savienojums"| DB[("Render PostgreSQL")]
```

Flask apstrādā gan mājaslapas, gan API pieprasījumus. Abas daļas lasa vienas PostgreSQL datubāzes tabulas un izmanto kopīgos pieejamības aprēķinus. Tādēļ mājaslapā paņemts instruments nākamajā MCP pieprasījumā ir aizņemts. ChatGPT pats neveido SQL vaicājumus un nesaņem datubāzes pieslēguma datus.

MCPCore nodrošina MCP protokolu un pārvērš trīs rīku izsaukumus par HTTP GET pieprasījumiem mūsu API. Repozitorijā atrodas Flask API un tā OpenAPI apraksts; MCP protokola serveris ir konfigurēts MCPCore platformā. Šī ir divu pakalpojumu integrācija. MCP rīki tikai lasa datus. Instrumentu paņemšana, atgriešana un kataloga pārvaldība notiek mājaslapā pēc pieteikšanās.

Lokālai izstrādei tiek izmantots atsevišķs SQLite fails `instance/instrumenti.db`. Tas nav publiskās PostgreSQL datubāzes koplietojams fails, un izmaiņas starp abām vidēm automātiski nesinhronizējas.

## 3. Tehnoloģijas un programmas daļas

Render konfigurācijā norādīts Python 3.13. Lokālās pārbaudes veiktas arī ar Python 3.15.2. Bibliotēku versijas ir fiksētas [requirements.txt](../requirements.txt).

| Tehnoloģija | Versija | Uzdevums |
| --- | --- | --- |
| Flask | 3.1.3 | Maršruti, veidlapu apstrāde, Jinja HTML veidnes |
| Flask-SQLAlchemy / SQLAlchemy | 3.1.1 / 2.0.59 | Tabulu modeļi, datu atlase un transakcijas |
| Flask-Login | 0.6.3 | Pieteikšanās sesijas un aizsargātās lapas |
| Flask-WTF | 1.3.0 | CSRF aizsardzība veidlapām |
| python-dotenv | 1.2.4 | Privāto lokālo iestatījumu ielāde |
| pg8000 | 1.31.8 | PostgreSQL savienojuma draiveris |
| Waitress | 3.0.2 | Python lietotnes HTTP serveris |
| PostgreSQL / SQLite | 18 / Python nodrošinātā versija | Publiskā / lokālā SQL datubāze |
| HTML, CSS, JavaScript | — | Lietotāja saskarne un eksemplāra izvēles logs |

| Fails vai mape | Atbildība |
| --- | --- |
| [app.py](../app.py), [server.py](../server.py) | Lietotnes izveide, galvenās lapas, gatavības pārbaude un servera palaišana |
| [datubaze.py](../datubaze.py), [sakumdati.py](../sakumdati.py) | Četri tabulu modeļi un izdomātais sākuma katalogs |
| [autentifikacija.py](../autentifikacija.py) | Pieteikšanās, iziešana, kontu izveides komanda un lomu pārbaudes |
| [aprite.py](../aprite.py), [parvaldiba.py](../parvaldiba.py) | Paņemšana, atgriešana un administratora darbības |
| [meklesana.py](../meklesana.py), [noformejums.py](../noformejums.py) | Meklēšana, kategoriju nosaukumi un attēlu izvēle |
| [api.py](../api.py), [openapi.py](../openapi.py) | Publiskie GET galapunkti un OpenAPI 3.0.3 shēma |
| [iestatijumi.py](../iestatijumi.py), [parnest_datus.py](../parnest_datus.py) | Vides konfigurācija un vienreizēja datu pārnese |
| [render.yaml](../render.yaml), [.python-version](../.python-version) | Render resursu deklarācija un Python versija |
| [templates](../templates), [static](../static) | HTML veidnes, stili, JavaScript un septiņas WebP ilustrācijas |
| [tests](../tests) | API, aprites, administratora darbību un izvietošanas pārbaudes |

## 4. Lietotāju lomas un saskarne

Viesis var apskatīt katalogu un detaļas, meklēt pēc frāzes, izvēlēties kategoriju un atlasīt tikai brīvus instrumentus. Pieejamības kopsavilkumi un instrumentu kartītes redzamas sākumlapā. Inventāra numuri atrodas detalizētajā skatā un eksemplāra izvēles logā.

Darbinieks pēc pieteikšanās var paņemt izvēlētu brīvu eksemplāru. Sadaļā “Mani instrumenti” redzami viņa aktīvie izsniegumi, instrumentu attēli un atgriešanas pogas. Atgriezt iespējams tikai savu izsniegumu. Šis ierobežojums attiecas arī uz administratoru.

Administrators papildus izveido un labo instrumentu veidus un pievieno tiem eksemplārus. Kontu izveide notiek ar privātu komandrindas dialogu; publiskas pašreģistrācijas nav.

Gaišajā saskarnē instrumenti sakārtoti kategoriju blokos. Zaļš apzīmē pieejamību, dzintara krāsa — aizņemtību; statuss norādīts arī tekstā. Ilustrācijas ir ģenerēti instrumentu attēli, nevis konkrētā inventāra fotogrāfijas. Tās glabājas projektā un tiek izvēlētas pēc instrumenta nosaukuma. Neatpazītam instrumentam parādās viettura ikona. JavaScript atver eksemplāru izvēles logu; bez JavaScript pieejams pilnais detaļu skats.

## 5. SQL datubāzes modelis

```mermaid
erDiagram
    instrumentu_veidi ||--o{ instrumentu_eksemplari : ietver
    instrumentu_eksemplari ||--o{ izsniegsanas : ir_izsniegts
    darbinieki ||--o{ izsniegsanas : sanem
    instrumentu_veidi {
        int id PK
        string nosaukums
        string razotajs
        string modelis
        string kategorija
        text apraksts
    }
    instrumentu_eksemplari {
        int id PK
        string inventara_numurs UK
        int veida_id FK
    }
    darbinieki {
        int id PK
        string lietotajvards UK
        string vards
        string paroles_jaucejvertiba
        boolean ir_administrators
    }
    izsniegsanas {
        int id PK
        int eksemplara_id FK
        int darbinieka_id FK
        datetime panemsanas_laiks
        datetime atgriesanas_laiks
    }
```

Instrumenta veids ir, piemēram, viena modeļa urbjmašīna; eksemplārs ir konkrēta fiziska vienība ar unikālu inventāra numuru. Katrs izsniegums saista vienu eksemplāru ar vienu darbinieku. Izsniegumu saglabā arī pēc atgriešanas.

| Tabula | Galvenie ierobežojumi |
| --- | --- |
| `instrumentu_veidi` | Nosaukums līdz 120, ražotājs līdz 80, modelis līdz 100 un kategorija līdz 80 rakstzīmēm; obligāti lauki. Apraksts glabājas teksta laukā. |
| `instrumentu_eksemplari` | Obligāts, visā tabulā unikāls inventāra numurs līdz 40 rakstzīmēm un obligāta saite uz instrumenta veidu. |
| `darbinieki` | Unikāls pieteikšanās identifikators līdz 80 rakstzīmēm, publiski rādāmais nosaukums līdz 120 rakstzīmēm, paroles jaucējvērtība un administratora pazīme. |
| `izsniegsanas` | Obligātas saites uz eksemplāru un darbinieku, paņemšanas laiks, neobligāts atgriešanas laiks. Atgriešanas laiks nevar būt pirms paņemšanas laika. |

Neatgrieztam izsniegumam `atgriesanas_laiks` ir `NULL`. Daļējais unikālais indekss `viena_aktiva_izsniegsana` nodrošina, ka vienam eksemplāram ir ne vairāk kā viens aktīvs izsniegums. Tas aizsargā arī pret diviem vienlaicīgiem paņemšanas pieprasījumiem. Datumi tiek veidoti UTC; pārnese normalizē arī SQLite datumus.

Ārējām atslēgām izmantots `ON DELETE RESTRICT`, lai nevarētu izdzēst saistītu ierakstu un pazaudēt vēstures saites. SQLite savienojumos ārējo atslēgu pārbaude tiek ieslēgta. Atsevišķs maināms statusa lauks netiek glabāts: aizņemtību iegūst no aktīvajiem izsniegumiem, brīvo skaitu — no kopskaita un aizņemto skaita starpības.

## 6. Validācija un piekļuves aizsardzība

Pārbaudes darbojas serverī, arī ja pārlūkā apiet HTML ierobežojumus.

| Situācija | Servera rīcība |
| --- | --- |
| Nav obligātā instrumenta nosaukuma vai pārsniegts lauka garums | Noraida saglabāšanu un parāda kļūdu pie lauka; nederīgam formas saturam HTTP 400. Aprakstam atļautas līdz 2000 rakstzīmēm. |
| Nederīgs vai jau izmantots inventāra numurs | Pieņem 3–40 lielos latīņu burtus, ciparus un defises, ar burtu vai ciparu sākumā; dublikātu noraida arī datubāzes unikālais ierobežojums. |
| Instruments jau paņemts | Neizveido otru aktīvu izsniegumu, atsauc neveiksmīgo transakciju un parāda paziņojumu. |
| Mēģina atgriezt cita darbinieka instrumentu | Pārbauda sesijas lietotāju un atgriež HTTP 403. Darbinieka identitāti neņem no iesūtītas formas vērtības. |
| API saņem nederīgu ID, pārāk garu frāzi vai nezināmu/atkārtotu parametru | Atgriež JSON kļūdu ar HTTP 400. Datubāzes kļūmes gadījumā — vispārīgu HTTP 503 atbildi. |

Paroles netiek glabātas atklātā tekstā: kods izmanto Werkzeug paroles jaucējvērtības izveidi un pārbaudi. Konta izveidē paroles garums ir 12–128 rakstzīmes. Pierakstīšanās kļūda neatklāj, kurš no ievadītajiem datiem bijis nepareizs.

Izmaiņu POST pieprasījumiem nepieciešams CSRF tokens un atbilstoša pieteikšanās/loma. Sesijas sīkdatnei iestatīts `HttpOnly`, `SameSite=Lax` un publiskajā vidē `Secure`; sesijas ilgums ir astoņas stundas. Atbildēm iestatīts `Cache-Control: no-store`, `X-Content-Type-Options: nosniff` un `X-Frame-Options: DENY`. Pieprasījuma izmēra ierobežojums ir 64 KiB.

Publiskais API atgriež tikai kodā uzskaitītus kataloga, pieejamības un publiskā darbinieka nosaukuma laukus. Pieteikšanās identifikatori, paroles, to jaucējvērtības un administratora pazīmes netiek eksportētas. Demonstrācijā publiskie nosaukumi ir izdomāti.

## 7. MCP rīki un API

Visiem trim rīkiem ir lasīšanas darbības apraksts, tipizēti parametri un skaidra atbilde, ja nekas nav atrasts. Publiskajam lasīšanas API un šim MCP pieslēgumam autentifikācija nav vajadzīga.

| Rīks un lietojums | Parametri | API ceļš un rezultāts |
| --- | --- | --- |
| `meklet_instrumentus` — atrast instrumentu veidus pēc frāzes un iegūt veida ID | `fraze`: neobligāta, līdz 200 rakstzīmēm; `tikai_brivie`: noklusēti `false`; `limits`: 1–50, noklusēti 20 | `GET /api/instrumenti`. Atgriež `atrasts`, `pazinojums`, `veidu_skaits`, `atgriezti`, `limits` un `instrumenti` ar ID, nosaukumu, ražotāju, modeli, kategoriju un pieejamības skaitu. |
| `instrumenta_pieejamiba` — noskaidrot konkrētā veida brīvos un aizņemtos eksemplārus | Obligāts `veida_id`: vesels skaitlis no 1 līdz 2147483647 | `GET /api/instrumenti/{veida_id}/pieejamiba`. Atgriež instrumenta datus, `pieejamiba` (`kopa`, `brivi`, `aiznemti`) un eksemplāru inventāra numurus ar statusu. |
| `eksemplara_lietotajs` — noskaidrot, kurš pašlaik izmanto konkrēto eksemplāru | Obligāts `inventara_numurs`: 3–40 rakstzīmes atbilstoši inventāra numura noteikumiem | `GET /api/eksemplari/{inventara_numurs}/lietotajs`. Atgriež eksemplāra un instrumenta datus, `statuss` un publisko `darbinieks` nosaukumu; brīvam instrumentam šis lauks ir `null`. |

Meklēšana salīdzina vārdus nosaukumā, ražotājā, modelī, kategorijā, aprakstā un inventāra numuros. Tā nešķiro lielos/mazos burtus un diakritiskās zīmes. Jāatrodas visiem meklētajiem vārdiem, bet to secība nav būtiska.

Derīgam vaicājumam bez rezultāta atgriežas HTTP 200 ar `atrasts: false`, skaidru `pazinojums` un tukšu sarakstu vai `null` laukiem. Tas atšķiras no nederīga pieprasījuma HTTP 400. Rezultāta neatrašana nav transporta kļūda.

### MCP pieslēguma izveide

MCPCore izveidots publisks serveris kategorijā “Data & Database”. Ar “Import from OpenAPI” importēti tikai šie trīs GET galapunkti. `operationId` kļūst par rīka nosaukumu, bet specifikācija nosaka parametrus un darbības aprakstu. Importā izvēlēta pilnas atbildes atgriešana. Šādu importu atbalsta [MCPCore dokumentācija](https://mcpcore.io/blog/openapi-to-mcp-server).

Sākotnējā importā URL lejupielāde MCPCore neizdevās; tika augšupielādēts tas pats publiski iegūtais OpenAPI JSON fails. API adrese ir norādīta specifikācijas `servers` laukā. MCP serverim konfigurēts 60 pieprasījumu minūtē ierobežojums.

ChatGPT pievienots pielāgotais MCP serveris ar tabulā norādīto MCP adresi un bez autentifikācijas. Pārbaudē izpildītas reālas MCP `initialize`, `tools/list` un `tools/call` darbības, ne tikai parasta HTTP API pārbaude. Trīs rīki norādīti kā lasīšanas rīki. Klienta pieslēguma iespējas un izvēļņu nosaukumi var mainīties; skatīt [ChatGPT palīdzību](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).

## 8. Lokālā palaišana

Nepieciešams Python; izvietojumam atbilstošā izvēle ir Python 3.13. PowerShell komandas izpilda projekta saknes mapē:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe iestatijumi.py
.\.venv\Scripts\python.exe -m flask --app app sagatavot-datubazi
.\.venv\Scripts\python.exe -m flask --app app izveidot-kontu --administrators
.\.venv\Scripts\python.exe -m flask --app app izveidot-kontu
.\.venv\Scripts\python.exe server.py
```

`iestatijumi.py` izveido privātu `.env` ar nejauši ģenerētu sesiju atslēgu, ja derīga atslēga jau nav sagatavota. Datubāzes komanda izveido tabulas un tukšā katalogā ievieto sešus instrumentu veidus ar 15 eksemplāriem. Konti automātiski netiek izveidoti: abos interaktīvajos dialogos datus ievada privāti. Dokumentā un repozitorijā kontu vērtības netiek glabātas.

Mājaslapu atver `http://127.0.0.1:5000`. `server.py` izmanto Waitress. Alternatīvā `python app.py` palaiž Flask izstrādes serveri tikai lokālajā adresē ar izslēgtu atkļūdošanas režīmu.

### Vides iestatījumi

| Mainīgais | Nozīme |
| --- | --- |
| `APP_ENV` | Lokāli `development`, publiskajā izvietojumā `production`. |
| `SECRET_KEY` | Nejauša slepena sesiju un CSRF aizsardzības atslēga, vismaz 32 rakstzīmes; tās vērtību nepublicē. |
| `DATABASE_URL` | Privāts SQL savienojums. Lokāli tukša vērtība izvēlas SQLite; publiskā vide pieprasa PostgreSQL. |
| `PORT` | Servera ports no 1 līdz 65535; Render nodrošina platformas vērtību. |
| `PARNESES_DATABASE_URL` | Tikai sākotnējās pārneses laikā nepieciešamais privātais mērķa savienojums. |
| `RENDER` | Render platformas pazīme; ļauj piemērot tās starpniekservera iestatījumus. |

`.env` ir izslēgts ar `.gitignore`, tāpat kā virtuālā vide un `instance/`. Publiskajā vidē `.env` netiek ielādēts: iestatījumi nāk no Render vides. Savienojuma adresē var būt piekļuves dati, savukārt sesiju atslēga aizsargā pieteikšanos; abu publiskošana būtu piekļuves noslēpumu atklāšana.

## 9. Izvietošana Render un datu saglabāšana

[render.yaml](../render.yaml) deklarē Python tīmekļa servisu un atsevišķu pārvaldītu PostgreSQL datubāzi Frankfurtes reģionā. Abiem izvēlēts bezmaksas plāns. Render nodrošina PostgreSQL serveri; bibliotēka `pg8000` ir mūsu lietotnes savienojuma draiveris, nevis pati datubāze.

| Iestatījums | Vērtība vai avots |
| --- | --- |
| Build komanda | `pip install -r requirements.txt` |
| Start komanda | `python server.py` |
| Gatavības ceļš | `/health` |
| Lietotnes vide | `APP_ENV=production` |
| Sesiju atslēga | Render ģenerēta privāta vērtība |
| Datubāzes savienojums | No piesaistītā PostgreSQL resursa privātā savienojuma |
| Ārēja datubāzes piekļuve | Bloķēta: `ipAllowList: []` |

Waitress publiskajā vidē klausās `0.0.0.0` un Render norādītajā portā. Tas ir nepieciešams [Render portu pieslēguma modelim](https://render.com/docs/web-services#port-binding). Platforma nodrošina publisko HTTPS. Lietotne Render vidē ņem vērā viena starpniekservera pārsūtīto protokolu un klienta adresi.

Pirmajai datu pārnesei izveidoja lokālos demonstrācijas datus un kontus, sagatavoja tukšu PostgreSQL un īslaicīgi atļāva ārējo piekļuvi tikai pārneses IP adresei. [parnest_datus.py](../parnest_datus.py) lasa SQLite nemaināmā režīmā un vienā transakcijā pārnes četras tabulas, pārbauda ierakstu skaitu un sakārto ID secības. Skripts atsakās pārrakstīt netukšu mērķi. To palaiž ar privāti iestatītu `PARNESES_DATABASE_URL`:

```powershell
.\.venv\Scripts\python.exe parnest_datus.py
```

Ārējā pārnese pārbauda TLS sertifikātu un servera nosaukumu. Render iekšējais savienojums izmanto šifrēšanu ar platformas iekšējam savienojumam pielāgotu konfigurāciju; tam nav tādas pašas sertifikāta pārbaudes kā ārējai pārnesei. Pēc pārneses ārējā piekļuve tika aizvērta. Publiskais MCP izmanto API, tāpēc datubāze nav jāatver internetam. Skatīt [Render PostgreSQL savienojumu aprakstu](https://render.com/docs/postgresql-creating-connecting).

Palaižoties lietotne ar `db.create_all()` izveido tikai trūkstošās tabulas. Tā neatiestata datus un neievieto sākuma katalogu katrā pārstartēšanā. Tabulu struktūras turpmākām izmaiņām vajadzēs atsevišķu migrāciju: `create_all()` nepārveido esošās kolonnas.

O2 prasību atrisina PostgreSQL glabāšana atsevišķā servisā. Render tīmekļa servisa lokālie faili ir īslaicīgi, bet PostgreSQL dati saglabājas pēc mājaslapas pārstartēšanas. Bezmaksas PostgreSQL tomēr ir termiņš; šie pakalpojumu nosacījumi nav beztermiņa glabāšanas garantija. Skatīt [Render bezmaksas plāna ierobežojumus](https://render.com/docs/free).

Pēc apstiprinātā GitHub atjauninājuma Render izvietojums palaists manuāli un pārbaudīts līdz statusam `Live`. Publiska Git URL piesaiste pati par sevi nenodrošina automātisku izvietošanu pēc katra push; tas atkarīgs no Git integrācijas. Skatīt [Render izvietošanas darbību](https://render.com/docs/deploys). Jaunu projekta failu publicēšanai nepieciešams atsevišķs projekta īpašnieka apstiprinājums ar precīzu failu sarakstu.

## 10. Pārbaudes un to rezultāti

### Funkcionālā darbība

Projektā ir 45 automatizēti `unittest` testi četros testu failos. Iepriekšējā pilnās testu kopas izpildē tie izpildījās sekmīgi. Tie aptver API atbildes un kļūdas, izsniegumu konfliktus, atgriešanas tiesības, administratora validāciju, konfigurāciju un datu pārnesi pagaidu datubāzēs. Testu palaišana:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Papildus Edge pārlūkā pārbaudīti instrumentu attēli, eksemplāru logs, paņemšana/atgriešana, savu izsniegumu pogas un darbība bez JavaScript. Pārbaudīti 320, 390, 768 un 1440 pikseļu skata platumi. Tie bija pārlūka emulēti izmēri, nevis visu fizisko ierīču pārbaude.

2026. gada 18. decembrī salīdzināti visu četru tabulu datu kontrolsummu rezultāti pirms un pēc Render atkārtotas izvietošanas; dati palika nemainīti. 19. decembra dizaina izvietojumā publiskajā katalogā bija septiņi instrumentu veidi un 17 eksemplāri. Pirms/pēc izvietošanas šo datu, pieejamības un pašreizējo lietotāju atbildes sakrita. Pārbaudīts izvietotais koda identifikators un statisko failu atbilstība versijai `9744818`.

Reālā ChatGPT MCP pārbaude dokumentēta [MCP_PARBAUDE.md](MCP_PARBAUDE.md) ar [pieciem ekrānuzņēmumiem](ekranuznemumi). Pārbaudīta meklēšana, pieejamība, pašreizējais lietotājs, rezultāta maiņa pēc paņemšanas mājaslapā un neesošs eksemplārs. Pēc pēdējās izvietošanas atkārtoti salīdzinātas arī visu trīs MCP rīku atbildes ar API. Ekrānuzņēmumu skaitļi ir konkrētā pārbaudes brīža dati.

### Bandit statiskā drošības pārbaude

2026. gada 19. decembrī ar Bandit 1.9.4 pārbaudīti visi 17 Git uzskaitītie Python faili, ieskaitot testus: 2004 koda rindas, bez izlaistiem failiem vai analīzes kļūdām. Rezultāts: **0 augstas, 3 vidējas un 0 zemas bīstamības brīdinājumi**. `nosec` izņēmumi netika izmantoti.

| Vieta un noteikums | Izvērtējums |
| --- | --- |
| `parnest_datus.py:70`, B608 | SQL fragmenta tabulas identifikators iegūts no fiksētajiem modeļu metadatiem un citēts ar SQLAlchemy dialektu; vērtības parametrizētas. Apskatītajā plūsmā lietotājs šo identifikatoru neievada, un SQL injekcija netika konstatēta. |
| `server.py:32`, B104 | `0.0.0.0` apzināti izmantots publiskajam Render servisam; lokāli ir `127.0.0.1`. |
| `tests/test_izvietosana.py:97`, B104 | Paredzamās adreses teksts servera konfigurācijas testā. Servera palaišanas funkcija testā aizstāta ar imitāciju. |

Bandit brīdinājumi nav automātiski apstiprinātas ievainojamības. Pārbaudē tie tika izskatīti, nevis apslēpti. Statiskā analīze neaizstāj visas darbības, piekļuves un infrastruktūras pārbaudes un negarantē pilnīgu drošību. Skatīt [Bandit dokumentāciju](https://bandit.readthedocs.io/en/latest/), [B608](https://bandit.readthedocs.io/en/latest/plugins/b608_hardcoded_sql_expressions.html) un [B104](https://bandit.readthedocs.io/en/latest/plugins/b104_hardcoded_bind_all_interfaces.html).

Atkārtošanai Bandit var uzstādīt atsevišķi lokālajā virtuālajā vidē; tas nav publiskās lietotnes izpildes atkarība:

```powershell
.\.venv\Scripts\python.exe -m pip install bandit==1.9.4
$parbaudamieFaili = @(git ls-files '*.py')
.\.venv\Scripts\python.exe -m bandit --ignore-nosec --severity-level all --confidence-level all @parbaudamieFaili
```

## 11. Ierobežojumi un turpmākā uzturēšana

- Bezmaksas Render tīmekļa serviss pēc 15 neaktīvām minūtēm var aizmigt; pirmais pieprasījums tad var aizņemt aptuveni minūti. Tas var ietekmēt arī pirmo MCP izsaukumu. Pirms demonstrācijas ieteicams atvērt mājaslapu un pārbaudīt `/health`.
- Bezmaksas PostgreSQL darbības termiņš ir 30 dienas. Šīs datubāzes termiņš pārbaudes dienā norādīts **2027. gada 17. janvāris**. Līdz vērtēšanai jāuztur abi pakalpojumi; ilgākai lietošanai nepieciešams cits plāns vai datu pārnese. Bezmaksas plānam nav automātisko rezerves kopiju. Avots: [Render bezmaksas plāns](https://render.com/docs/free).
- Meklēšanas vārdu salīdzināšana notiek Python atmiņā pēc datu nolasīšanas. Tas piemērots nelielam katalogam; lielākam apjomam vajadzētu datubāzes meklēšanu un lapošanu. API atdod ne vairāk kā 50 veidus vienā atbildē.
- Nav publiskas pašreģistrācijas, paroles atjaunošanas, dzēšanas saskarnes vai attēlu augšupielādes. Jaunam instrumentu veidam vajadzības gadījumā papildina attēlu izvēles atbilstības kodā.
- Nav automātiskas datu sinhronizācijas starp lokālo un publisko vidi un nav ieviesta shēmas migrāciju pārvaldības bibliotēka.
- Publiski lasāmais MCP paredzēts demonstrācijas datiem. Reālu darbinieku datu lietošanai būtu atsevišķi jāprojektē un jāievieš autentificēta API/MCP piekļuve un datu pieejamības noteikumi.
- Piekļuves noslēpumus glabā privāti. GitHub publicēšanai neiekļauj `.env`, datubāzes failus, privātos pārbaudes pārskatus vai pilnās savienojumu adreses.

## 12. Obligāto prasību atbilstība

| Prasība | Realizācija un pierādījums |
| --- | --- |
| O1 — vismaz trīs skati | Katalogs/meklēšana, instrumenta detaļas, izveides/labošanas formas; papildus konts un “Mani instrumenti”. |
| O2 — saistīta SQL datubāze un noturība | Četras saistītas tabulas, publiski 17 eksemplāri pārbaudes brīdī, PostgreSQL dati saglabāti pēc atkārtotas izvietošanas. |
| O3 — ievades validācija | Obligātie lauki, garumi, inventāra numura formāts/unikalitāte un API parametri; kļūdas pārbauda serveris. |
| O4 — vismaz trīs lasīšanas MCP rīki | Trīs iepriekš aprakstītie rīki ar kopīgu mājaslapas datubāzi un skaidrām neatrašanas atbildēm. |
| O5 — publiska HTTPS piekļuve | Render mājaslapa un MCPCore MCP adrese; pieejamība jāuztur līdz vērtēšanai. |
| O6 — vismaz astoņi jēgpilni commit | Aprakstītajai koda versijai ir 12 atsevišķi izstrādes commit. |
| O7 — noslēpumu un personas datu aizsardzība | Izdomāti demonstrācijas dati, privāti vides iestatījumi, publiskā API lauku atlase un pārbaudīts publicējamo failu sastāvs. |

Šis fails ir tehniskais apraksts. Darba T1/T2/T3 tabulas projekta īpašnieks aizpilda atsevišķajā Word iesniegumā; lietotāja pamācība un pārējie iesnieguma materiāli ir atsevišķi dokumenti.
