---
source: meeting-and-repository-review
repository: Repository-helper
title: Projektová dokumentace po změně — integrační handoff
content_status: owner-confirmed-direction
revised_by: "substantial: meeting decisions and repository review"
revised_at: "2026-12-16T11:38:00+01:00"
---

# Projektová dokumentace po změně — integrační handoff

Vlastník 16. 12. 2026 potvrdil následující směr na základě
[zápisu ze setkání](../../resources/Agentic-development-and-documentation-meeting-record.md).
Tento rozcestník propojuje vlastníky; jejich technické kontrakty zůstávají u nich.

| Změna | Autorita a vlastník | Plánovaný handoff |
| --- | --- | --- |
| Uzavření verze | XDS/DAD a historie u Replicatoru | [Mise 19 Replicatoru](../../../Flexideo-replicator/docs/mission/19-fakticke-zmeny-a-projektova-dokumentace-pri-uzavreni.md): ověřit konzistentní faktický balík a jeho projektový Git handoff; FDT generuje Replicator. |
| Změna přehledu, akce nebo procesu | Uložený setting a producent B.6 | [Mise 11 Intranet Authoringu](../../../Flexideo-intranet-authoring/docs/mission/11-denni-obnova-projektovych-referenci.md) napojí existující [exportér](../../../Flexideo-intranet-authoring/docs/agent-context/plans/project-reference-documentation.md) na denní invalidace a projektový Git. |
| Denní změny napříč instancemi | FDI ve vrstvě D | [Mise 03 Authoring Tools](../../../Flexideo-authoring-tools/docs/missions/03-denni-obnova-fdi-a-projektovych-referenci.md): VPS, časové značky jako kandidátní filtr, hashová kontrola a invalidace odborných producentů. |
| Stránky COMEXu | COMEX Authoring C.6 | [Mise 05 COMEX Authoringu](../../../Flexideo-comex-authoring/docs/missions/05-comex-page-reference-refresh.md) vede ověření inventáře, producenta a projektového handoffu. |
| Téma a story | HW systém a jeho projektový model | [Mise optimalizace HW systému](../../../../Implementations/HW-system-project/docs/missions/01-optimalizace-hw-systemu-a-story-temata.md): napojit meeting → existující téma → story → trasovatelnost. |
| Kurátorovaná dokumentace a web | Projektový Git a Orchestrator | Skill `maintain-project-documentation` aktualizuje současný výklad; web publikuje jen explicitně vybrané sekce podle [ADR-0087](../../../Flexideo-orchestrator/docs/agent-context/decisions/0087-explicitni-vyber-projektove-dokumentace.md). |

## Hranice aktuálního stavu

- B.6 export tabulek, akcí a procesů existuje jako samostatná Tools úloha; automatické vyvolání replikací ani denním FDI během dosud není doloženo.
- FDI má offline SQLite/Store pilot. Denní VPS běh, změnový kurzor a COMEX producent jsou plánované, nikoli nasazené.
- Projektový Git je autoritou kurátorovaného Markdownu; XDS, uložené settings a COMEX mají své zdrojové autority. Generované reference se neopravují ručně.
- Dokumentační produktová reference Helperu stále označuje jen FDT jako potvrzenou rodinu a popisuje starší výchozí publikační výběr. Při navazující aktualizaci skillu ji sladit s B.6 a ADR-0087 spolu s validátorem; tato revize produkt neměnila.

Wonderland se nastavuje na schůzce 16. 12. 2026 odpoledne. Výsledek nastavení, vytvoření FDT balíku, změnu publikačního manifestu a webový release je nutné doložit samostatným záznamem po skutečném ověření.
