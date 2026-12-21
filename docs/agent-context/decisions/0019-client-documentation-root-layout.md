# ADR-0019: Kmenová struktura dokumentace klientských projektů

- Stav: accepted
- Datum: 2026-12-21
- Scope: shared
- Nahrazuje: žádné; zpřesňuje vymezení obsahu v ADR-0010 a ADR-0018
- Nahrazeno: —
- Rozhodl: vlastník výslovným zadáním po společné revizi Wonderland
- Zpřesňuje: ADR-0010, ADR-0018; nemění autoritu Project Memory ani producentů reference

## Kontext a varianty

Dosavadní členění oddělovalo procesy a provoz jako hlavní veřejné sekce,
nepojmenovávalo společnou zadávací dokumentaci ani samostatnou politiku příloh.
Varianta zachovat tento model by neodpovídala skutečnému čtenářskému členění
Wonderland. Vlastník zvolil společný standard pro všechny klientské projekty.

## Rozhodnutí

Autoritativní produktový výklad je
[kmenová struktura](../../../product/references/client-documentation-layout.md).
Obsahuje deset pojmenovaných kořenů včetně explicitně neveřejných oblastí,
funkčních celků, instančně určeného datového modelu, sdíleného zadání,
volitelné uživatelské příručky a producentem vlastněné reference.
`assets/confluence` nese přílohy bez čtenářských stránek či kategorie v menu.
Publikační allowlist a serverová práva jsou samostatné mechanismy.

## Důsledky

Foundation spravuje model a dovednosti, FCL na něj odkazuje při resolution,
Orchestrátor prosazuje webové hranice. Projekty přebírají řízenou migrací;
lokální sestava se obnovuje úplným assemblerem, nikoli ručním kopírováním.
Historické soubory, online změny, privátní podklady a producer digesty se zachovají.
Analytické kompatibilní kořeny se nepřevádějí bez příslušného kontraktu.
Zavedení struktury samo nenasazuje aplikaci ani nevytváří chybějící generátory.
