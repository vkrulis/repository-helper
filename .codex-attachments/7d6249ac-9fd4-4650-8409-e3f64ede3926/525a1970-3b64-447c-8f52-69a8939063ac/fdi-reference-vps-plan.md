---
general_documentation: public/supp-fxd-concept-cz/capability-library/authoring-tools/index.md
revised_by: "structural: central PostgreSQL FDI topology"
revised_at: "2026-12-19T21:16:16+01:00"
---

# Společný Linux VPS pro FDI a projektové reference

Stav: vlastníkem potvrzený realizační směr; cílové úložiště FDI bylo 19. 12.
upřesněno [ADR-0009](decisions/0009-centralni-fdi-postgresql-a-sqlite-export.md).
FDI worker je implementovaný v produktu D; Linux pilot a koordinace dalších
referenčních producentů dosud nejsou nasazené. Navazuje
[ADR-0008](decisions/0008-denni-obnova-fdi-a-referenci.md) a
[mise D 03](../missions/03-denni-obnova-fdi-a-projektovych-referenci.md).
Tento plán upřesňuje existující rozhodnutí; nezakládá další misi ani producenta.

Vlastník propojil práci tohoto vlákna s vláknem „Dokumentace tabulek, akcí
a procesů (tap01)“ a potvrdil jeden Linux VPS pro sběr, generování referencí
a FDI Store. Webové zobrazení a publikace zůstávají přes Orchestrátor.

## Rozdělení práce

| Část | Vlastník a výstup |
| --- | --- |
| Denní sběr a koordinace | D: implementovaný FDI worker se dvěma snímky B, úplným sběrem sdílených nastavení, denním E čtením, checkpointem a evidencí běhu; B reference jsou další producent |
| Index polí a jejich použití | FDI v D používá poskytovatele A/B, aktivní PostgreSQL a SQLite export pro jednu aplikaci; význam statistik dodává E |
| Reference tabulek, akcí a procesů | B.6: existující exportér, Markdown a vlastní manifest; [mise B 11](../../../Flexideo-intranet-authoring/docs/mission/11-denni-obnova-projektovych-referenci.md) |
| FDT reference | Replicator: přebírá se identifikovaná vydaná verze, denní job nezavádí druhý generátor FDT |
| Distribuce FDI | D: čtecí HTTPS API pro online dotazy a ZIP export, oprávnění po kódu projektu |
| Projektový Git a web | Stávající handoff a publikační platforma [Orchestrátoru, mise 31](../../../Flexideo-orchestrator/docs/orchestrator/missions/31-project-documentation.md) |

Jeden společný běh neslučuje interní formáty producentů. FDI export descriptor
a B.6 bundle mají vlastní kontrakty; adaptér musí zachovat stejné ověřené
revize settingů a dodat B také potřebné DAD, registrace a procesní kontext.
Samotná SQLite FDI není dostatečným vstupem pro celý export reference.
COMEX stránky se doplní až po ověření producenta C.6 a neblokují první pilot B/D.

## Role na společném hostu

- Koordinační worker má přístup k povoleným instancím, soukromým vstupům,
  PostgreSQL importní roli a projektovému checkoutu. Spouští existující nástroje D/B/E
  a předává výsledky stávajícímu Git/publikačnímu workflow.
- PostgreSQL běží jako služba OS. Čtecí FDI API má vlastní účet a DB roli,
  Bearer oprávnění po projektu a přístup jen k odvozenému indexu. Přístupové
  profily instancí ani projektový Git mu nejsou dostupné. API poslouchá na
  loopbacku za HTTPS proxy; v2 Store zůstává jen starým pilotem.
- Linux plánovač vyvolá denní běh. Přesný čas, timezone a recovery po výpadku
  patří do provozní konfigurace; statistické kalendářní souhrny nadále používají UTC.

Sestavený produkt je připnutý verzí a otiskem; pracovní data a checkouty jsou
mimo jeho adresář. Přístup k aplikacím vyžaduje skutečnou síťovou dostupnost
z VPS. Lokální ERP musí být pro tento test dostupné schváleným spojením;
jeho lokální adresa sama nezakládá dostupnost z jiného počítače.

## Tok jednoho běhu

1. Získat aplikační zámek a načíst poslední potvrzený checkpoint. Ověřit
   instanci, role, scope a XDS/DAD. FDI worker denně čte celý B strom a všechna
   živá sdílená nastavení, nikoli neověřený změnový kurzor.
2. Připravit soukromý revizní vstup. Změny mezi dílčími čteními vykázat nebo
   opakovat; společný běh sám nezaručuje serverovou transakci. Neúplný inventář
   není důkaz smazání. Sběr používá stávající veřejný klient a audit D.
3. Obnovit FDI strukturu jedné zvolené instance transakčně v PostgreSQL.
   Denní statistiky stejného dne nahradit a týden/měsíc přepočítat ze dnů;
   neznámé identity vykázat jako vyloučené a neúplný inventář odmítnout podle
   [cílového kontraktu](../../product/contracts/documentation-index-v3.md).
4. Předat změny B.6 včetně závislých konzumentů a resolverových vstupů.
   Exaktní export běží deterministicky bez modelu. Plánované čtení/export
   samo nespouští anotaci, finalizaci settingu nebo aplikační akci.
5. Ověřit každý výstup a předat reference do správného projektového Gitu.
   Web publikuje Orchestrátor podle projektového výběru obsahu. FDI API čte
   potvrzený PostgreSQL stav a z něj generuje SQLite; výstupy mají vlastní ověření.
6. Zapsat výsledek a checkpointy úspěšných scope. Neúspěšná větev zůstane
   pending/partial/stale a opakuje se nad identifikovanými vstupy; nesmí se
   vykázat jako společně dokončený stav. Poslední dobré výstupy zůstanou dostupné.

Část FDI v krocích 1–3 má CLI a kontrakt v produktu D; kroky 4–5 jsou další
projektová integrační práce.
Evidence běhu má propojit kód projektu a instanci, vstupní hashe,
čas potvrzeného FDI importu, hash manifestu B, projektový commit a stav
webové publikace pro konkrétní commit. Mezi PostgreSQL, Gitem a webem není
společná transakce; jejich stav musí být dohledatelný jednotlivě.

## Ověření a pořadí pilotu

1. Lokální testovací ERP: vybrané přehledy a ukládací akce, procesní kontext,
   aktuální XDS/DAD/FDT; porovnat nalezené vazby s referencemi a ověřit druhý
   shodný běh. Nízký objem místních statistik vykázat jako omezení vzorku.
2. Malá reálná aplikace: ověřit rozmanitost zdrojů, dostupné historické
   statistiky a shodu jejich souhrnů s exportem. Zvolit konkrétní povolený scope.
3. Společný Linux VPS: ověřit dostupnost instancí, závislosti B.6 včetně lxml,
   oba producenty a jejich adaptéry, plánovač, procesní oprávnění, PostgreSQL
   granty, HTTPS FDI API a ZIP export, Git handoff, navazující web a obnovu
   z nezávislé zálohy.

Cesty ke vstupům a projektovému checkoutu musí odpovídat Linux hostu. B.6 umí
explicitní reference-root; případné Windows cesty z XCF vyžadují mapování,
ne automatické převzetí do plánovaného běhu.

Negativní scénáře: změna se zachovaným časem, timestamp bez změny obsahu,
neúplný inventář, výpadek zdroje, souběh, změněná závislá entita, chyba jednoho
producenta, konflikt Git nebo FDI importu a selhání webové publikace.
Úspěšný lokální pilot nenahrazuje Linux a provozní přejímku.

## Co zbývá před nasazením

Úplný inventář a změnový kurzor zdrojů, koordinační worker a adaptér D→B,
trvalé checkpointy/retry, potvrzené Git oprávnění a větve, provozovatel VPS,
DNS/TLS, síťové přístupy k instancím, kapacita, PostgreSQL záloha/obnova a
ověřená mapa názvů akcí na čísla settingů. Připravené v3 CLI/API a jednotky
systemd samy společnou denní službu neposkytují.
