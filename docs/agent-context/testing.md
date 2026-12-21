# Testování helperu

## Kmenová klientská dokumentace — 2026-12-21

`product/tests/test_project_documentation_tool.py` ověřuje publikační soukromí,
explicitní canonical oblasti, assets bez navigačních stránek a integritu původních
producer SHA. Kolekce Project Memory hlídá přesný allowlist distribuovaného
dokumentačního skillu včetně autoritativního standardu struktury.

## Authoring feedback

`product/tests/test_authoring_feedback.py` používá pouze standardní knihovnu a dočasný
repozitář. Ověřuje strukturální validaci eventu, append-only zápis do denního logu,
odmítnutí duplicitního `event_id`, oddělení `loaded` od `executed`, recovery metriky,
neplatné usage reference a zákaz citlivých klíčů. Scanner je read-only a síť nepoužívá.

## Aktivace Flexideo Implementátora

`test_flexideo_implementer.py` je součástí stejné offline unittest sady. Ověřuje
izolovanou instalaci do běžného klientského repozitáře a obou verzí Memory,
idempotenci, refresh z digestu, zachování lokálních úprav i s force, neznámé layouty,
symlinky (pokud je host povolí), rollback instalace i aktualizace a veřejné CLI.
Aktivační testy používají syntetický verifier pro kontrakt jeho volání; nejsou
druhou implementací FCL integrity. Testují také cesty s mezerami, běh z jiného
cwd bez helperu, registraci, zachování jiných produktů, atomický zápis a změnu sestavy.
`client-project` regrese ověřují automatické přidání zavaděče.
Skutečný MCP kontraktní smoke nadále ověřuje sémantiku po vybavení klientského projektu.
Samostatný lokální smoke lze provést s reálnou instalací a explicitním dočasným
`--registry`; nevyžaduje skutečné klientské credentials ani změnu uživatelského registru.

```powershell
python product/tests/flexideo_implementer_contract_smoke.py --assembly ../../local-products/flexideo-implementer
```

Argument je cesta k instalaci vůči aktuálnímu cwd.
Smoke všechen projektový zápis izoluje do vlastního TemporaryDirectory, registruje
produkt do dočasného registru a z jiné složky ověří jeho skutečný FCL verifier
nad povinným `repository-foundation`, FCL a pěti vrstvami A–E. Unit regrese
samostatně odmítá starší šestiproduktový lock bez Repository Foundation.
Smoke současně ověřuje čitelné entrypointy. Ověření nezávislým VS Code agentem a živá instance nejsou
součástí tohoto smoke.

## Project Memory kompatibilita

Runner: standardní Python 3 `unittest`, bez sítě, credentials a klientských dat.
Regrese používají dočasné adresáře s minimálními syntetickými orientačními soubory;
nejsou to plně validní FAAM projekty. Testy ověřují ochranu proti scaffoldingu,
neměnnost sémantických souborů, klasifikaci, výslovné omezení orientační kontroly a
instalaci neanalytického klientského obalu kolem Project Memory. Ověřují vznik
`definitions/`, technických `resources/` a pravidla v `AGENTS.md`, současně
se zákazem druhého `docs/project/` nebo misí. `project-documentation` se instaluje bez
vzniku dokumentačního nebo analytického obsahu.
Nativní klientský scaffold se testuje v odděleném dočasném repozitáři.

```bash
python -m unittest discover -s product/tests -v
```

Volitelný kontraktní smoke používá přímo aktuální generátor a validátor Orchestrátoru
v dočasném adresáři, nikoli jejich zkopírovanou implementaci. Dostupný je s parametrem:

```bash
python product/tests/project_memory_contract_smoke.py ../Flexideo-orchestrator
```

Oba scénáře odstraňují pouze vlastní `TemporaryDirectory`, žádný klientský ani pracovní
repozitář. CI zde nepřibývá. Povinné kontroly kolekce, architektury a logu jsou v AGENTS.md.

## Project documentation capability

Samostatný read-only validátor a inventura mají regresi v
`product/tests/test_project_documentation_tool.py`. Testuje prázdný repozitář,
syntetickou Project Memory s FDT referencí, volitelnou explicitní klasifikaci
`data/view/pseudo`, neplatnou klasifikaci a zákaz helper-native `docs/project/` uvnitř
Project Memory.

## Revize project documentation podle XDS authoring návrhu

Regrese `test_project_documentation_tool.py` nově pokrývá:

- report proposal-stage rodiny `docs/reference/application/`;
- zachování stavu `proposal` místo tvrzení o implementaci;
- varování u kurátorované věcné stránky bez `## Zdroje a aktuálnost`;
- průchod stránky s uvedenou provenance sekcí.

Project Memory instalační regrese zároveň ověřuje distribuci obou přenositelných referencí
skillu bez vytvoření `docs/` nebo zásahu do analytické struktury.

## Dokumentační instalace

Stejný unittest runner zahrnuje `test_documentation_management.py`: neměnnost
projektového obsahu a šablony, idempotenci, aktualizaci z připnutého digestu, lokální
konflikt i s force, neznámé layouty, omezení profilu, poškozený manifest, odmítnutí
symlinků a rollback po chybě zápisu. Syntetické fixture nejsou projektové piloty.
Test vyhledávání zachovává AND/OR a normalizaci diakritiky. Žádný test nevolá cloud.

## Feedback v1.1 a lokální cache

`test_authoring_feedback.py` navíc ověřuje kumulativní checkpointy bez násobení
čítačů, poškozený blok, striktní lidský rating, oddělený detection/recovery kredit,
neuzavřená metadata při OK výsledku, neuložený event, chybějící lokální evidenci,
idempotentní víceprojektový sběr, konflikty identity a rollback celé importní dávky.
Všechny fixture jsou syntetické, SQLite i logy žijí jen v TemporaryDirectory.
Test není modelovou acceptance ani mutujícím testem skutečného Replicatoru.
