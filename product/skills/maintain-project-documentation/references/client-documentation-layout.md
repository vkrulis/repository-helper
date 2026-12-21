# Kmenová struktura klientské dokumentace

Tato přenositelná reference je autoritativní součást Repository Foundation.

Autoritativní standard přijatý vlastníkem 21. 12. 2026 podle projektu Wonderland.
Platí pro klientské projektové repozitáře a jejich dokumentační dovednosti.
Technické kontrakty producentů reference a analytický kontrakt Project Memory
zůstávají u svých vlastníků.

| Cesta v `docs/` | Účel | Distribuce a správa |
| --- | --- | --- |
| `_meta/` | Řídicí metadata, publikační výběr, provenience a migrační záznamy | Neveřejné; `publication.json` vybírá webový obsah, nikoli projektová oprávnění |
| `agent-context/` | Interní doménový a agentní kontext pro implementaci | Neveřejné; neplést s klientským výkladem ani potvrzenou Current Truth Memory |
| `aplikace/` | Funkční oblasti: účel celků, role, přístupy, průběhy a obrazovky | Autorský publikovatelný výklad; Flexideo aplikace je konzistentní celek, nejde o platformní moduly |
| `assets/confluence/` | Obrázky a přílohy převzatých stránek | Pouze podpůrné soubory; bez vlastní sekce, Markdown stránek či kategorií v navigaci |
| `datovy-model/` | Účel a struktura dat aplikace a doložených instancí, zejména produkční | Autorský přehled; odkazuje na referenci, neopisuje úplný katalog polí |
| `integrace/` | Integrace a napojené systémy, jejich účel, směry, smlouvy a omezení | Autorský přehled; bez secrets a bez tvrzení o neověřeném nasazení |
| `internal/` | Interní dokumentační zóna implementačního týmu | Neveřejné; kalkulace, pracnost, implementační a provozní runbooky |
| `reference/` | Generované FDT, akce, tabulky, procesy, stránky a napojení FDI | Publikovatelné výstupy producentů; ruční ani online úprava není přípustná |
| `uzivatelska-prirucka/` | Návody podle okruhů uživatelů | Volitelné; podklady pro aplikační kontexty i agentní nápovědu, s odkazy do reference |
| `zadavaci-dokumentace/` | Sdílené podklady zadavatele, schůzky, klíčová komunikace, objednávky, odsouhlasený rozsah a roadmapy | Autorská spolupráce s klientem; každý podklad odlišuje návrh, dohodu a historický stav |

`docs/index.md` je společný vstup. README je orientace v repozitáři, nikoli
druhá aktuální obsahová autorita. Prázdné adresáře mohou být drženy `.gitkeep`;
není nutné vyrábět domnělé uživatelské návody nebo referenční karty.

## Hranice publikace

Web je zabezpečený, ale jeho čtenářem může být zadavatel. Publikuje se pouze
výběr v `docs/_meta/publication.json`, například:

```json
{
  "contract": "flexideo-project-documentation-publication/1",
  "sections": ["aplikace", "assets", "datovy-model", "integrace", "reference", "uzivatelska-prirucka", "zadavaci-dokumentace"]
}
```

Přílohy vybrané sekcí `assets` jsou pouze podporované bezpečné soubory pro odkazy
z článků. Markdown a kategorie pod `assets/` nevytvářejí stránky ani sidebar.
Výběr složky není nastavením různých práv jejích podstránek. Neveřejné kořeny
`_meta`, `agent-context` a `internal` nelze publikovat; totéž platí pro zděděné
interní analytické kořeny `project` a `missions`.

Odsouhlasená objednávka nebo klientský rozsah může patřit do sdílené zadávací
dokumentace. Interní cenová kalkulace a odhad nákladů patří do `internal/`.
O zařazení rozhoduje účel a publikum, nikoli pouhá přítomnost čísla či slova cena.

## Aktuálnost a instance

Datový model i reference uvádějí projekt, instanci/prostředí, roli, revizi a čas
ověření. DEV může obsahovat historické nebo testovací struktury, které nejsou
v PROD. Existence lokální XDS ani nejnovější Git commit není důkazem produkčního
nasazení. Pokud PROD není ověřený, omezení musí zůstat výslovné.

Reference má společné rodiny `fdt/`, `actions/`, `tables/`, `processes/` a `pages/`.
FDI je odvozený vazební index, ne nový zdroj pravdy. Umístění nezaručuje dostupného
producenta: nepřipravené rodiny se nevytvářejí jako ruční náhrada generátoru.
Stávající formát, manifesty, SHA-256 a pravidla obnovy určuje producent.

Git musí zachovat původní bajty generovaných balíků. V `.gitattributes` použijte
`docs/reference/** -text` (a při dočasné kompatibilitě také `docs/references/** -text`).
Automatická konverze LF/CRLF jinak zneplatní manifest na jiném operačním systému.
Při nápravě obnovte původní ověřené bajty producenta a znovu je uložte do Gitu;
nepřepisujte digesty podle poškozeného checkoutu. Přílohy chraňte obdobně pravidlem
`docs/assets/confluence/** -text`.

Git musí zachovat původní bajty generovaných balíků. V `.gitattributes` použijte
`docs/reference/** -text` (a při dočasné kompatibilitě také `docs/references/** -text`).
Automatická konverze LF/CRLF jinak zneplatní manifest na jiném operačním systému.
Při nápravě obnovte původní ověřené bajty producenta a znovu je uložte do Gitu;
nepřepisujte digesty podle poškozeného checkoutu. Přílohy chraňte obdobně pravidlem
`docs/assets/confluence/** -text`.

## Zadání, historie a analytika

`zadavaci-dokumentace/` je čtenářská spolupráce se zadavatelem. Publikace zápisu
nepotvrzuje baseline, akceptaci ani promotion do Current Truth. Project Memory
nadále řídí `project/epics/`, `context/` a `application/` svými operacemi.
Odkaz na připnutý výsledek má přednost před kopií analytického registru.

Starší helper-native `docs/project/` a `docs/missions/` mohou do řízené migrace
analytické vrstvy zůstat jako neveřejné kompatibilní kořeny. Tato změna dokumentace
je automaticky nepřesouvá ani nemění jejich sémantiku. Nejsou novými čtenářskými
sekcemi a nesmějí se nově zakládat v Project Memory.

## Převod staršího členění

- `procesy/`: business průběhy začlenit do odpovídající funkční oblasti v `aplikace/`.
- `provoz/`: interní implementační/provozní podklady do `internal/provoz/`; uživatelský návod podle publika do příručky.
- `historie/` a historické importy `domain/`: do `zadavaci-dokumentace/`, s původem a označením historického stavu; neveřejné zdroje zůstávají interní.
- `references/`: kompatibilní generovaný kořen; na `reference/` převést pouze se zachováním bajtů, manifestu a autority producenta.

Přesuny musí zachovat význam, novější online úpravy a Git historii, opravit
odkazy a přílohy a zkontrolovat publikační výběr i producentovy otisky.
Nejednoznačnou autoritu neřešte přepsáním zdroje. Řízená přesměrování jsou v
`docs/_meta/redirects.json` s kontraktem `flexideo-project-documentation-redirects/1`
a polem `redirects` položek `from`/`to`. Zpracování musí podporovat nasazený
publisher: jen existující publikované cíle téhož projektu, bez přepsání skutečné
stránky či assetu. Metadata ani aliasy nevytvářejí položky menu nebo fulltextu.
