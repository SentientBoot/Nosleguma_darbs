# MCP servera pārbaude — T2

Pārbaude veikta 2026. gada 19. decembrī ar ChatGPT. ChatGPT izmantošana Claude vietā ir saskaņota ar pasniedzēju.

- Mājaslapa: https://instrumentu-aprite-lwui.onrender.com
- Publiskais MCP serveris: https://instrumentu-aprite.mcpcore.io/mcp
- MCP mitināšana: MCPCore; trīs rīki importēti no mūsu OpenAPI apraksta.

Visi trīs rīki tikai nolasa datus. Tie izmanto mājaslapas API, kas ir pieslēgts tai pašai Render PostgreSQL datubāzei.

## Rīki

| Rīks | Kad to lietot |
| --- | --- |
| `meklet_instrumentus` | Instrumentu meklēšanai pēc frāzes un instrumenta veida ID iegūšanai. |
| `instrumenta_pieejamiba` | Viena instrumenta veida kopējā, brīvo un aizņemto eksemplāru skaita un inventāra numuru noskaidrošanai. |
| `eksemplara_lietotajs` | Konkrēta inventāra numura pašreizējā lietotāja publiskā vārda un aizņemtības noskaidrošanai. |

## Pārbaudes rezultāti

Gaidāmās atbildes vispirms pārbaudītas mājaslapā. Pēc tam jautājumi uzdoti ChatGPT, izmantojot pieslēgto MCP serveri. Attēlos redzams jautājums, rīku izsaukumu aktivitāte un atbilde.

| Nr. | Jautājums ChatGPT | Gaidāmā atbilde no lapas | Izsauktie rīki | Sakrīt | Ekrānuzņēmums |
| --- | --- | --- | --- | --- | --- |
| 1 | Atrodi instrumenta veidu, kuram pieder eksemplārs URB-001. Cik šī instrumenta eksemplāru pašlaik ir kopā, cik ir brīvi un cik aizņemti? Izmanto pieslēgtos MCP rīkus. | Akumulatora urbjmašīna, Paraugs URB-18: kopā 4, brīvi 3, aizņemts 1. | `eksemplara_lietotajs`, `instrumenta_pieejamiba` | Jā | [1.png](ekranuznemumi/1.png) |
| 2 | Atrodi instrumentus pēc frāzes “urbjmasina”. Norādi katra atrastā instrumenta nosaukumu, ražotāju un modeli. Izmanto pieslēgtos MCP rīkus. | Viens instrumenta veids: Akumulatora urbjmašīna; ražotājs Paraugs; modelis URB-18. | `meklet_instrumentus` | Jā | [2.png](ekranuznemumi/2.png) |
| 3 | Kurš pašlaik izmanto instrumenta eksemplāru URB-001? Izmanto pieslēgtos MCP rīkus. | URB-001 ir aizņemts; publiskais demonstrācijas vārds ir “Darbinieks”. | `eksemplara_lietotajs` | Jā | [3.png](ekranuznemumi/3.png) |
| 4 | Atkārtots tieši tas pats jautājums, kas 1. rindā, pēc URB-002 paņemšanas izmantošanā mājaslapā. | Tas pats instrumenta veids: kopā 4, brīvi 2, aizņemti 2. URB-002 tagad ir aizņemts. | `eksemplara_lietotajs`, `instrumenta_pieejamiba` | Jā | [4.png](ekranuznemumi/4.png) |
| 5 | Vai sistēmā ir instrumenta eksemplārs ar inventāra numuru NAV-9999? Izmanto pieslēgtos MCP rīkus. | Instrumenta eksemplārs nav atrasts; API atbildē `atrasts: false`. | `eksemplara_lietotajs` | Jā | [5.png](ekranuznemumi/5.png) |

Pārbaudes skaitļi raksturo datu stāvokli attēlu uzņemšanas laikā. Mainot instrumentu apriti mājaslapā, aktuālie skaitļi var mainīties.

Šis dokuments apkopo T2 rezultātus; tie jāiekļauj arī iesniedzamās darba lapas T2 tabulā.
