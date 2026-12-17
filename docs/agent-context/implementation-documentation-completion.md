---
source: repository
repository: "Repository-helper"
title: "Doplnění dokumentace implementačních projektů — 11. 12. 2026"
content_status: reviewed-source-inventory
revised_by: "substantial: archive-completion"
revised_at: "2026-12-11T11:32:41+01:00"
---

# Doplnění dokumentace implementačních projektů — 11. 12. 2026

Revize navazuje na reorganizaci z 10. 12. 2026. Všech 14 výslovně zadaných složek v `C:/flexideo/Implementations/` existuje. Byl porovnán offline archiv všech 1 011 uzlů Confluence, existující projektové převzetí podle prostoru/ID/verze a přítomné lokální definiční typy. Detailní autorita a obsah každého projektu zůstávají v níže odkazované projektové revizi.

Doplněno bylo **166 chybějících stránek, 31 odlišných archivních verzí a 502 příloh**. Původní pracovní stránky, definice, generované reference a sémantický obsah Project Memory nebyly přepisovány. Nové zdrojové kopie jsou v projektových `resources/confluence-completion/`; původ, licence, otisky a výjimky eviduje `resources/confluence-completion-manifest.json`.

## Projekty a převzetí

| Projekt a podrobná revize | Vybrané hlavní / související uzly | Nové stránky / odlišné verze | Nové přílohy | XDS / XCF |
| --- | ---: | ---: | ---: | --- |
| [AutoIN-project](../../../../Implementations/AutoIN-project/docs/agent-context/confluence-completion.md) | 0 / 4 | 0 / 0 | 0 | 1 / 3 |
| [BusermCZ-project](../../../../Implementations/BusermCZ-project/docs/agent-context/confluence-completion.md) | 11 / 5 | 0 / 0 | 11 | 1 / 1 |
| [CRM-demo-project](../../../../Implementations/CRM-demo-project/docs/agent-context/confluence-completion.md) | 0 / 0 | 0 / 0 | 0 | 1 / 1 |
| [ERP-code-project](../../../../Implementations/ERP-code-project/docs/agent-context/confluence-completion.md) | 8 / 0 | 8 / 0 | 27 | 5 / 3 |
| [GhostApp--project](../../../../Implementations/GhostApp--project/docs/agent-context/confluence-completion.md) | 16 / 0 | 0 / 0 | 0 | 0 / 0 |
| [HW-system-project](../../../../Implementations/HW-system-project/docs/agent-context/confluence-completion.md) | 43 / 0 | 43 / 0 | 35 | 1 / 2 |
| [IDS-projects](../../../../Implementations/IDS-projects/docs/agent-context/confluence-completion.md) | 1 / 0 | 1 / 0 | 4 | 1 / 1 |
| [IMG-katapult-project](../../../../Implementations/IMG-katapult-project/docs/agent-context/confluence-completion.md) | 23 / 0 | 0 / 0 | 0 | 0 / 0 |
| [NPSG-project](../../../../Implementations/NPSG-project/docs/agent-context/confluence-completion.md) | 0 / 2 | 0 / 0 | 0 | 1 / 1 |
| [PGSK-project](../../../../Implementations/PGSK-project/docs/agent-context/confluence-completion.md) | 7 / 1 | 0 / 0 | 0 | 0 / 0 |
| [Postbellum-project](../../../../Implementations/Postbellum-project/docs/agent-context/confluence-completion.md) | 9 / 0 | 0 / 0 | 0 | 0 / 0 |
| [Reno-RDO-project](../../../../Implementations/Reno-RDO-project/docs/agent-context/confluence-completion.md) | 679 / 0 | 114 / 31 | 425 | 1 / 1 |
| [Velteko-project](../../../../Implementations/Velteko-project/docs/agent-context/confluence-completion.md) | 5 / 3 | 0 / 0 | 0 | 1 / 0 |
| [Wonderland-project](../../../../Implementations/Wonderland-project/docs/agent-context/confluence-completion.md) | 69 / 5 | 0 / 0 | 0 | 2 / 1 |

## Přiřazení a hranice

- **Interní a organizační vlastník je HW-system-project**: všech 43 uzlů B0–B5 a 35 bezpečně převzatých příloh. [Úplný rozcestník agend](../../../../Implementations/HW-system-project/docs/procesy/interni-agendy.md). Zahrnuje i interní nabídky Domácnost v plusu, Viscofan a Wonderland, společný obchod a delivery; historické projektové výřezy v jiných projektech zůstávají důkazem původu.
- **IDS**: stránka `HEADWORK:406323216`, původně zanořená pod Veltekem, má věcný protějšek v osmi explicitně uvedených typech IDS.xds. Nová vazba je v IDS; historická kopie ve Velteku zůstala zachovaná.
- **ERP**: osm stránek výchozí aplikace je podpůrný srovnávací zdroj. Úplná identita s ERP-code není potvrzená; lokální model zahrnuje i výrobu a účetnictví.
- **RDO**: vybraných 679/679 zdrojových uzlů má odpovídající archivní verzi dostupnou v projektu; doplněno 114 chybějících uzlů, 31 rozdílných verzí a 425 příloh. Platí lokální hranice ADR-0008.
- **Platforma**: obecné COMEX/Intranet/Replicator reference, návrhové vzory a výuka zůstávají u platformních vlastníků a v archivu. Nejde o interní agendu klientské aplikace HW-system.

## Chybějící nebo nepotvrzené vazby

- **Good Energy — vyřešeno navazujícím zadáním**: uživatel určil `GE-projects` a origin `prj_045ec062f0584239a4c32e83371d4528`. Převzaty 3/3 stránky a všech 6 příloh; commit na main byl odeslán a ověřen.
- **ADF–ObA — vyřešeno navazujícím zadáním**: uživatel určil `ADF-projects` a origin `prj_172d411161e74453a6737781b1a4b91d`. Převzata 1/1 stránka s explicitní redakcí účtů, IP adres a odkazů na přístupové profily; commit na main byl odeslán a ověřen.
- **AutoIN, NPSG, CRM-demo**: nejsou samostatné archivní větve; dostupné sdílené zdroje a konkrétní odkaz na CRM demo jsou zdokumentované. NPSG se nezaměňuje s PGSK; GhostApp se nezaměňuje s CRM-demo.
- **GhostApp**: název složky i historický import souhlasí; konkrétní klient zůstává neověřený.
- **Definice k dodání**: XDS i XCF chybí v GhostApp, IMG-katapult, PGSK a Postbellum. Ve Velteku chybí hlavní XCF. Ostatní projekty mají lokální XDS i XCF, což samo nepotvrzuje jejich provozní autoritu.
- `Vyroba-LP-project` existuje nad rámec seznamu; nebyl zahrnut do změn.

## Omezení citlivých zdrojů

Dva řádky historického přihlášení v interním obchodním návodu jsou v nové kopii redigované. Tři přílohy se nově nekopírují: provozní tabulka oprav Viscofan, tabulka odměn RDO a konkrétní e-mailový payload. Jsou evidované u původního zdroje; u dvou RDO příloh existovala již před revizí obsahově shodná kopie, která se nemění. Označený provozní přístup ADF a OAuth odkazy IMG se dále nerozmnožují.

## Ověření a otevřená technická práce

- SHA-256: 759 doplněných nebo upravených souborů PASS; 1583 místních odkazů PASS.
- Přílohy: porovnány otisky všech příloh vybraných zdrojových uzlů proti projektovým dokumentačním a Confluence kořenům; doplněno i 55 souborů, které chyběly u starších převzatých stránek. Jediná dále nepřítomná příloha je výslovně vyřazená provozní tabulka Viscofan.
- Všech 14 projektů: skill collection, orientační architektonický validator a metadata nové doménové revize PASS. Všech pět Project Memory projektů: validator vlastníka PASS.
- Helper: kolekce produktu PASS (23 skills, 3 profily), unittest 71 testů OK / 1 skipped. První běh v sandboxu selhal na oprávnění k dočasným složkám; opakovaný běh mimo sandbox prošel.
- Archiv: 18 unittest testů PASS; validace všech 1 011 uzlů a 5 778 souborů PASS; kolekce skills a architektura PASS. Archiv stále eviduje 70 původně nedostupných příloh (HTTP 404) a tři záměrně vynechané HTML přílohy; offline doplnění tento zdrojový limit neodstraňuje.
- Dokumentační validator: devět projektů PASS. CRM-demo, ERP-code, NPSG, RDO a Velteko mají již existující FDT strom, jehož producent ukládá manifest/indexy mimo cesty očekávané současným validátorem (`docs/reference/fdt/manifest.json`, `fdt/index.md`, `indexes/fdt/*`). Generovaná reference se ručně nepřebaluje. Je třeba sladit kontrakt producenta s validátorem v samostatné práci.
- Velteko: validator navíc odmítá historické `docs/project/` vedle Project Memory, přestože projektová pravidla je výslovně zachovávají jako historii sloučení. Nepřesouvá se automaticky; vyžaduje sladění validátoru s existující historickou hranicí.
- Git diff: 13 projektů PASS; RDO má předexistující trailing whitespace v `definitions/README.md` a `definitions/print-temps/smlouva-produkt.xsl`, kterých se doplnění nedotklo. Nové dokumentační soubory prošly kontrolou otisků a odkazů.

## Provedení a další použití

Zastaralé příkazy v projektových README/AGENTS byly opraveny pro aktuální rozložení `Implementations/` a `develop-sources/`: helper vede přes `../../develop-sources/Repository-helper/product/tools/`, validátor Memory přes `../../develop-sources/Flexideo-orchestrator/product/tools/`. Všech 14 projektů má dnešní append-only pracovní log.

Interní jednorázový nástroj je `toolkit/development/complete_project_documentation_20261211.py`: plán s původními otisky, zobrazení diffů, cílená aplikace pouze do 14 jmenovaných projektů, doplnění příloh a read-only ověření. Před opakováním je nutná nová revize rozsahu; nejde o obecný importér ani publikovatelný produkt.

Zdroj: archiv Flexideo-atlassan-back, commit `416e11e882013e3a7c54a9b564843d24b4c3c8f3`, exporty 27.–30. 10. 2026; formát Markdown a původní přílohy, licence neurčena / soukromý původ. Revize je inventura a zdrojové přiřazení k 2026-12-11; nepotvrzuje runtime ani klientskou akceptaci.

Doménová revize provedena. Obecná Docusaurus dokumentace ani webová publikace neprovedeny. Produkt `product/` se neměnil, takže lokální assembly a distribuce Implementeru nebyly vyvolány.

## Navazující doplnění Good Energy a ADF–ObA

Obě výslovně určené prázdné složky byly nejprve naklonovány z jejich soukromých originů (výchozí main), poté byla převzata historická dokumentace. Celkem jsou tak propojeny všechny projektové větve C1–C10: **823/823 archivních uzlů** má cílový projekt; stránka IDS má navíc doložené věcné přiřazení do IDS.

- `GE-projects` — [b8347ff](https://github.com/flexideo/prj_045ec062f0584239a4c32e83371d4528/commit/b8347ff4214cadc43b38ada48b290bba9290a1e8); dokumentace je v `docs/index.md`, zdrojový snapshot a manifest v `resources/confluence/`.
- `ADF-projects` — [9984717](https://github.com/flexideo/prj_172d411161e74453a6737781b1a4b91d/commit/9984717b23f43bf53ea2974c622ec3ccd72ed760); dokumentace je v `docs/index.md`, zdrojový snapshot a manifest v `resources/confluence/`.

U obou projektů prošly kontroly dokumentace, skill collection, orientační architektury, vlastníka Project Memory, 16 autorských metadat, pracovních logů a staged git diff. Snapshoty a jejich Git bloby mají ověřené SHA-256; 45 místních odkazů je funkčních. `.gitattributes` chrání přesné bajty snapshotů před konverzí konců řádků. Oba checkouty jsou po push čisté.

Analytika, registry a projektová identita zůstaly beze změny. V obou projektech je stále třeba dodat skutečné projektové XDS a XCF. Doménová revize je dokončená; obecná dokumentace ani samostatná webová publikace nebyly provedeny. Produkt helperu se neměnil.
