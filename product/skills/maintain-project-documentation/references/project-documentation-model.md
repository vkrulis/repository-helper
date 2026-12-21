# Referenční model projektové dokumentace Flexideo

Kmenové členění a publikační hranice autoritativně určuje
[standard přijatý 21. 12. 2026](client-documentation-layout.md).
Níže uvedená technická pravidla jej doplňují; provoz patří do neveřejné
interní oblasti a business průběhy k funkčním oblastem aplikace.

## 1. Účel a základní hranice

Projektová dokumentace odpovídá na otázku:

> **Co dnes v aplikaci máme a jak to funguje?**

Project Memory epik odpovídá na jinou otázku:

> **Proč jsme změnu otevřeli, co jsme zjistili, rozhodli, provedli a ověřili?**

Proto je v Project Memory základní hranice:

~~~text
project/
├── epics/
│   ├── EPIC-0001/
│   └── EPIC-0002/
└── visions/

docs/
├── index.md
├── aplikace/
├── datovy-model/
├── integrace/
├── uzivatelska-prirucka/
├── zadavaci-dokumentace/
├── assets/confluence/
├── internal/
└── reference/
~~~

`docs/` je sdílená čtenářská dokumentace celé aplikace napříč epiky. Aplikační
výklad popisuje současný stav; zadávací oblast samostatně uchovává sdílené
podklady a označenou historii jednání. Analytickou historii a schválení řídí
Git a Project Memory, nikoli pouhá publikace stránky.

## 2. Integrační rozhodnutí po revizi návrhu z XDS authoringu

Zdrojový návrh `client-application-documentation-proposal.md` z 28. 10. 2026 byl
obsahově zrevidován proti tomuto modelu. Přijímají se jeho významové hranice, identity,
karty, typed relations, coverage a refresh pravidla. Ruční výklad patří v Project Memory
přímo do `docs/aplikace/`, nikoli do druhého stromu `docs/agent-context/application/`.

Cílové společné členění reference zpřesňuje [ADR-0018](../../../../docs/agent-context/decisions/0018-jednotna-projektova-reference-a-fdi.md).
Původní návrhové rodiny `application/`, `comex/`, `usage/` a `indexes/` se tím
nenastavují jako kanonické cesty. Detail jejich technických karet zůstává použitelný.

## 3. Dvě dokumentační vrstvy v `docs/`

### 3.1 Kurátorovaný lidský výklad

~~~text
docs/
├── index.md
├── aplikace/
├── datovy-model/
├── integrace/
├── uzivatelska-prirucka/
└── zadavaci-dokumentace/
~~~

Tato část vysvětluje účel, business význam, scénáře, odpovědnosti, výjimky,
akceptaci a provozní souvislosti. Ruční text se váže na stabilní identity technických
prvků, ale při refreshi technické reference se nepřepisuje.

### 3.2 Jednotná technická reference

`docs/reference/` soustřeďuje aktuální technické definice z více zdrojových prostředí
a zpřístupňuje je člověku i AI agentovi. Jednotlivé reference jsou Markdown.

~~~text
docs/reference/
├── fdt/          # Replicator: definice typů dokumentů
├── tables/       # Intranet: konfigurace přehledů
├── actions/      # Intranet: konfigurace akcí
├── processes/    # Intranet: definice procesů
├── pages/        # COMEX / DocuEdit: definice stránek
└── FDI.sqlite    # připravovaný index elementů a vazeb aplikace
~~~

Příklady jmen karet jsou `tables/4567.md`, `actions/vystavit_fakturu_4568.md`,
`processes/4565.md` a `pages/4564.md`. Stabilní technická identita se však nesmí
odvozovat jen z názvu souboru; konkrétní klíče určí kontrakt producenta.

Zatím se produkčně vytváří pouze `fdt/`. Replicator v ní má vlastní vnitřní
strukturu s `fdt/<name>.md`, manifestem a indexy; návrh ji nepřejmenovává.
Ostatní rodiny a SQLite jsou cílové. Bez producenta, manifestu, původu, revizí
a pravidel obnovy se nesmějí vydávat za kanonicky vytvořené. Piloty patří do stagingu.

## 4. Matice autorit

| Otázka | Primární autorita | Dokumentace |
| --- | --- | --- |
| Co je požadováno a proč? | aktivní/uzavřený epic | odkazuje, nekopíruje pracovní stopu |
| Jaká je současná Current Truth? | `context/` + potvrzené promotion | shrnuje ji pro publikum aplikace |
| Jaké FDT a segmenty existují? | XDS | používá generovanou FDT referenci |
| Jak jsou XDS segmenty mapovány do DB? | DAD odvozený Replicatorem | vysvětluje významné fyzické mapování |
| Jak je složen intranet? | x-item + saved settings + registry/buildy | odvozuje aplikační technickou referenci |
| Jaké UI se skládá? | COMEX/CXD + registry komponent | odvozuje prezentační technickou referenci |
| Co je opravdu nasazeno? | konkrétní instance/release/runtime | uvádí prostředí a datum ověření |
| Jak se aplikace provozuje? | deployment/runtime konfigurace vlastníků | provozní návod bez secrets |
| Jaký je business účel? | potvrzené projektové zadání a doménová revize | ručně udržovaný funkční výklad |

Významy platformních XML uzlů zůstávají u příslušných authoringů. Projektová dokumentace
popisuje jejich **konkrétní použití v klientské aplikaci**, nikoli znovu platformní syntaxi.

## 5. Definition-driven osa Flexidea

~~~text
XDS
 ├── definuje FDT a jejich strukturu
 ├── deklaruje zdroje, přístupy a chování
 └── je vstupem pro Replicator
        │
        ├── FDT
        ├── DAD
        ├── formulářové a konfigurační artefakty
        └── instalovatelnou verzi

Intranet
 ├── x-item hlavičky a strom
 ├── saved settings
 ├── přehledy / tabulky
 ├── UI nástroje
 ├── akce / transformace
 └── procesní uzly a vazby
        │
        ▼
COMEX/CXD
 ├── stránky a rámce
 ├── komponenty
 ├── modifikátory
 ├── šablony
 └── navigace / event connections
        │
        ▼
runtime konkrétní role / prostředí
~~~

Základ projektové dokumentace je proto propojená mapa:

> **data → aplikační funkce → použití v UI**

## 6. Generovaná FDT reference

`docs/reference/**` je pro webový editor celé pouze ke čtení. Stejné omezení platí
i pro existující `docs/references/**`. Markdown obou sekcí se publikuje spolu
s ostatními projektovými stránkami, ale změny provádí jen
Replicator nebo jiný určený producent přes projektový Git a následný build.
Obnova reference se řídí release nebo výslovným refreshem jejího producenta;
běžná editace autorské stránky ji nespouští. Replicator již při FDT používá
selektivní tvorbu změněných Markdownů s úplným indexem a manifestem.
`docs/datovy-model/**` je autorský, editovatelný výklad, který na tuto referenci
odkazuje. Výchozí publikační výběr šablony tvoří `docs/index.md` a sekce
`aplikace`, `assets`, `datovy-model`, `integrace`, `reference`,
`uzivatelska-prirucka`, `zadavaci-dokumentace`. `assets` obsahuje pouze
přílohy bez stránek a navigační sekce. `_meta`, `agent-context` a `internal`
jsou vždy neveřejné.
Projekt může výběr výslovně upravit v `docs/_meta/publication.json` pomocí
kontraktu `flexideo-project-documentation-publication/1` a pole `sections`.
Jiné oblasti `docs/` se bez této volby nevydávají.

Replicator vlastní současný balík pod:

~~~text
docs/reference/fdt/
├── manifest.json
├── index.md
├── fdt/
│   ├── index.md
│   └── <name>.md
└── indexes/fdt/
    ├── segments.jsonl
    ├── by-xds-id.json
    └── documents.jsonl        # volitelné/cílové doplnění producenta
~~~

Dnešní potvrzené minimum je manifest, Markdowny FDT a segmentové indexy.
`documents.jsonl` je vhodné cílové rozšíření pro explicitní klasifikaci typů;
skill nesmí jeho existenci předstírat.

Reference je odvozená. Nenahrazuje autorské XDS ani nezávislý business kontext.

### Datový FDT

Současný Replicator má technickou klasifikaci databázového dokumentu: finální
`DocumentDef`, který je ve `Definition_Group`, nemá neprázdné `view-of` a není
pseudo typem.

Tuto klasifikaci má publikovat producent nebo ji má dodat ověřený XDS specialista.
Projektová dokumentace ji nesmí znovu heuristicky odvozovat jen z jména, tabulky nebo
labelu.

## 7. `docs/datovy-model/`

Tato oblast není ruční kopií XDS.

Uvádí účel struktur a doložený stav konkrétních instancí, zejména produkce.
Odlišné DEV/testovací a historické větve se nesmějí vydávat za obsah PROD.

Doporučené stránky:

~~~text
docs/datovy-model/
├── index.md
├── datove-objekty.md
├── vztahy.md
├── stavove-modely.md
├── ciselniky.md
└── fyzicke-mapovani.md
~~~

### Datové objekty

Kurátorovaný seznam významných business objektů odkazuje na FDT reference a může uvést:

- business název;
- FDT name;
- XDS ID;
- účel;
- životní cyklus;
- citlivost/retenci podle relevance;
- odkaz do `reference/fdt/`.

Technické segmenty a pole se neopisují ručně.

### Vztahy

Rozlišujte:

1. business vztah potvrzený doménou;
2. technickou XDS referenci;
3. DAD/databázovou vazbu;
4. použití aplikační funkcí nebo UI.

Join nebo shodný DAD path sám neprokazuje business kardinalitu.

### Fyzické mapování

~~~text
business objekt
  → FDT
  → XDS segment
  → DAD array / field
  → SQL tabulka / sloupec
~~~

DAD je databázový obraz, ne nezávislý zdroj návrhu.

## 8. `docs/aplikace/`

Tato oblast je **ručně kurátorovaný výklad aktuální aplikace**. Technické karty, které
mají být regenerovatelné z instance, patří po implementaci producenta do
příslušných rodin `docs/reference/tables/`, `actions/`, `processes/` nebo `pages/`.

Doporučené členění:

~~~text
docs/aplikace/
├── index.md
├── architektura.md
├── strom-aplikace.md
├── uzivatelske-rozhrani.md
├── role-a-pristupy.md
├── funkce/
│   └── <stable-key>.md
└── scenare/
    └── <stable-key>.md
~~~

### Funkce

Funkce vysvětluje business cíl a používá odkazy na technické identity:

- role a odpovědnosti;
- vstupní místo/stránku;
- používané přehledy a akce;
- vstupní/výstupní FDT;
- běžný průchod a výjimky;
- akceptační příklady;
- odpovědného člověka a datum doménového potvrzení.

### Scénář

Scénář je uživatelský nebo provozní průchod konkrétní funkcí. Nemá nahrazovat technickou
kartu přehledu, akce ani COMEX stránky.

## 9. Intranetové referenční karty — cílový návrh

`tables/`, `actions/` a `processes/` jsou samostatné pohledy na intranetové
konfigurace. Karty se odvozují z x-itemů, saved settings, registrací, buildů a
procesních vazeb. U každé karty se zachovává stabilní identita, scope, původ,
revize zdrojů, čas sběru, coverage a nevyřešené vazby. Jedna hlavička nebo jeden
XML setting nepředstavují nutně celou funkční entitu.

## 10. COMEX stránky — cílový návrh

`pages/` obsahuje odvozené karty stránek z COMEX / DocuEdit. Karta rozlišuje
zdrojovou definici, projekci generátoru, nasazenou CXD a runtime ověření.
`on_comex=true` samo o sobě nedokazuje existenci stránky ani její viditelnost.
Obsah a identity karet rozvádí [aplikační a COMEX reference](application-comex-reference.md).

## 11. FDI — připravovaný společný index

`docs/reference/FDI.sqlite` má být obnovitelný vyhledávací a vazební index
nad celou referenční dokumentací. Příklad dotazu: pro konkrétní element faktury
najít přehledy, akce, procesy a stránky, které jej používají, a potom načíst jen
relevantní Markdown karty.

Index musí zachovat typed relations, identity a původ každé hrany. Rozlišuje
deklarované použití, odvozenou vazbu a runtime ověření; nevyřešená vazba se
nesmí změnit na negativní zjištění. Každý dotaz potřebuje scope, stav pokrytí
a revize zdrojů. FDI není primární autoritou definic ani jejich ruční kopií.

Aktivní část FDI je plánována na Linux VPS vedle zkušebního Flexideo COMEX MCP
(vývojový repozitář `FCL-pilot`). Starší pilotní SQLite tohoto repozitáře není
FDI. `docs/reference/FDI.sqlite` je navržený projektový artefakt/snapshot; jeho
vztah k běhové databázi na VPS a ke stažitelným SQLite indexům aplikací na
`https://apps.flexideo.cloud/fdi/` musí určit synchronizační kontrakt. Přímý zápis
do projektových repozitářů na GitHubu pod účtem `flexideo` je zatím pracovní záměr.

Vlastník generování, databázové schéma, atomický refresh, manifest a pravidla
verzování binárního souboru v Gitu zůstávají k rozhodnutí s producenty. Tato
capability FDI nevytváří.

## 12. Oddělené grafy a typované vztahy

Nikdy neslučujte do jedné vazby:

- navigační rodičovství;
- settings link;
- záložku;
- MTP členství;
- procesní členství;
- procesní výstup;
- UI otevření;
- UI vyvolání akce;
- deklarované volání akce;
- staticky nalezené volání;
- typové čtení/zápis/matching;
- segmentové použití;
- projekci intranet → COMEX;
- složení stránky;
- použití šablony.

Každá hrana má mít zdrojovou a cílovou identitu, druh, podmínku, stav rozlišení a
důkaz. Stavy typu `resolved`, `ambiguous`, `dynamic`, `missing` nebo
`out-of-scope` se nesmějí převést na jednoduché true/false bez evidence.

## 13. Identity, které se nesmějí sloučit

- **X-item:** instance + document scope + oblast + PDK; `auto_id` zvlášť.
- **Setting:** instance + type/oblast + tb-id + user + language.
- **Akce:** PDK registrace, technické jméno transformace, autorský setting a build jsou
  samostatné identity.
- **Proces:** kontejner má vlastní auto_id; procesní uzel vlastní auto_id; matching na
  procesní uzel není PDK kontejneru.
- **COMEX:** stránka, instance komponenty a plný component source jsou různé entity.
- **Data:** dokumentový typ, DAD/SQL tabulka a intranetový přehled jsou různé entity.

Popisek ani pozice ve stromu nejsou stabilní identity.

## 14. `docs/procesy/`

Tato oblast dokumentuje business a uživatelské procesy, ne pouze x-item `p`.

Jeden business proces může používat více FDT, přehledů, akcí, procesních uzlů, COMEX
stránek i integrací. Vztah mezi business procesem a technickým procesním kontejnerem
musí být explicitní, nikoli předpokládaný 1:1.

Typická stránka procesu obsahuje:

- účel a trigger;
- role/aktéry;
- vstupní stav;
- hlavní kroky;
- alternativy a výjimky;
- stavové přechody;
- FDT/data;
- UI komponenty;
- akce a automatizace;
- integrace;
- výsledný stav;
- odkazy na technické reference.

## 15. `docs/integrace/`

Každá integrace má podle doložené implementace uvést:

- účel a vlastníka protistrany;
- směr/trigger;
- protokol/transport;
- autentizaci bez secrets;
- vstupní/výstupní FDT a mapování;
- konkrétní akci/službu/registraci;
- synchronní/asynchronní režim;
- timeout/retry/idempotenci;
- chybové stavy;
- testovací/provozní prostředí;
- monitoring a odpovědnost.

Přesný kontrakt vlastní strojově čitelný artefakt, pokud existuje; Markdown jej
vysvětluje a odkazuje na něj.

## 16. `docs/provoz/`

Doporučené oblasti:

- prostředí a instance;
- release/deployment;
- konfigurace bez secrets;
- monitoring/alerting;
- plánované úlohy a joby;
- zálohy/obnova;
- incident/troubleshooting;
- rollback;
- externí provozní závislosti.

Dokumentace musí rozlišit **definováno**, **vydáno** a **nasazeno**.

## 17. Společná hlavička technické karty

Generovaná nebo odvozená technická karta má nést alespoň:

- stabilní identitu;
- popisek;
- účel, pokud je potvrzen;
- scope aplikace/instance/role/jazyka;
- revize/otisky zdrojů;
- čas sběru;
- stav aktuálnosti;
- stav ověření;
- coverage;
- odkazy na zdroje;
- známé mezery.

Ruční business účel má vlastní revizi a nesmí být při regeneraci technické karty ztracen.

## 18. Aktuálnost a coverage

Verze aplikace, hash zdroje a čas sběru jsou rozdílné údaje.

Pravidla:

- změna settingu může změnit dokumentaci bez nové replikace;
- změna registrace/buildů může změnit akce bez změny XDS;
- COMEX regenerace/PageEdit může změnit UI bez změny datového modelu;
- změna parseru/resolveru může vyžadovat nové vyhodnocení nezměněných zdrojů;
- smazání lze potvrdit až po úplném úspěšném sběru stejného scope;
- nedostupný zdroj se nesmí vyhodnotit jako „nepoužívá se“;
- více čtecích dávek není automaticky transakční snapshot.

Z „nenalezeno“ lze udělat „v tomto scope nepoužito“ pouze při doloženém úplném pokrytí.

## 19. Aktualizace po epiku nebo provozní změně

Při ukončení/promotion epiku:

1. identifikujte dotčené současné chování;
2. ověřte výslednou Current Truth;
3. regenerujte producentem vlastněné FDT reference, pokud se změnily definice;
4. obnovte dotčené intranetové zdroje, pokud se měnily settings/registry/buildy;
5. obnovte COMEX projekci, pokud se měnilo UI;
6. ověřte runtime jen tam, kde dokumentace tvrdí skutečné chování/viditelnost;
7. změňte kurátorovaný výklad v `docs/`;
8. historii ponechte epiku a Gitu.

Refresh aplikační nebo COMEX reference nemusí čekat na novou replikaci.

## 20. Minimální kvalita kurátorované stránky

Každá věcná stránka má umožnit zjistit:

- co popisuje;
- komu/čemu slouží;
- jaké technické identity/reference podporují tvrzení;
- jaký projekt/aplikaci/prostředí/verzi popisuje;
- kdy byla věcně ověřena;
- co nebylo ověřeno.

Doporučená závěrečná sekce:

~~~markdown
## Zdroje a aktuálnost

- Ověřeno: YYYY-MM-DD
- Scope: <projekt / aplikace / prostředí / role>
- Zdroj: <relativní odkaz nebo identita artefaktu>
- Omezení: <co tento zdroj nedokazuje>
~~~

## 21. Co do `docs/` nepatří

- pracovní otázky a hypotézy;
- syrové důkazy;
- úplné FAAM Decision Records;
- checkpointy a session logy;
- credentials a produkční osobní data;
- ručně upravená kopie generované reference;
- runtime tvrzení odvozené pouze z `on_comex`, access atributu nebo existence settingu;
- generovaný katalog bez provenance a známého producenta.

## 22. Zdrojové podklady a jejich stav

Tento model byl revidován 2026-10-28 proti:

- `Flexideo-XDS-authoring-workspace/docs/agent-context/client-application-documentation-proposal.md`
  z větve `develop`, blob `d604e20506ee333137b252d85eb0c20b2a3d6eb4`;
- jeho ADR-0027, který je nadále `proposed`;
- Replicator `application-documentation-index-architecture.md` a ADR-0046, rovněž proposal
  pro společný usage/index kontrakt;
- Intranet authoring application-tree/action dokumentaci;
- COMEX authoring architekturu a kanonický validační skill;
- existující FDT reference kontrakt a epic-first Project Memory kontrakt.

Proto se obsahové principy přijímají do této capability, ale **nové generované rodiny
`application/comex/usage/indexes` se nevydávají za implementované ani za již přijatý
packager kontrakt**.
