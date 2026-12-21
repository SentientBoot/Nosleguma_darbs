# Uzvedņu žurnāls

Projekts: **Instrumentu aprites uzskaites sistēma**. Žurnāls sagatavots 2026. gada 19. decembrī.

## 1. Kā projektā izmantots mākslīgais intelekts

Projekta izstrādē izmantots ChatGPT/Codex VS Code vidē un ChatGPT pārlūka versijā. AI palīdzēja izskaidrot prasības, sadalīt darbu posmos, izveidot Python/Flask kodu, SQL datubāzes modeļus, publisko API, saskarni, pārbaudes un dokumentāciju. Ar AI palīdzību ģenerētas arī ilustratīvas instrumentu bildes.

Projekta īpašnieks izvēlējās tēmu un funkcionalitāti, precizēja prasības, izvērtēja dizainu, nosauca commit, apstiprināja publicējamos failus un veica MCP pārbaudes ChatGPT pārlūkā. Pasniedzējs apstiprināja tēmu un ChatGPT izmantošanu Claude vietā.

Šis ir svarīgāko uzvedņu un labojumu apkopojums. Tabulā uzvednes ir **saīsināti sarunas uzdevumu kopsavilkumi**, nevis pilns sarunas atšifrējums. Atsevišķi izceltie citāti ir precīzi lietotāja teksta fragmenti. Privātie kontu dati, pilnās datubāzes savienojumu adreses un piekļuves atslēgas žurnālā nav iekļautas.

## 2. Svarīgākās uzvednes pa izstrādes posmiem

| Posms | Uzvednes vai vienošanās kopsavilkums | AI palīdzība un rezultāts |
| --- | --- | --- |
| Prasību izpratne un tēma | Izskati noslēguma darba prasības un uzdod jautājumus. Vēlos instrumentu aprites uzskaiti: meklēšanu, brīvo eksemplāru skaitu, pašreizējo izmantotāju un paņemšanas reģistrēšanu. | Prasības sasaistītas ar projekta funkcijām. Nošķirti instrumentu veidi un fiziski eksemplāri. Precizētas darbinieka un administratora lomas. |
| Darba plāns un projekta sākums | Sākam jaunajā `Code` mapē, ejam pa vienam solim, izskaidro kas un kāpēc. Vajadzīgi vismaz astoņi jēgpilni commit; to nosaukumus izvēlos pats. | Projekts izstrādāts atsevišķos posmos ar lokāliem commit. Aprakstītajai koda versijai ir 12 izstrādes commit. |
| Privātie iestatījumi | Pievieno `.env` un paskaidro, ko tajā raksta un kāpēc to neiekļauj GitHub. | Izveidota lokālo iestatījumu sagatavošana un nejaušas sesiju atslēgas ģenerēšana. `.gitignore` izslēdz `.env`, datubāzes failus, virtuālo vidi un privātos materiālus. |
| Mājaslapas pamats | Izveido mājaslapas pamatu ar Python, lietotāja saskarnei jābūt latviešu valodā. | Flask lietotne ar HTML veidnēm, navigāciju un lokālu palaišanu. Commit `01_majaslapas_pamats`. |
| SQL datubāze | Izveido saistītas tabulas un izdomātus sākuma datus; datiem jāatbilst darba prasībām. | Sākotnējie modeļi instrumentu veidiem un eksemplāriem. Izmantota SQLite un sagatavots sākuma katalogs. Darbinieku un izsniegumu tabulas pievienotas turpmākajos posmos. Commit `02_SQL_db_test`. |
| Autorizācija | Katram darbiniekam savs konts; paņemt un atgriezt var savus instrumentus. Instrumentus pārvalda atsevišķs administrators. | Darbinieku tabula, pieteikšanās, sesijas, lomu pārbaudes un privāta interaktīva konta izveides komanda. Paroles glabājas jaucējvērtību veidā. Commit `03_autorizacija`. |
| Katalogs un detaļas | Vajadzīga meklēšana pēc frāzēm, pieejamo/aizņemto skaits un iespēja redzēt konkrētā instrumenta izmantotāju. | Kataloga meklēšana un instrumenta pilnais skats ar eksemplāru inventāra numuriem un pašreizējo izmantotāju publiskajiem nosaukumiem. Commit `04_instrumentu_saraksts` un `05_instrumentu_detalizets_skats`. |
| Instrumentu aprite | Turpinām ar instrumenta paņemšanu un atgriešanu. Nedrīkst vienu eksemplāru vienlaikus izsniegt vairākiem cilvēkiem. | Izsniegumu tabula, POST darbības, sadaļa “Mani instrumenti”, īpašnieka pārbaude atgriešanā un datubāzes unikālais ierobežojums vienam aktīvam izsniegumam. Commit `06_instrumentu_rezervacija`. |
| Administratora darbības | Administrators var papildināt instrumentu katalogu un pievienot fiziskus eksemplārus. | Instrumenta veida izveides/labošanas formas un eksemplāra pievienošana ar servera ievades pārbaudēm. Commit `07_instrumentu_pievienosana`. |
| Render un datu noturība | Sagatavo izvietošanu Render. Noskaidro, kā izpildīt O2, ja SQLite fails pēc pārstartēšanas pazūd. | Publiskajā vidē lietotne pieslēgta atsevišķai Render PostgreSQL datubāzei. Izveidoti `render.yaml`, Waitress palaišana, gatavības pārbaude un vienreizējās datu pārneses skripts. Saglabāšanās pārbaudīta pēc atkārtotas izvietošanas. Commit `08_Render_sagatavosana`. |
| Git privātums un publicēšana | Aizstāj personīgo e-pastu ar GitHub `noreply`. Pirms publicēšanas uzskaiti konkrētos failus un saņem manu atļauju. | Laboti publicēšanai paredzēto commit autoru metadati. Publicēšana veikta pēc konkrētu failu un commit apstiprinājuma; saglabāti atsevišķi izstrādes commit. |
| MCP rīki | Vajadzīgi trīs lasīšanas rīki meklēšanai, pieejamībai un pašreizējam izmantotājam. Tiem jāizmanto mājaslapas dati. | Flask GET API un OpenAPI specifikācija. MCPCore izveidots MCP serveris, kas izmanto mūsu API. Pārbaudītas arī neatrašanas atbildes. Commit `09_MCP_rīki`. |
| MCP praktiskā pārbaude | Pieslēdz MCP ChatGPT un pārbaudi meklēšanu, pieejamību, izmantotāju, izmaiņas pēc paņemšanas un neesošu eksemplāru. | Lietotājs veica pārbaudi un saglabāja piecus ekrānuzņēmumus. Rezultāti apkopoti [MCP_PARBAUDE.md](docs/MCP_PARBAUDE.md). Commit `10_MCP_parbaude`. |
| Dizains | Gaišs dizains, instrumentu kartītes un grupas, kopsavilkumi, ilustrācijas. Inventāra numuri detaļās. “Paņemt” atver konkrētā eksemplāra izvēli. Attēli vajadzīgi arī “Mani instrumenti”. | Izveidots kategoriju izkārtojums, instrumentu kartītes, eksemplāru izvēles logs, ilustrācijas un attēli savu instrumentu sarakstā. Pārbaudīti dažādi pārlūka platumi un darbība bez JavaScript. Commit `11_majaslapas_dizains`. |
| Drošības pārbaude | Paskaidro Bandit un palaid to, lai izvērtētu izveidoto kodu. | Izpildīta Python koda statiskā pārbaude; trīs vidējas bīstamības brīdinājumi izvērtēti pēc to faktiskā konteksta. Rezultāti aprakstīti tehniskajā dokumentācijā. |
| Dokumentācija | Sagatavo tehnisko aprakstu, lietotāja pamācību un uzvedņu žurnālu. Word darba lapas tabulas aizpildu pats. | Izveidots [tehniskais apraksts](docs/TEHNISKAIS_APRAKSTS.md), [lietotāja pamācība](docs/LIETOTAJA_PAMACIBA.md) un šis žurnāls. Word iesnieguma aizpildīšana paliek projekta īpašnieka ziņā. |
| Prezentācija mājaslapā | Vēlos prezentāciju kā atsevišķu mājaslapas sadaļu. Pārveido astoņu punktu saturu vienā garā lapā un saīsini pēc manām norādēm. Pēc prasību pārskatīšanas pievieno atpakaļ 7. punktu par drošību. | Maršrutā `/prezentacija` sagatavota viena ritināma HTML lapa ar astoņām secīgām sadaļām un satura saitēm. Saglabāts kataloga ekrānattēls, SQL un uzbūves shēmas un MCP pārbaudes rezultāti. Slaidu izkārtojums un piespiedu lappušu dalījums drukā noņemts. Sākotnēji izņemtā testēšanas/drošības sadaļa pēc lietotāja pieprasījuma lokāli atjaunota kā 7. punkts; secinājumi pārnumurēti par 8. punktu. |

Commit nosaukums `06_instrumentu_rezervacija` apzīmē attiecīgo izstrādes posmu; pašreizējā funkcija reģistrē tūlītēju paņemšanu lietošanā. Rezervācijas nākotnes datumiem nav ieviestas.

### Precīzu lietotāja uzvedņu piemēri

Prasību izpēte:

> Izskati pārbaudes darba failu. Pēc tam uzdod man jautājumus par nepieciešamā darba veikšanu.

Privāto iestatījumu izskaidrošana:

> Pievieno arī .env. Paskaidro kas tur tiktu rakstīts iekšā un kāpēc mēs to negribētu iekļaut GitHub?

Publicēšanas kontrole:

> Obligāti uzskaiti failus un prasi atļauju pirms publicē kādu failu.

Git autoru metadati:

> Aizstāj e-pasta adresi ar GitHub `noreply` adresi.

Drošības izvērtēšana:

> Vai vari palaist Bandit lai varam pārliecināties vai izveidotais kods ir pietiekami drošs?

Lietotāja pamācības izveide:

> Turpinam ar Lietotāja pamācību.

Prezentācijas papildināšana:

> Labi, izveido arī pārējos slaidus.

Prezentācijas izkārtojuma precizējums:

> Pārlabo pamācību lai nav reālu atsevišķu slaidu bet gan uz leju ejoša gara lapa ar 8 sadaļām (punktiem).

## 3. Faktiskās AI kļūdas un to labojumi

### Kļūda Nr. 1 — pārāk plašs publicēšanas ieteikums

**Kas bija nepareizi.** Sākotnējā projekta gaitā AI publicēšanas ieteikums nebija pietiekami ierobežots. Lietotājs norādīja, ka publicējamajā saturā bija lietotājvārdi, paroles un nevajadzīgi faili, un paziņoja par vecās repozitorijas dzēšanu. Publicējamā satura izvērtēšana un kontroles nodošana lietotājam bija nepietiekama.

**Kā pamanīja.** Lietotājs tieši apturēja šo pieeju, pieprasīja nepublicēt piekļuves datus un norādīja pasniedzēja repozitoriju kā failu atlases paraugu. Pēc tam tika nolemts projektu veidot no jauna `Code` mapē, pa mazākiem izstrādes posmiem.

**Kā izlaboja.** Jaunajā projektā privātos iestatījumus glabā `.env`, lokālos datus un pārbaudes materiālus — ignorētajā `instance/` mapē. Publicēšanai tiek sagatavots precīzs failu saraksts, un publicēšana notiek pēc lietotāja apstiprinājuma. Demonstrācijā izmanto izdomātus datus. Kontu izveides komanda prasa privātu ievadi, nevis izmanto kodā ierakstītas paroles.

**Pārbaudes pamats.** [.gitignore](.gitignore), [iestatijumi.py](iestatijumi.py), [autentifikacija.py](autentifikacija.py) un sarunā saņemtie publicēšanas apstiprinājumi. Šis ieraksts fiksē lietotāja norādīto problēmu un labojumu; tas nenosaka, kuri piekļuves dati iepriekš bija publiski pieejami vai cik ilgi.

**Secinājums.** Pirms publicēšanas atsevišķi jāpārbauda failu saturs, failu atlase un apstiprinājuma apjoms. Privātu datu izdzēšana no pašreizējā faila pati par sevi tos neizņem no Git vēstures.

### Kļūda Nr. 2 — personīgā e-pasta adrese Git metadatos

**Kas bija nepareizi.** Publiskošanai paredzētajos sākotnējos lokālajos commit bija izmantota personīgā e-pasta adrese. AI sākumā nebija pietiekami ņēmis vērā, ka publicējama informācija atrodas arī commit autora un izmaiņu saglabātāja metadatos, ne tikai projekta failos.

**Kā pamanīja.** Pirms jaunās repozitorijas pirmās publicēšanas lietotājs pieprasīja aizstāt e-pastu ar GitHub `noreply` adresi.

**Kā izlaboja.** Deviņu tobrīd esošo, vēl nepublicēto commit autora un izmaiņu saglabātāja e-pasti tika aizstāti. Saglabāti commit ziņojumi, failu saturs, izstrādes secība un datumi. Turpmākie commit izmanto `noreply` adresi. Personīgā adrese šajā žurnālā netiek atkārtota.

**Pārbaudes pamats.** Pašreizējās 12 commit vēstures autora un izmaiņu saglabātāja e-pastu pārbaude rāda tikai GitHub `noreply` adresi. Tas attiecas uz pašreizējā projekta publicēto izstrādes vēsturi; pārbaude nebalstās tikai uz jaunākā commit apskati.

**Secinājums.** Pirms pirmās publicēšanas jāpārbauda arī Git metadati un iepriekšējie commit. Šis labojums tika veikts vēl nepublicētai vēsturei; tas nav norādījums pārrakstīt jau koplietotu vēsturi pēc katras izmaiņas.

### Kļūda Nr. 3 — nepilnīga lietotāja pamācības pārbaude

**Kas bija nepareizi.** AI sagatavotā vienreizējā pamācības pārbaude salīdzināja dokumenta kļūdu paziņojumus tikai ar Python failiem. Daļa lietotājam redzamo tekstu atrodas Jinja HTML veidnēs. Tāpēc pārbaude kļūdaini ziņoja par neatbilstību un beidzās ar `AssertionError`.

**Kā pamanīja.** Pārbaudot neveiksmes iemeslu, tika konstatēts, ka, piemēram, teksts “Atbilstoši instrumenti nav atrasti.” ir [sakumlapa.html](templates/sakumlapa.html), nevis sākotnēji pārbaudītajos Python failos. Dokumentā minētā paziņojuma esamība saskarnē bija pārbaudāma.

**Kā izlaboja.** Pārbaudāmo avotu kopai pievienoja `templates/*.html` un pārbaudi izpildīja atkārtoti. Tā sekmīgi salīdzināja septiņus precīzus kļūdu paziņojumus. Kļūdainas pārbaudes dēļ pareizo paziņojumu pamācībā nemainīja.

**Pārbaudes pamats.** Pamācības sagatavošanas laikā izpildītās termināļa pārbaudes sākotnējā neveiksme un atkārtotās pārbaudes rezultāts; [lietotāja pamācība](docs/LIETOTAJA_PAMACIBA.md) un [HTML veidnes](templates). Tā bija AI pārbaudes paņēmiena kļūda, nevis konstatēta lietotnes darbības kļūda. Vienreizējā pārbaude nav atsevišķs publicētās lietotnes modulis.

**Secinājums.** Arī AI izveidotai pārbaudei var būt nepilnīgs pieņēmums. Saskarnes teksta pārbaudē jāiekļauj visi faktiskie teksta avoti un jāizvērtē neveiksmes iemesls.

## 4. Citi izstrādes laikā risināti jautājumi

Šie gadījumi apraksta integrācijas ierobežojumus vai precizējumus; tie netiek pieskaitīti iepriekš minētajām trim AI kļūdām.

| Gadījums | Novērojums un risinājums |
| --- | --- |
| OpenAPI importēšana MCPCore | Importējot pēc publiskā URL, MCPCore parādīja lejupielādes kļūdu, lai gan specifikācijas adrese bija pieejama. Tika augšupielādēts tas pats OpenAPI JSON fails un importēti trīs GET rīki. Precīzs pakalpojuma lejupielādes kļūmes cēlonis netika pierādīts. |
| SQLite un publisko datu noturība | Izvērtējot O2, publiskā datu glabāšana pārcelta uz PostgreSQL. Pēc atkārtotas izvietošanas pārbaudīta saglabāšanās. Lokālais SQLite un publiskais PostgreSQL ir atsevišķas vides. |
| Attēli “Mani instrumenti” sadaļā | Lietotājs papildus precizēja, ka attēli vajadzīgi arī savu paņemto instrumentu sarakstā. Saraksts papildināts ar atbilstošām ilustrācijām, saglabājot inventāra numuru un atgriešanas darbību. |
| Pārlūka kontu izveides forma | Pēc dokumentācijas lietotājs jautāja par kontu izveidi bez termināļa. Noskaidrots, ka pašreizējā lietotnē kontus izveido privātā komandrindas dialogā. Administratora kontu izveides forma atlikta iespējamam vēlākam papildinājumam. |

## 5. Kā izvērtēti AI darba rezultāti

- Projektā ir 45 automatizēti testi API darbībām, izsniegšanai/atgriešanai, piekļuves ierobežojumiem, pārvaldībai un izvietošanas konfigurācijai. Pilnā testu kopa iepriekš izpildījusies sekmīgi. Dokumentu izveidei tā nav no jauna izpildīta.
- Saskarne pārbaudīta pārlūkā dažādos emulētos skata platumos, ieskaitot attēlus, eksemplāra izvēli un darbību bez JavaScript.
- Publiskie dati salīdzināti pirms un pēc Render atkārtotas izvietošanas. MCP atbildes salīdzinātas ar to pašu API un mājaslapu.
- Lietotājs veicis piecas reālas MCP pārbaudes ChatGPT; ekrānuzņēmumi un rezultāti pieejami [MCP pārbaudes dokumentā](docs/MCP_PARBAUDE.md).
- Bandit 1.9.4 pārbaudīja 17 Python failus. Rezultāts bija 0 augstas un 3 vidējas bīstamības brīdinājumi. Tie izvērtēti pēc konteksta; šis rezultāts nav pilnīgas drošības garantija. Izvērtējums apkopots [tehniskajā aprakstā](docs/TEHNISKAIS_APRAKSTS.md).
- Dokumentiem pārbaudītas vietējās saites un sensitīvas informācijas neesamība. Publicējamais saturs joprojām jāapstiprina atbilstoši lietotāja noteiktajai kārtībai.

AI sagatavotais rezultāts tika precizēts pēc lietotāja norādēm un pārbaužu rezultātiem. Šis žurnāls apkopo gan izmantoto palīdzību, gan konkrētus gadījumus, kuros AI risinājums bija jālabo.
