# ADR-0018: Jednotná projektová reference a připravovaný index FDI

- Stav: accepted
- Datum: 2026-12-18
- Scope: shared
- Vlastník: správci Repository-helper
- Nahrazuje: —
- Nahrazeno: —
- Souvisí: [ADR-0010](0010-project-documentation-capability.md)

## Kontext a problém

Projektová dokumentace spojuje definice FDT, intranetových přehledů, akcí a procesů
a COMEX stránek. Dosavadní návrh rozděloval budoucí technické karty podle vrstev
`application/` a `comex/` a počítal s oddělenými `usage/` a `indexes/`. Pro čtenáře
i agenta je užitečné jednotné místo s přímo pojmenovanými typy prvků a vazebním
indexem napříč nimi. Produkčně existuje pouze reference FDT.

## Rozhodovací kritéria

- Jedno místo pro aktuální technické reference z různých zdrojů.
- Stabilní identity a dohledatelný původ bez druhého zdroje definic.
- Možnost najít relevantní karty podle vazeb mezi elementy aplikace.
- Zachování existujícího balíku Replicatoru a hranic producentů.

## Zvažované možnosti

### Možnost A: Reference členěná podle technických vrstev

Ponechat návrhové rodiny `application/`, `comex/`, `usage/` a `indexes/`.
Vazby by se četly napříč několika adresáři a kartami.

### Možnost B: Jednotná reference podle typů prvků s FDI

Použít `docs/reference/fdt/`, `tables/`, `actions/`, `processes/`, `pages/`
a připravovaný `FDI.sqlite` jako společný index elementů a typed relations.

## Rozhodnutí

Přijímá se možnost B jako cílové členění projektové technické reference.
Jednotlivé reference jsou Markdown. FDI je odvozený, obnovitelný vyhledávací
a vazební index; pro konkrétní element umožní vyhledat relevantní přehledy,
akce, procesy a stránky a následně jejich karty. Není autorskou definicí.

Aktivní část FDI je plánována na Linux VPS vedle zkušebního Flexideo COMEX MCP,
vyvíjeného v sousedním repozitáři `FCL-pilot`. Jeho historická pilotní SQLite
není FDI. Zápis referenčních Markdownů a případného distribučního snapshotu
FDI přímo do projektových repozitářů pod účtem `flexideo` na GitHubu je zatím
pracovní záměr, nikoli schválený publikační tok. Z plánované adresy `https://apps.flexideo.cloud/fdi/` má být možné stáhnout
SQLite index jednotlivých aplikací. Běhová databáze na VPS, stažitelný soubor
a verzovaný projektový artefakt potřebují jasný synchronizační kontrakt.

Existující struktura `docs/reference/fdt/` a její vnitřní cesty zůstávají
vlastnictvím Replicatoru. Ostatní rodiny a FDI jsou cílový návrh a nevydávají
se za implementované. Jejich producenti, stabilní klíče, schéma FDI, manifest,
refresh a pravidla uložení databáze v Gitu vyžadují navazující kontrakty.

## Důvody

Členění odpovídá otázce, jaká definice konkrétního prvku aplikace právě platí.
Společný index umožní procházet vazby bez načítání celé dokumentace. Zachování
původu, scope a coverage brání tomu, aby chybějící vazba působila jako důkaz
nepoužití.

## Důsledky

- Projekt získává srozumitelné cílové cesty pro budoucí producenty.
- FDI potřebuje koordinovanou obnovu a kontrolu konzistence s Markdown kartami.
- Podrobné karty složek, nástrojů, komponent a šablon zatím nemají určenou
  samostatnou cestu; jejich obsahový model zůstává použitelný.
- Do přijetí produkčních kontraktů zůstávají nové rodiny a SQLite mimo
  kanonický `docs/reference/`.

## Navazující práce

S vlastníky Intranetu, COMEX/DocuEdit a Replicatoru stanovit klíče, formát
karet, typed relations, pokrytí, manifest, atomický refresh a distribuci FDI.
