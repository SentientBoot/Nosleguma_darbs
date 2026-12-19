# Instrumentu aprites uzskaites sistēma — lietotāja pamācība

Atjaunota 2026. gada 19. decembrī.

## 1. Darba sākšana

Atver [Instrumentu aprites sistēmu](https://instrumentu-aprite-lwui.onrender.com) interneta pārlūkā. Sistēmā izmantoti izdomāti demonstrācijas dati. Šajā pamācībā nav kontu piekļuves datu; tos saņem privāti no projekta pārvaldītāja.

| Lietotājs | Pieejamās darbības |
| --- | --- |
| Viesis, kurš nav pieteicies | Apskatīt katalogu un detaļas, meklēt, pārbaudīt pieejamību un redzēt pašreizējā izmantotāja publisko nosaukumu. |
| Darbinieks | Papildus paņemt brīvu eksemplāru, apskatīt “Mani instrumenti” un atgriezt savus instrumentus. |
| Administrators | Papildus pievienot un labot instrumentu veidus un pievienot fiziskus eksemplārus. |

**Instrumenta veids** ir, piemēram, viena modeļa urbjmašīna. **Eksemplārs** ir viena konkrēta urbjmašīna ar savu inventāra numuru. Vairākiem vienāda veida instrumentiem attēls var būt vienāds, tāpēc fizisko instrumentu atpazīst pēc inventāra numura.

Pirmā atvēršana pēc ilgākas pauzes var būt lēna: bezmaksas Render serviss pēc 15 neaktīvām minūtēm iemieg, un tā palaišana var aizņemt aptuveni minūti. Sagaidi lapas ielādi. Avots: [Render bezmaksas pakalpojumu nosacījumi](https://render.com/docs/free).

## 2. Pieteikšanās un iziešana

1. Mājaslapas augšdaļā nospied **“Pieteikties”**.
2. Laukos **“Lietotājvārds”** un **“Parole”** ievadi savus privāti saņemtos piekļuves datus.
3. Nospied **“Pieteikties”**.
4. Pēc veiksmīgas pieteikšanās atveras **“Mans konts”** ar publiski rādāmo nosaukumu un lomu.
5. Lai sāktu darbu katalogā, augšējā izvēlnē nospied **“Instrumenti”**.

Pieteiktam darbiniekam izvēlnē parādās **“Mani instrumenti”**, **“Mans konts”** un **“Iziet”**. Administratoram papildus redzama **“Pārvaldība”**.

Darbu pabeidzot, nospied **“Iziet”**. Sistēma atgriež instrumentu katalogā. Iziešana no konta neatgriež paņemtos instrumentus — tos atgriež ar atsevišķu darbību.

## 3. Instrumenta atrašana

### Meklēšana un atlase

1. Atver **“Instrumenti”**.
2. Meklēšanas laukā ievadi instrumenta nosaukuma daļu, modeli vai inventāra numuru. Piemēram, frāze `urbjmasina` meklē urbjmašīnas arī bez garumzīmēm.
3. Ja nepieciešams, izvēlies kategoriju sarakstā **“Visas kategorijas”** vai nospied attiecīgo kartīti sadaļā **“Instrumentu grupas”**.
4. Atzīmē **“Tikai brīvie”**, ja vēlies redzēt tikai veidus, kuriem ir vismaz viens pieejams eksemplārs.
5. Nospied **“Meklēt”**.
6. Lai atceltu visus filtrus, nospied **“Notīrīt atlasi”**.

Meklēšana nešķiro lielos un mazos burtus vai diakritiskās zīmes. Ja ievadīti vairāki vārdi, jāatrodas visiem vārdiem; to secība nav būtiska. Kategorija, frāze un “Tikai brīvie” darbojas kopā, tāpēc pārāk šaura atlase var neatgriezt rezultātus.

### Pieejamības izpratne

Kartītē redzams attēls, nosaukums, ražotājs, modelis un skaitļi **“Brīvi … no …”** un **“Aizņemti”**. Ja ir brīvi eksemplāri, vismaz vienu šī veida instrumentu pašlaik iespējams paņemt. Skaitļi raksturo lapas ielādes brīdi; pēc cita darbinieka darbības pārlādē lapu.

Augšējie kopsavilkuma bloki rāda **visas sistēmas** instrumentu veidus, brīvos un aizņemtos eksemplārus. Meklēšanas filtri šos kopējos skaitļus nemaina. Pieteiktam lietotājam **“Manā lietošanā”** rāda viņa paša aktīvo izsniegumu skaitu; nospiežot šo bloku, atveras “Mani instrumenti”.

## 4. Detaļas un pašreizējais izmantotājs

1. Instrumenta kartītē nospied nosaukumu vai **“Detaļas”**, lai atvērtu pilno skatu. Poga **“Apskatīt”** atver detaļu logu.
2. Apskati instrumenta aprakstu un eksemplāru sarakstu.
3. Atrodi vajadzīgo **inventāra numuru**.
4. Pārbaudi statusu: **“Pieejams”** vai **“Aizņemts”**. Aizņemtam eksemplāram blakus **“Izmanto”** norādīts izmantotāja publiski rādāmais nosaukums.

Logā saite **“Atvērt pilnu skatu”** atver atsevišķu detaļu lapu. Logu aizver ar krustiņu vai taustiņu **Esc**. Pilnajā lapā izmanto **“Atgriezties instrumentu sarakstā”**. Ja pārlūkā JavaScript nav pieejams, kartītes darbība atver pilno detaļu lapu.

Attēli ir ilustratīvi un palīdz atpazīt instrumenta veidu; tie neaizstāj inventāra numura pārbaudi.

## 5. Instrumenta paņemšana

1. Piesakies savā kontā un atrodi vajadzīgo instrumentu.
2. Kartītē nospied **“Paņemt”**. Šis pirmais spiediens atver eksemplāra izvēli un vēl nereģistrē paņemšanu.
3. Sarakstā izvēlies konkrēto fizisko eksemplāru pēc inventāra numura. Tam jābūt statusā **“Pieejams”**.
4. Tieši pie izvēlētā inventāra numura nospied **“Paņemt”**. Šī darbība uzreiz reģistrē instrumentu tavā lietošanā; atsevišķa apstiprinājuma loga nav.
5. Pārbaudi paziņojumu **“Instruments … ir paņemts lietošanā.”**
6. Atver **“Mani instrumenti”** un pārliecinies, ka izvēlētais inventāra numurs ir sarakstā.

Ja cits darbinieks tobrīd paņēmis to pašu eksemplāru, sistēma parādīs, ka to nevar izsniegt. Pārlādē lapu un izvēlies citu pieejamu eksemplāru. Darbība reģistrē pašreizējo lietošanu; rezervācija nākotnes datumam nav paredzēta.

## 6. “Mani instrumenti” un atgriešana

1. Augšējā izvēlnē nospied **“Mani instrumenti”**.
2. Atrodi atgriežamo instrumentu pēc attēla, nosaukuma un inventāra numura. Šeit redzami tikai tavi pašlaik paņemtie eksemplāri.
3. Pie pareizā eksemplāra nospied **“Atgriezt”**. Darbība tiek reģistrēta uzreiz.
4. Pārbaudi paziņojumu **“Instruments … ir atgriezts.”** Pēc darbības var atvērties instrumenta pilnais skats.
5. Atver **“Mani instrumenti”** vēlreiz: atgrieztais eksemplārs vairs nav aktīvajā sarakstā.

Savu eksemplāru vari atgriezt arī instrumenta detaļu logā vai pilnajā skatā. Kartītes **“Atgriezt”** vispirms atver logu, kur jāizvēlas konkrētais eksemplārs. Cita darbinieka instrumentam atgriešanas pogas nav; arī administrators nevar ar savu kontu atgriezt cita darbinieka izsniegumu.

Ja saraksts ir tukšs, redzams **“Tev pašlaik nav paņemtu instrumentu.”** Instrumenti no tā netiek izdzēsti: tie atkal ir pieejami katalogā, ja tos nav paņēmis kāds cits.

## 7. Administratora darbības

### Instrumenta veida pievienošana

1. Piesakies ar administratora kontu un atver **“Pārvaldība”**.
2. Nospied **“Pievienot instrumenta veidu”**.
3. Aizpildi obligātos laukus: **“Nosaukums”**, **“Ražotājs”**, **“Modelis”**, **“Kategorija”**. Kategoriju ievada kā tekstu; līdzīgiem instrumentiem lieto vienādu kategorijas rakstību.
4. Ja vajadzīgs, aizpildi **“Apraksts (nav obligāts)”**.
5. Nospied **“Saglabāt”**.
6. Pēc veiksmīgas saglabāšanas atveras instrumenta detaļas. Pievieno vismaz vienu fizisku eksemplāru, lai instrumentu varētu paņemt.

| Lauks | Atļautais garums |
| --- | --- |
| Nosaukums | Līdz 120 rakstzīmēm |
| Ražotājs | Līdz 80 rakstzīmēm |
| Modelis | Līdz 100 rakstzīmēm |
| Kategorija | Līdz 80 rakstzīmēm |
| Apraksts | Līdz 2000 rakstzīmēm; nav obligāts |

### Fiziska eksemplāra pievienošana

1. Atver vajadzīgo instrumenta veidu.
2. Nospied **“Pievienot eksemplāru”**. Šī saite pieejama arī “Pārvaldība” sarakstā.
3. Laukā **“Inventāra numurs”** ievadi jaunā fiziskā instrumenta unikālo numuru. Atļautas 3–40 rakstzīmes: burti A–Z, cipari un defises; pirmajam simbolam jābūt burtam vai ciparam. Mazie burti saglabājot pārvēršas lielajos.
4. Nospied **“Pievienot”**.
5. Detaļās pārbaudi, ka jaunais numurs parādās statusā **“Pieejams”**.

Inventāra numuram jābūt unikālam visā sistēmā, ne tikai viena instrumenta veida ietvaros. Jau eksistējošu eksemplāru nepievieno atkārtoti.

### Instrumenta apraksta labošana

1. “Pārvaldība” sarakstā pie instrumenta nospied **“Labot veidu”** vai pilnajā skatā **“Labot instrumenta veidu”**.
2. Izlabo vajadzīgos laukus.
3. Nospied **“Saglabāt”** un pārbaudi paziņojumu **“Instrumenta veida izmaiņas ir saglabātas.”**

Izmaiņas attiecas uz visu šī veida eksemplāru kopīgo aprakstu. Attēls tiek izvēlēts automātiski; attēlu augšupielāde, esoša eksemplāra numura labošana un dzēšana saskarnē nav paredzēta.

## 8. MCP izmantošana ChatGPT

MCP ļauj ChatGPT iegūt aktuālos instrumentu datus no sistēmas. **Mūsu trīs MCP rīki tikai lasa datus.** Paņemt vai atgriezt instrumentu var mājaslapā. Mājaslapas piekļuves dati MCP pieslēgumam nav jāievada.

### Pieslēgšana

Ja pieslēgums jau darbojas, turpini ar jautājumu uzdošanu.

1. Datorā atver ChatGPT pārlūka versiju un piesakies savā ChatGPT kontā.
2. Atver **“Plugins”**, nospied **“+”** un izvēlies **“Add custom MCP server”**.
3. Nosaukumā ievadi **“Instrumentu aprites sistēma”**.
4. Savienojuma URL laukā ievadi tieši `https://instrumentu-aprite.mcpcore.io/mcp`.
5. Autentifikācijai izvēlies iespēju bez autentifikācijas, piemēram, **“No authentication”**. Šis demonstrācijas serveris ir publisks.
6. Izlasi brīdinājumu par ārējā servera piekļuvi un, ja piekrīti, atzīmē apstiprinājumu.
7. Nospied **“Create as a plugin”**, pārbaudi atrastos rīkus un, ja nepieciešams, instalē pieslēgumu.

Pieslēguma izveides pieejamība atkarīga no konta un darba vides atļaujām. Jaunajā saskarnē nav vispirms jāieslēdz Developer Mode. Ja redzama agrākā “Apps” saskarne, tās izveides soļus skati [OpenAI pieslēgšanas instrukcijā](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt). Tur aprakstīti arī aktuālie izvēļņu nosaukumi.

### Jautājumu uzdošana un atbildes pārbaude

1. Sāc jaunu ChatGPT sarunu. Ar **“@”** izvēlies **“Instrumentu aprites sistēma”**.
2. Uzdod jautājumu, pievienojot “Izmanto pieslēgtos MCP rīkus”. Ja nepieciešami svaigi dati, pieslēgumu izvēlies arī atkārtotajam jautājumam. Avots: [OpenAI instrukcija](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt).
3. Atbildes aktivitātē atver rīku izmantošanas informāciju un pārbaudi, vai izsaukts vajadzīgais rīks.
4. Rezultātu salīdzini ar mājaslapā atkārtoti ielādēto instrumenta detaļu skatu. Skaitļi var mainīties pēc darbinieku darbībām.

| Ko vēlies uzzināt | Jautājuma piemērs | Izmantojamais rīks |
| --- | --- | --- |
| Atrast instrumentu | Atrodi instrumentus pēc frāzes “urbjmasina”. Norādi nosaukumu, ražotāju un modeli. Izmanto pieslēgtos MCP rīkus. | `meklet_instrumentus` |
| Pārbaudīt pieejamību | Atrodi instrumenta veidu, kuram pieder eksemplārs URB-001. Cik eksemplāru ir kopā, cik brīvi un cik aizņemti? Izmanto pieslēgtos MCP rīkus. | `eksemplara_lietotajs`, pēc tam `instrumenta_pieejamiba` |
| Noskaidrot izmantotāju | Kurš pašlaik izmanto eksemplāru URB-001? Izmanto pieslēgtos MCP rīkus. | `eksemplara_lietotajs` |
| Pārbaudīt neesošu numuru | Vai sistēmā ir eksemplārs NAV-9999? Izmanto pieslēgtos MCP rīkus. | `eksemplara_lietotajs`; skaidra neatrašanas atbilde |

Inventāra numuri tabulā ir demonstrācijas piemēri. Brīvam eksemplāram pašreizējā izmantotāja nav; tas ir derīgs rezultāts. Neesošam numuram sagaidāms skaidrojums, ka eksemplārs nav atrasts, nevis izdomāts instrumenta apraksts. Faktiskās pārbaudes piemēri ar ekrānuzņēmumiem atrodas [MCP pārbaudes dokumentā](MCP_PARBAUDE.md).

MCP pieslēguma vietā neievadi mājaslapas sākumlapas vai `/openapi.json` adresi. Šim pieslēgumam izmanto tikai norādīto `/mcp` adresi.

## 9. Kļūmes un risinājumi

| Situācija vai paziņojums | Ko darīt |
| --- | --- |
| “Nepareizs lietotājvārds vai parole.” | Pārbaudi ievadītos datus un tastatūras valodu. Ja pieslēgties neizdodas, sazinies ar projekta pārvaldītāju privāti; piekļuves datus neievieto publiskā sarunā. |
| Atkal parādās “Pieteikties” | Sesija var būt beigusies. Piesakies no jauna un atkārto vajadzīgo darbību. |
| “Atbilstoši instrumenti nav atrasti.” | Nospied “Notīrīt atlasi” vai izmēģini īsāku frāzi. Pārbaudi kategoriju un “Tikai brīvie”. |
| “Šo eksemplāru nevar izsniegt. Iespējams, tas jau ir aizņemts. Pārlādē lapu.” | Pārlādē lapu un pārbaudi statusu. Ja aizņemts, izvēlies citu eksemplāru. |
| “Šī izsniegšana jau ir atgriezta. Pārlādē lapu.” | Pārlādē skatu un pārbaudi “Mani instrumenti”. Atkārtoti atgriezt to pašu izsniegumu nav nepieciešams. |
| “Forma ir novecojusi vai nav derīga. Pārlādē lapu un mēģini vēlreiz.” | Pārlādē lapu, vajadzības gadījumā piesakies un aizpildi formu vēlreiz. Pirms atkārtotas paņemšanas vai atgriešanas pārbaudi pašreizējo statusu. |
| “Šai sadaļai tev nav piekļuves.” | Pārbaudi lomu “Mans konts”. Pārvaldība paredzēta administratoram; cita darbinieka instrumentu atgriezt nevar. |
| “Šāds inventāra numurs jau pastāv. Izvēlies citu numuru.” | Meklēšanā pārbaudi esošo eksemplāru. Ja pievieno citu fizisku instrumentu, izmanto tam atšķirīgu numuru. |
| Pie lauka norādīts, ka tas ir obligāts vai pārāk garš | Izlabo norādīto lauku pēc formas prasībām un saglabā vēlreiz. |
| Veca saite neatver instrumentu | Atgriezies “Instrumenti” un atrodi to no jauna. Ja problēma atkārtojas, paziņo projekta pārvaldītājam. |
| Mājaslapa vai MCP ilgi neatbild | Atver mājaslapu, sagaidi Render palaišanos un tad atkārto pieprasījumu. Ja lapa arī pēc gaidīšanas nedarbojas, paziņo projekta pārvaldītājam. |
| ChatGPT nav “Add custom MCP server” | Pārbaudi konta/darba vides atļaujas pēc iepriekš saistītās OpenAI instrukcijas. |
| MCP pieslēgums kļūdās vai neatklāj trīs rīkus | Pārbaudi precīzo `/mcp` adresi un izvēli bez autentifikācijas. Ja mājaslapa darbojas, bet pieslēgums joprojām ne, paziņo projekta pārvaldītājam. |
| ChatGPT atbilde neatbilst aktuālajai mājaslapai | Pārlādē mājaslapu, izvēlies pieslēgumu un palūdz rīku izsaukt vēlreiz. Pārbaudi, ka salīdzini to pašu instrumenta veidu vai inventāra numuru. |
| MCP ziņo par pārāk daudziem pieprasījumiem | Pagaidi aptuveni minūti un mēģini vēlreiz, nesūtot vairākus pieprasījumus pēc kārtas. |

Ja problēmu neizdodas atrisināt, pārvaldītājam norādi darbību, laiku, publisko instrumenta inventāra numuru un kļūdas tekstu. Ekrānuzņēmumā pirms nosūtīšanas aizsedz privātos konta datus.

## 10. Īsa darbības pārbaude

1. Katalogā atrodi instrumentu ar brīvu eksemplāru un pieraksti tā inventāra numuru.
2. Piesakies darbinieka kontā un paņem tieši šo eksemplāru.
3. Pārbaudi, ka tas ir sadaļā “Mani instrumenti” ar attēlu un pareizo numuru.
4. ChatGPT ar pieslēgto MCP pajautā, kurš izmanto šo numuru, un pārbaudi aktuālo atbildi.
5. Mājaslapā atgriez šo pašu eksemplāru, lai pārbaudes darbība nepaliktu aktīva.
6. Pārlādē detaļas un ar MCP pārbaudi vēlreiz: ja cits darbinieks nav to paņēmis, tam jābūt pieejamam bez pašreizējā izmantotāja.

Palaišana, izvietošana un datubāzes uzbūve aprakstīta atsevišķi [tehniskajā aprakstā](TEHNISKAIS_APRAKSTS.md).
