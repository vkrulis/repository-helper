# Agentní vývoj a dokumentace projektů nad Flexideem

Zápis ze schůzky Václav Kruliš / Vojta Sotona · Dec 16, 2026 · @Vojtěch Sotona

## Shrnutí

Každý projekt nad Flexideem má mít jediný zdroj pravdy: git repozitář projektu (větev main), ze kterého se dokumentace publikuje na web a ze kterého agent bere kontext.

- **Zdroj pravdy:** repozitář projektu, jen větev `main`, bez develop. Web s dokumentací je jen zobrazení repozitáře; úpravy na webu se ukládají zpět do gitu.
- **Tři vrstvy dokumentace:** (1) popisy přímo v intranetu u definic, přehledů a akcí, (2) referenční manuál generovaný replikátorem do repozitáře, (3) uživatelská dokumentace, která přijde později.
- **Role agenta:** po změně (ruční nebo agentní) dostane pokyn „zdokumentuj“, dohledá si user story a rozdíl, doplní popisy, aktualizuje dokumentaci a publikuje ji.
- **Zadání:** větší témata vznikají jako EPICy přes Flexideo průvodce v projektové paměti; storky se mají zakládat rovnou pod témata v Headworku, ideálně agentem ze zápisu schůzky.
- **Blokátor:** Vojtova replikace Wonderlandu nebere definice z G:, proto v repozitáři chybí reference dokumentových typů. Nastavení se domluvilo na dnešní odpoledne.

Přepis z Fathomu je místy nesrozumitelný (rozpoznávání řeči). Sporná místa jsou v sekci Nejasnosti. [Záznam schůzky](https://fathom.video/calls/937757037)

## Zápis ze schůzky

Účastníci: Václav Kruliš, Vojta Sotona. Délka cca 28 minut, projekt na ukázku Wonderland.

### 1. Repozitář jako jediné místo pravdy

- Každý projekt má git repozitář. Pracuje se rovnou na větvi `main`; develop větev by neměla být.
- Z repozitáře se publikuje dokumentační web. Sekce odpovídají tomu, co bylo dřív v Confluence (u Wonderlandu se sekce kvůli importu jmenuje „Test“, je tam i roadmapa).
- Stránky jde upravovat přímo na webu („Upravit stránku“); změna se uloží do gitu. Vojta během schůzky ověřil, že mu úprava funguje.

### 2. Struktura dokumentace v repozitáři

- Složka `docs` obsahuje **meta**, která řídí, co se smí zveřejnit.
- Veřejné sekce: datový model, historie, integrace, procesy, provoz, uživatelská příručka (číselníky, dokumenty…), historická (zadavatelská) dokumentace.
- **agent-context** je doménová dokumentace pro agenta a obsluhu. Nezveřejňuje se.
- **Reference** je referenční manuál generovaný replikátorem při každé replikaci: dokumentové typy, vedle nich mají být i přehledy, akce a procesy s křížovými odkazy.

### 3. Jak pracuje Václav

- Projekty má lokálně na C: a otevírá je v Claude Code / VS Code. Celou složku si nechal zálohovat na firemní Google Drive (G:). Doporučuje to jako první opatření.
- Citlivá data (např. vzorky k migraci od klientů) jsou v `resources` vyloučená z gitu, takže neodcházejí na GitHub.
- Postup: řeší problém s agentem, po dosažení cíle řekne „udělej dokumentaci“. Agent ji dopíše, aplikuje a promítne na web.
- Pilotně zkouší i dokumentaci výstupů přehledů (sloupce) a hledání, kde je který prvek, přes lokální SQL databázi.

### 4. Popisy přímo v intranetu (první vrstva)

- Na Vojtův dotaz: komentáře ke sloupcům, filtrům a fázím (jak se to dělalo s Jirkou) zůstávají. Jsou zdrojem pro referenční dokumentaci.
- Implementer už má dovednosti doplnit a opravit tyto popisy z kontextu dokumentů, user story a dalších dat. Do dokumentace v repozitáři se pak promítnou při replikaci.
- Intranet sám nic do repozitáře neposílá. Replikátor si podle časových značek stáhne změny a pošle aktualizace.
- Třetí vrstva, uživatelská dokumentace (docu-edit), je zatím stranou; má se na ni navázat později.

### 5. Ruční změna a dokumentace

- Vojta: drobnou úpravu akce je často rychlejší udělat ručně (a šetří tokeny). Václav souhlasí, to bude platit dál.
- Pak stačí říct agentovi „zdokumentuj akci X, udělal jsem změnu Y“. Čím víc kontextu, tím lépe.
- Změna má být popsaná v komentářích user story. Agent si ji umí přečíst v intranetu a umí si udělat rozdíl verzí.
- Intranet umí logovat všechny operace. Počítá se s tím pro MCP server, přes který bude agent pracovat s intranetem za uživatele.

### 6. Zadání, témata a storky

- Flexideo průvodce (součást projektové paměti) zakládá EPICy pro větší analýzy (např. EPIC 01). K EPICu vede analýzu, základní příběh, checkpointy a metodiku a vytvoří z toho zadání.
- Zadání = téma. Musí být přiřazené k projektu; zdroj pravdy je opět repozitář.
- Propojení storek s tématy v Headworku je užitečné, ale ruční psaní je otrava. Nejlepší cesta: agent se napojí na Headwork a storky tam zakládá.
- Vojta: už to tak dělá. Fathom nahrává schůzky (např. s Busem), Claude čte zápisy a zakládá z nich storky v Headworku. Petr má podobně napojení pro timesheety.
- Dohoda: skill upravit, aby se podíval na existující témata a storky zakládal rovnou pod ně; výsledek se má propsat i do dokumentace.

### 7. Proč u Wonderlandu chybí reference

- Dokumentové typy nejsou v repozitáři zdokumentované, protože replikace u Vojty nebere definice projektu.
- Václav má nastavení replikace s cestou na projekt na C:. Ve sdíleném nastavení aplikace Wonderland DEV na G: tato vazba není.
- Řešení (vyzkoušené s Máňou na Velteku): doplnit vazbu do nastavení na G: a mít projekt lokálně i u Vojty na C: (např. složka flexideo-implementations / wonderland). Každá replikace pak přenese definice, seznamy a historii do projektu a agent bude mít aktuální kontext.

## Co umí Flexideo implementer a jak to sedí na Václavovu představu

Skilly pokrývají první vrstvu (popisy v intranetu) a pracovní paměť projektu dobře. Chybí navázání na repozitář s publikovanou dokumentací, na témata v Headworku a na dokumentaci XDS.

Srovnáváno se skilly nainstalovanými u Vojty: `document-flexideo-setting`, `maintain-work-log`, `maintain-decision-records`, `fathom-zapisy` a s pravidly projektu AUTO IN (`AGENTS.md`). Samotný repozitář implementeru u Vojty lokálně není, takže jeho další součásti (replikátor, generátor reference, Flexideo průvodce) jsou popsány jen podle schůzky.

| Krok podle Václava | Co to dnes pokrývá | Stav |
| --- | --- | --- |
| Popisy u přehledů a akcí (nápověda + technická dokumentace) | `document-flexideo-setting`: načte setting živě přes `/solve`, včetně pomocných tabulek, doplní `@descr`, `@long-descr`, `@documentation`, názvy fází, po schválení uloží s kontrolou, že se setting mezitím nezměnil | Pokryto |
| Kontrola logiky při dokumentaci | Týž skill: najde vadné podmínky, mrtvý kód, napevno zadané klíče; nevyřešené zapíše jako „Známé problémy / TODO“ | Pokryto |
| Úpravy akcí agentem | Týž skill v režimu implementace (jen na výslovný pokyn) | Pokryto |
| Popisy v definicích dokumentů (XDS) | Jen konvence v `AGENTS.md` AUTO IN (`documentation`, `comment` u voleb); žádný skill | Chybí |
| Kontext ze user story a rozdílu verzí | AUTO IN čte user story přes skill Timesheety a drží snapshoty v `settingy-akci/`; `document-flexideo-setting` user story sám nenačítá | Částečně |
| Pracovní historie projektu | `maintain-work-log`: denní log v `.logs/RRRR/MM/` | Pokryto |
| Rozhodnutí | `maintain-decision-records`: ADR v `docs/agent-context/decisions` | Pokryto |
| Doménová dokumentace pro agenta | `docs/agent-context` v repozitáři; AUTO IN místo toho používá `project-memory/` | Dvojí struktura |
| Referenční manuál (typy, přehledy, akce, procesy) | Replikátor implementeru; u Vojty zatím nefunguje kvůli nastavení replikace | Blokováno |
| Publikace na web, řízení veřejnosti přes meta | Repozitář implementeru; žádný skill u Vojty | Mimo skilly |
| Storky ze schůzek | `fathom-zapisy` + Headwork; storky zatím nevznikají pod tématy | Částečně |
| EPICy a zadání (Flexideo průvodce) | U Vojty nenalezeno | Chybí |
| Uživatelská dokumentace (docu-edit) | Nic | Později |
| Práce v intranetu za uživatele (MCP server) | Zatím `/solve` s osobním RID | Ve vývoji |

## Návod: agentní vývoj projektu nad Flexideem

Postup sestavený z představy Václava a z toho, co už umí skilly. Kroky, které dnes ještě nejdou, jsou označené.

### Jednorázová příprava projektu

1. Naklonuj repozitář projektu lokálně na C: (např. do složky flexideo-implementations). Pracuj jen na větvi `main`.
2. Nastav zálohování celé složky na firemní Google Drive (G:).
3. Citlivá data (vzorky od klienta, exporty) dávej do `resources` vyloučených z gitu. Tajné hodnoty (RID, tokeny) patří jen do `tools/.env`.
4. Ve sdíleném nastavení aplikace na G: doplň vazbu replikace na lokální projekt, aby replikace přenášela definice, seznamy a historii do repozitáře. *(Domlouvá se 16. 12. odpoledne.)*
5. Ověř, že po replikaci vznikne v repozitáři referenční manuál (dokumentové typy, přehledy, akce) a že se objeví na webu.

### Od schůzky k zadání

1. Schůzku nahraj ve Fathomu.
2. Agent přečte zápis (`fathom-zapisy`), najde v Headworku existující témata projektu a založí storky rovnou pod správné téma. *(Napojení na témata je potřeba doplnit do skillu.)*
3. Větší celek veď jako EPIC přes Flexideo průvodce: analýza, příběh, checkpointy, zadání. Výsledné zadání patří do repozitáře projektu.
4. Rozhodnutí s dlouhodobým dopadem zapiš jako ADR (`maintain-decision-records`).

### Změna v intranetu

1. Malou změnu klidně udělej ručně v editoru. Větší změnu (nebo změnu s analýzou) zadej agentovi v režimu implementace.
2. Do komentáře user story v Headworku napiš, co a proč se změnilo. Agent z toho čerpá kontext.
3. Agent vždy načte aktuální setting živě z DEV; lokální kopie není zdroj pravdy.

### Dokumentace po změně

1. Řekni agentovi: „Zdokumentuj akci/přehled X, změna podle user story Y.“
2. Agent (`document-flexideo-setting`) načte setting i pomocné tabulky, porovná ho se zadáním a nahlásí případné chyby.
3. Zvol: nejdřív opravit, nebo dokumentovat současný stav a chyby zapsat jako „Známé problémy / TODO“.
4. Schval návrh popisů. Agent je uloží jen tehdy, když se setting mezitím nezměnil, a uložení ověří.
5. Při další replikaci se popisy promítnou do referenčního manuálu v repozitáři a na web.
6. Pokud se změnila doménová logika, agent upraví `docs/agent-context` (případně veřejnou sekci jako procesy nebo integrace) a zkontroluje, co smí ven (meta).
7. Agent zapíše záznam do pracovního logu (`maintain-work-log`), commitne a pushne do `main`.

### Pravidla

- Jedno místo pravdy: repozitář projektu. Web a intranetové popisy se z něj odvozují nebo do něj tečou replikací.
- Do repozitáře nikdy tajné hodnoty ani data klientů.
- Agent nemění chování settingu, když má jen dokumentovat.
- Uložení do Flexidea vždy až po schválení konkrétního návrhu.

## Mezery a doporučené úpravy skillů

1. **Storky pod témata.** Do skillu pro Headwork (přes projekt Timesheety) přidat krok: načíst témata projektu, navrhnout zařazení storky a po potvrzení ji založit pod téma. Tohle bylo na schůzce výslovně domluveno.
2. **User story jako vstup dokumentace.** `document-flexideo-setting` dnes chce zadání od uživatele. Doplnit, ať si podle čísla story sám načte popis a komentáře z Headworku a porovná setting s posledním snapshotem.
3. **Dokumentace XDS.** Pravidla pro `documentation` a `comment` u dokumentových typů jsou jen v AGENTS.md AUTO IN. Buď rozšířit skill, nebo vytvořit samostatný skill pro definice, aby se referenční manuál plněl i u typů.
4. **Krok „promítni do repozitáře“.** Po uložení popisů do Flexidea připomenout replikaci, ověřit změnu v referenci a zapsat pracovní log.
5. **Sjednotit strukturu paměti.** AUTO IN má `project-memory/`, deníky a Gitea; Václavova struktura má `docs/agent-context`, `.logs/` a GitHub. Rozhodnout, zda AUTO IN převést na strukturu implementeru (vhodné jako ADR).
6. **Flexideo průvodce.** Získat od Václava skill/postup pro EPICy a zadání; u Vojty není nainstalovaný.

## Nejasnosti k ověření u Václava

Přepis je strojový a některé termíny jsou zkomolené. Tyto věci jsem dovodil z kontextu:

- „Dčka, Nčka, NDT, HDT“: zdá se, že jde o popisné atributy (descr / documentation) u definic a nastavení, případně o soubory definic. Přesný význam ověřit.
- Nástroj, ve kterém běží dokumentační web (v přepisu „Atlas“), a jeho adresa.
- Kde přesně se v nastavení aplikace na G: doplňuje vazba replikace na lokální projekt.
- Zda repozitáře projektů budou na GitHubu, nebo na firemní Gitea (AUTO IN je dnes na Gitea).
- Kdo a kdy spouští replikaci, aby se změny popisů z intranetu dostaly do repozitáře.

## Úkoly

- [ ] Václav + Vojta: nastavit replikaci Wonderlandu u Vojty (vazba v nastavení na G:, lokální projekt na C:) – 16. 12. odpoledne
- [ ] Vojta: po replikaci ověřit, že je v repozitáři a na webu reference dokumentových typů
- [ ] Vojta: upravit skill pro storky, aby je zakládal pod témata v Headworku
- [ ] Vojta: nastavit zálohu lokální složky projektů na G:
- [ ] Václav: poslat Vojtovi Flexideo průvodce (EPICy) a vyjasnit sporné termíny
- [ ] Oba: rozhodnout, zda AUTO IN převést na strukturu implementeru
