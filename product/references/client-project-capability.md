# Klientský projekt s epiky

## Nadřazený klientský projekt a dvě analytické podmnožiny

Primární a nadřazený typ je vždy `client-project`. Sdílený implementační obal obsahuje
zejména `definitions/`, `resources/`, `toolkit/` a Git historii. Kořenové `artifacts/` je
součástí pouze helper-native varianty; v Project Memory je rezervováno jejím kontraktem.
Níže popsaný
strom `docs/project/` je **helper-native analytická podmnožina** podle ADR-0003. Flexideo
**Project Memory** je druhá analytická podmnožina: její epiky patří do
`project/epics/EPIC-NNNN/` a sdílená Current Truth do `context/`. Helper ji nezakládá ani
nepřevádí na helper-native analytický strom.

Před instalací, auditem nebo změnou přečtěte
[kompatibilitu s Project Memory](client-project-memory-compatibility.md). Ta vyhodnocuje
návrhy integrace Replicatoru, mapuje autority a popisuje hranice helperu.
Přenositelnou orientační pomůcku obsahuje
[reference skillu](../skills/maintain-client-project-dimension/references/project-memory.md).

## Model

Klientský implementační projekt je jeden repozitář, jedna historie Git, jedna aplikace a jeden
sdílený zdrojový definiční model v `definitions/`. V helper-native analytické podmnožině se
dlouhodobé ucelené podtéma vede jako mise/epik; v Project Memory jej vlastní její epic kontrakt.

Společný obsah zůstává v projektových kořenech. Obsah specifický pro epik se odděluje jen tam,
kde tím nevznikne druhý zdroj pravdy nebo se nezmění runtime/deployment cesta.

## Strom

```text
docs/project/
├── assignment.md
├── analysis/
├── design/
├── client/
├── traceability.md
└── epics/
    ├── README.md
    └── <epic-id>/README.md

docs/agent-context/
├── decisions/                 # jeden globální ADR registr, Scope rozlišuje epik
└── domain/<epic-id>/          # jen doménová pravda specifická pro epik

resources/epics/<epic-id>/
artifacts/epics/<epic-id>/
toolkit/epics/<epic-id>/
definitions/                   # jedna XDS/XCF větev; neklonuje se podle epiků
```

`<epic-id>` je stabilní slug z malých písmen, číslic a pomlček, například `hypo-calc`.

## Zdroje pravdy

- `docs/project/assignment.md` je jediné živé zadání celého klientského projektu.
- `docs/missions/NN-<epic-id>.md` je řídicí dokument epiku: cíl, stav, priorita, závislosti a
  stručný checklist; není to detailní task tracker.
- `docs/project/epics/<epic-id>/README.md` propojuje misi s konkrétním kontextem, zdroji,
  artefakty, nástroji a implementačními soubory.
- `docs/agent-context/` obsahuje aktuální technickou a doménovou pravdu.
- `docs/agent-context/decisions/` je jeden globální registr ADR. Každé ADR má `Scope: shared`
  nebo `Scope: <epic-id>`.
- `.logs/YYYY/MM/YYYY-MM-DD.md` je jeden append-only denní log pro celý projekt. Každý záznam
  uvádí scope v titulku nebo tagu a patří do stejného commitu jako změna.
- `definitions/` je do přijatého ADR o jiné strategii jediný ručně spravovaný zdroj pravdy pro
  projektovou XDS, XCF a jejich definiční obsah.

## Přístup k instancím

Projektové Flexideo profily používají `credentials/<DEV|TEST|CODE|PROD>/<account>.env`;
skutečné `.env` zůstávají mimo Git. Účet vybírejte explicitně, nikoli procházením
profilů. Kanonický formát v2.2 vlastní vrstva D, soubor
`authoring-tools/contracts/flexideo-client-credentials.md` připnuté FCL sestavy.
Helper distribuuje pravidlo výběru a odkaz na autoritu; parser a síťový klient
zůstávají v D. Webový Basic/Form/OAuth typ je oddělen od Basic/Bearer XML transportu
a explicitní webové login URL. OAuth web s Basic technickým účtem není důvod
automaticky přepisovat typ profilu nebo odstraňovat bezpečnou `/login` URL.

## Pravidla epiků

1. Založte epik jen pro cíl přesahující jednu materiální změnu; drobné úkoly zůstávají v logu
   nebo task trackeru.
2. Založte jednu misi se souborem `NN-<epic-id>.md` a stejné `Epic: <epic-id>`.
3. Založte `docs/project/epics/<epic-id>/README.md` a odkazy na relevantní cesty. Teprve potom
   zakládejte prázdné epikové podsložky pro skutečně potřebné zdroje, artefakty nebo nástroje.
4. Společné soubory neklonujte do epiku. U souboru sdíleného více epiky evidujte vlastnictví a
   vazbu v jejich rozcestnících.
5. Hlavní XDS, XCF a soubory s pevnou runtime cestou nepřesouvejte jen kvůli logickému členění.
6. Každé dlouhodobé rozhodnutí zapisujte jako ADR s globálním číslem a `Scope`. Konečné číslo
   přidělte při integraci do sdílené větve; návrh může mít pracovní název, aby paralelní autoři
   nevytvořili kolizi.
7. Každou materiální změnu commitujte společně s příslušným logem. Běžná práce klientského
   projektu probíhá přímo v `main` sledující `origin/main`; ta je jediným místem pravdy.
   Pomocnou větev použijte jen dočasně pro větší změnu a integrujte ji zpět do `main`.
   Před push načtěte origin a ověřte, že se vzdálená větev neposunula.

## Validace

## Volitelná projektová dokumentace

Klientský projekt může nainstalovat capability `project-documentation`. V Project Memory
používá existující sdílenou oblast `docs/` pro aktuální popis aplikace a nesmí vytvářet
druhý analytický strom vedle `project/epics/`. V helper-native projektu je dokumentace
aktuálního systému rovněž oddělená od `docs/project/`, které zůstává stopou zadání a
realizace. Podrobný kontrakt je v
[project-documentation-capability.md](project-documentation-capability.md).

## Volitelné nabídky

Nabídka není epik. Projekt, který ji skutečně potřebuje, instaluje samostatnou capability `client-offers`; ta přidává `docs/project/offers/`, `resources/offers/`, `public/offers/`, `artifacts/offers/` a `toolkit/offers/`. Nabídka může později odkázat na epik, ale epik ani definiční model se kvůli tomu nekopíruje ani nepřesouvá.

Validátor kontroluje minimální epikovou vrstvu, jedinečnost čísel misí a ADR, formát `Epic` a
`Scope` a existenci kontextu epiku v klientském projektu. Věcnou správnost zařazení posuzuje
odpovědný člověk během review.
