# Architektonická rozhodnutí

Tato složka obsahuje stručné a trvalé záznamy architektonicky významných rozhodnutí (ADR). ADR vysvětluje kontext, zvažované možnosti, přijaté rozhodnutí a jeho důsledky; chronologický záznam provedené práce patří do `.logs/`.

## Kdy ADR vytvořit

ADR vytvořte střídmě: musí existovat alespoň dvě rozumné možnosti a rozhodnutí musí být dlouhodobé, průřezové, obtížně vratné nebo významně omezovat budoucí práci. Lokální opravy, mechanické refaktoringy a snadno vratné implementační detaily patří pouze do pracovního logu.

Použijte skill `maintain-decision-records`. Každý vznik nebo změnu stavu ADR propojte s odpovídajícím denním záznamem v `.logs/YYYY/MM/YYYY-MM-DD.md`.

## Konvence

- Každé ADR má povinné pole `Scope: shared|<epic-id>`.
- `shared` znamená rozhodnutí pro celý projekt; `<epic-id>` označuje rozhodnutí jednoho epiku.
- Globální číslo se přiděluje při integraci do sdílené větve. Pracovní návrh může mít dočasný název;
  duplicitní konečné číslo je validační chyba a řeší se před přijetím.

- Název souboru: `NNNN-strucny-nazev.md`; čísla jsou monotónní a znovu se nepoužívají.
- Jeden ADR popisuje jedno rozhodnutí.
- Stavy: `proposed`, `accepted`, `rejected`, `superseded`.
- Přijatý nebo odmítnutý záznam významově nepřepisujte.
- Změnu rozhodnutí zachyťte novým ADR a oba záznamy vzájemně propojte poli `Nahrazuje` a `Nahrazeno`.

## Pracovní historie

- [ADR-0017](0017-contributor-scoped-work-logs.md) — proposed; vyhodnocení denních
  logů podle účtu přispěvatele, zachování výchozích logů a postupné zavedení do Implementeru.

## Dokumentační capability

- [ADR-0019](0019-client-documentation-root-layout.md) — accepted; kmenová struktura klientských docs podle Wonderland, přílohy bez menu a neveřejné implementační oblasti.

- [ADR-0018](0018-jednotna-projektova-reference-a-fdi.md) — accepted; jednotné cílové členění `docs/reference/` a připravovaný odvozený index FDI.
- [ADR-0015](0015-project-documentation-runtime-ownership.md) — accepted; projektový Docusaurus runtime a builder vlastní Orchestrátor, Helper distribuuje jen projektové skills a read-only nástroje.
- [ADR-0012](0012-documentation-management-and-project-memory-installation.md) — superseded ADR-0015; historické rozhodnutí o lokální instalaci do známé Memory.

## Authoring orchestrator

- [ADR-0016](0016-repository-foundation-jako-produkt-helperu.md) — accepted; `product/`
  je jediný zdroj Repository Foundation a klientské struktury jsou pouze instalační šablony.

- [ADR-0016](0016-repository-foundation-jako-produkt-helperu.md) — accepted; `product/`
  je jediný zdroj Repository Foundation a klientské struktury jsou pouze instalační šablony.

- [ADR-0014](0014-flexideo-implementer-project-activation.md) — accepted; projektový zavaděč lokálního produktu FCL + A–E a registr umístění mimo klientské repozitáře.

- [ADR-0011](0011-fcl-referencni-authoring-resolution-orchestrator.md) — accepted; FCL je referenční authoring-resolution produkt, Flexideo Orchestrator zůstává platformním a projektovým orchestrátorem.
