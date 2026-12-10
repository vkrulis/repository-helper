# ADR-0017: Denní pracovní logy oddělené podle přispěvatele

- Stav: proposed
- Datum: 2026-12-10
- Scope: shared
- Vlastník: Repository-helper; návazní konzumenti Orchestrátor a authoring vrstvy
- Nahrazuje: —
- Nahrazeno: —

## Kontext a problém

Uživatel požaduje vyhodnocení oddělených denních logů podle účtu přispěvatele,
aby při práci více lidí nad jedním repozitářem ubývaly merge konflikty a bylo
zřejmé autorství. Stávající `.logs/YYYY/MM/YYYY-MM-DD.md` mají zůstat dostupné
i jako výchozí cesta, pokud účet nelze určit. Realizace zatím nebyla zadána.

Průzkum aktuálních zdrojů zjistil:

- [Zapisovač a čtečka Helperu](../../../product/tools/work-log/work-log.py)
  mají pevnou cestu v `day_file`, glob v `log_files` a regulární výraz
  `DAY_PATH_RE`. Odkazy vytvářejí s pevnou hloubkou `../../..`; nové podsložky
  vyžadují výpočet relativní cesty. ID se odvozuje od minuty a titulku,
  kolize se řeší pouze v právě zapisovaném souboru.
- [Authoring feedback](../../../product/tools/authoring-feedback/authoring_feedback.py)
  obsahuje vlastní zápis i vyhledávání denních logů. Samotná úprava skillu
  `maintain-work-log` tuto cestu neopraví.
- [Project MCP](../../../../Flexideo-orchestrator/product/cloudflare/project-mcp/src/project-memory.mjs)
  vytváří vlastní cestu denního logu a vybírá `recent_work_log` podle starého
  formátu. [Validátor Project Memory](../../../../Flexideo-orchestrator/product/tools/project-memory/project_memory_repository.py)
  uživatelskou podsložku nyní odmítá. Provisioning obsahuje šablony logovacího nástroje.
- [Intranetový audit](../../../../Flexideo-intranet-authoring/product/tools/intranet-mcp/project-audit.mjs)
  volá nejprve projektovou kopii `toolkit/work-log/work-log.py`; nástroj instalovaného
  produktu používá až při její absenci. Nová sestava proto sama neaktualizuje
  chování starých projektových kopií.
- [Sken ekosystému](../../../../Flexideo-orchestrator/toolkit/domain/ecosystem_scan.py)
  hledá poslední denní log jen ve starém rozložení.

## Rozhodovací kritéria

- méně konfliktů mezi různými přispěvateli;
- jedna společná historie čtená napříč autory a výchozími logy;
- zachování historických cest, odkazů a významu původních záznamů;
- dostupnost offline a odlišení nakonfigurované identity od ověřené identity;
- shodný kontrakt pro CLI, automatické zapisovače a Project Memory;
- distribuce přes autoritativní Repository Foundation a ověřenou celou sestavu.

## Zvažované možnosti

### Možnost A: společný denní soubor s polem autora

Zachová cesty a zlepší přiřazení práce. Konflikty při přidávání záznamů různými
uživateli do stejného souboru však zůstanou.

### Možnost B: denní soubory v podsložce účtu

Oddělí běžné zápisy různých přispěvatelů. Vyžaduje rozšíření všech čteček,
validátorů a zapisovačů. Neodstraní konflikty souběžných větví téhož účtu.

### Možnost C: samostatný soubor pro každou událost nebo relaci

Omezí také konflikty stejného účtu a souběžných agentů, ale výrazněji mění denní
formát, počet souborů a způsob čtení. Pro nynější požadavek je širší než možnost B.

## Navrhované rozhodnutí

Navrhuje se možnost B. Tento ADR není přijetím ani aktivací změny.

### Rozložení a přechod

Podporovat současně:

```text
.logs/2026/12/2026-12-10.md                      # dosavadní / výchozí
.logs/github.com--vkrulis/2026/12/2026-12-10.md   # příklad účtu
.logs/github.com--petr/2026/12/2026-12-10.md      # příklad jiného účtu
```

Použít skutečný login, nikoli zobrazované jméno typu „V. Kruliš“. Host v názvu
odděluje stejně pojmenované účty různých služeb. Přesná normalizace musí mít
jednoznačný přenosný kontrakt; neplatné a kolidující názvy, traversal a reparse
points se odmítají. Identita nesmí určovat libovolnou výstupní cestu.

Historické soubory se nepřesouvají, nekopírují do osobních složek a zpětně se
nepřipisují nynějšímu účtu. Nové zápisy s určenou identitou používají její složku;
bez identity výchozí cestu a viditelné sdělení o tomto režimu.

### Identita zapisujícího

Adresa `origin` určuje cílový repozitář, nikoli přihlášeného uživatele. Nepoužívat
automaticky vlastníka repozitáře, `git user.name`, účet Windows ani GitHub App/bota
jako identitu člověka. Git autor commitu a přihlášený účet jsou různé informace.

Navrhnout explicitní lokální navázání účtu na daný origin, uložené mimo verzovaný
obsah, například v lokální konfiguraci Gitu. Volitelný resolver konkrétní služby
může při nastavení nabídnout účet získaný z autentizovaného kontextu pro tento
origin. Samotný jiný přihlášený účet v hostitelské aplikaci není dostatečný důkaz.
Změna originu nebo zjištěný rozpor identity musí být viditelný a nesmí tiše
přesměrovat logy k jinému autorovi. Běžný zápis má fungovat bez síťového dotazu.

Nový záznam má obsahovat autora, zdroj identity (`configured`, `authenticated`,
`unknown`) a jednoznačný čas s offsetem. Lokální deklarace není ověřeným auditem
autentizace. Serverový MCP musí identitu odvodit z důvěryhodného kontextu svého
volajícího; klientské volné pole `actor` samo o sobě člověka neověřuje. Pokud
server nemá mapování na Git účet, použije výchozí proud a dostupnou identitu
zaznamená bez domýšlení. Credentials ani tokeny se do logu neukládají.

### Čtení a souběh

`recent`, `search`, validace i feedback zahrnou výchozí a všechny osobní proudy.
Výsledky se řadí podle času záznamu, s deterministickým pořadím při shodě,
nikoli podle abecedy autorů. Filtr na autora je volitelný. Případný souhrnný
index je odvozený výstup, ne další společný zapisovaný denní log.

Nové identifikátory musí být jedinečné napříč proudy, například s UUID; původní
ID se nemění. Lokální souběžné přidávání vyžaduje bezpečný zápis, aby se záznamy
neprolínaly. UUID ani lokální zámek neodstraní merge konflikty dvou větví stejného
účtu; tato zbytková vlastnost možnosti B musí být výslovná.

## Důvody

Možnost B odpovídá požadovanému členění podle přispěvatelů a umožňuje postupný
přechod bez přepisování historie. Výchozí větev zůstává použitelná pro staré
nástroje a neurčenou identitu. Úplný pohled vyžaduje společné čtení všech proudů.

## Důsledky

- Jde o průřezový kontrakt, nikoli pouze textovou změnu jednoho skillu.
- Nový čtenář musí být nasazen dříve, než začnou vznikat osobní složky; dnešní
  validátor Helperu je může přeskočit a validátor Project Memory je odmítne.
- Instalace nové sestavy neaktualizuje automaticky materializované projektové
  nástroje. Je nutný audit verzí a řízená aktualizace capability nebo výběru nástroje.
- Účty mohou změnit login. První verze potřebuje pravidlo pro novou identitu nebo
  alias při čtení; historické složky se automaticky nepřejmenovávají.
- Schválení návrhu samo o sobě není cloudová publikace ani migrace klientských projektů.

## Navazující práce

1. Přijmout nebo upravit kontrakt rozložení a lokálního navázání identity.
2. V Repository Foundation upravit nástroj, feedback, skills, referenci architektury,
   README logů, instalační pravidla a šablony. Sdílet resolver cest a identit tam,
   kde to runtime umožňuje; Python a JavaScript ověřovat společnými fixtures.
3. V Orchestrátoru rozšířit validátor, souhrnné čtení MCP, serverový zápis a budoucí
   provisioning. Neměnit historické připnuté šablony bez jejich verzačního postupu.
   Upravit také inventární čtečku.
4. V intranetovém auditu vyřešit přednost staré projektové kopie před novým produktem.
5. Nejprve dodat čtenáře obou formátů, potom aktivovat zapisovače podle účtů.
   Pokrýt offline fallback, dva účty v jednom dni, stejné názvy událostí,
   promíchané staré/nové logy, relativní odkazy, změnu originu a bezpečnost cest.
6. Po změně produktu provést všechny předepsané kontroly, celou lokální sestavu a
   [přípravu filtrované distribuce pro Updater](../../../../Flexideo-orchestrator/docs/agent-context/implementer-distribution-release.md).
   Evidovat obě assembly ID a stav publikace. Registrované instalace ověřit přes
   aktivátor; jejich obsah nikdy ručně neslučovat.
7. Pilotně navázat dva účty, ověřit společný přehled a merge různých osobních logů;
   poté řízeně zavádět do dalších repozitářů. Lokální kopie aktualizovat až po auditu
   jejich změn, nikoli plošným `--force`.

## Stav ověření

Podklad je statický průzkum uvedených aktuálních zdrojů k 2026-12-10. Navržené
rozložení, resolver a nové příkazy nejsou implementované. Žádná sestava nebyla
aktivována ani distribuována a nebyly změněny přístupy nebo historie klientů.
