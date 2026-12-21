# Repository Helper / Repository Foundation

Authoring workspace a publikovatelný produkt pro zakládání, audit, citlivou reorganizaci
a dlouhodobou údržbu repozitářů připravených pro práci lidí i AI agentů.

Jediným zdrojem publikovatelného produktu je [`product/`](product/README.md). Kořen
repozitáře drží interní kontext, ADR, mise, zdrojové podklady a build/release údržbu.
Kořenový `public/` se nepoužívá.

Stav lokálního doplnění klientských podkladů z Confluence uvádí
[revize 14 implementačních projektů z 11. 12. 2026](docs/agent-context/implementation-documentation-completion.md).

Balíček vychází z principů:

> **Jedno místo pravdy + volitelný tenký konektor pro zvolenou platformu.**
>
> **Znalost orientuje agenta, agent volí skill, skill řídí nástroj a nástroj provádí práci.**

Repository-helper rozlišuje čtyři primární typy repozitářů: `development`, `authoring`,
`client-project` a `documentation`. Authoring dále rozlišuje specializovanou roli a
resolution orchestrator; referenčním authoring orchestrátorem Flexideo je
`Flexideo-capability-library`. `Flexideo-orchestrator` je samostatný platformní a projektový
orchestrátor, nikoli autorita authoringového bootstrapu.
Autoritativní produktová pravidla jsou v `product/references/repository-types.md`.

Klientský projekt je nadřazený implementační celek. Dosavadní helper-native analytická
vrstva a Flexideo Project Memory jsou dvě varianty analytické podmnožiny; Project Memory
zakládá MCP s verzovanou šablonou. Helper k ní doplňuje neanalytický klientský obal se
sdíleným `definitions/` a technickými vstupy a respektuje její epiky, Current
Truth a vlastnictví oblastí. Rozsah a instalační pravidla popisuje
[kompatibilita s Project Memory](product/references/client-project-memory-compatibility.md).
Pro aktuální dokumentaci aplikace lze do Project Memory bezpečně instalovat také
`project-documentation`; tato capability nepřidává druhý analytický strom a nemění MCP
stavy ani provisioning.

## Lokální Flexideo Implementátor

[Capability `flexideo-implementer`](product/references/flexideo-implementer-capability.md)
instaluje do klientského projektu tenký zavaděč externího produktu FCL + A–E.
Umístění produktu se registruje jednou pro počítač, mimo Git. Zavaděč se přidává
automaticky s `client-project`, samostatně jej lze doplnit do existujícího repozitáře:

```powershell
python product/tools/agent-infrastructure/repository_architecture.py install-capability "<projekt>" --name flexideo-implementer
```

V klientském projektu pak použijte `activate-flexideo-implementer`. Instalace
neobsahuje produktové skills ani strojovou cestu a podporuje také známou Project Memory.
Při prvním požadavku si agent vyžádá cestu dialogem v chatu, ověří ji a uloží;
v dalších projektech stejného uživatele na počítači už ji zadávat nemusíte.

## Dokumentační capability

Kmenová struktura `docs/` klientských projektů se řídí
[standardem přijatým podle Wonderland 21. 12. 2026](product/references/client-documentation-layout.md).
Rozlišuje funkční oblasti, datový model instancí, integrace, producentem řízenou
referenci, volitelnou příručku a sdílené zadávací podklady; přílohy nemají vlastní
menu a interní části zůstávají mimo web.

Obecná správa Markdownu je ve volitelné [documentation-management](product/references/documentation-management-capability.md).
Obsah vlastní cílový projekt, helper skills a nástroje; Projects vlastní autorizovaný web.
Instalace `repository_architecture.py install-capability <target> --name documentation-management`
je offline, chrání lokální změny a podporuje známou Project Memory bez změn jejího stavu.
Piloty a publikace zatím neproběhly; příprava zůstává na develop.

## Co sada obsahuje

| Skill | Účel |
|---|---|
| `initialize-agent-ready-repository` | Založí nový repozitář podle společné platformně nezávislé struktury. |
| `audit-repository-structure` | Zmapuje stávající repozitář bez změn a navrhne cílové zařazení obsahu. |
| `migrate-repository-structure` | Po schválení plánu citlivě převede existující repozitář do cílové struktury. |
| `add-platform-connector` | Na přání přidá jeden tenký konektor pro Codex, Claude Code, Gemini CLI nebo GitHub Copilot. |
| `validate-repository-architecture` | Ověří strukturu, zdroje pravdy, skills, profily a platformní adaptéry. |
| `maintain-work-log` | Vytváří a prohledává povinnou chronologickou historii materiálních změn. |
| `import-legacy-work-logs` | Převádí historická podtémata do jednotného logu bez ztráty originálu a bez domýšlení faktů. |
| `maintain-decision-records` | Konzervativně spravuje ADR a propojuje je s pracovním logem. |
| `maintain-domain-inventories` | Udržuje regenerovatelné mapy aktuálního stavu kódu v `docs/agent-context/domain/`. |
| `maintain-documentation-sync` | Synchronizuje doménovou dokumentaci s obecnou Docusaurus dokumentací a eviduje revize. |
| `maintain-development-testing` | Zavádí bezpečný, vrstvený a frameworkově neutrální základ testování a diagnostiky. |
| `manage-product-repository` | Zavádí bezpečnou hranici a volitelnou synchronizaci `product/` do Product repository. |
| `maintain-authoring-repository` | Zakládá a udržuje specializovaný nebo orchestrační authoring repository s autoritativním produktem v `product/`. |
| `maintain-client-project-dimension` | Udržuje klientský implementační celek a rozpoznává jeho helper-native nebo Project Memory analytickou podmnožinu. |
| `maintain-client-offers` | Volitelně zakládá a udržuje dohledatelné klientské HTML nabídky včetně validace a preview. |
| `maintain-project-documentation` | Udržuje aktuální dokumentaci klientské aplikace, odděluje ji od epiků a propojuje XDS/FDT/DAD, intranet a COMEX. |
| `activate-flexideo-implementer` | Ověří lokální sestavu Implementátora a zpřístupní FCL bootstrap z libovolného klientského projektu. |

## Cílová struktura repozitáře

```text
repository/
├── README.md
├── AGENTS.md
├── .logs/YYYY/MM/YYYY-MM-DD.md
├── docs/
│   └── agent-context/
├── .agents/
│   ├── profiles/
│   └── skills/
├── resources/
├── toolkit/                 # all exact and executable tools
└── optional adapter for the selected platform
```

Význam jednotlivých vrstev:

- `README.md` – základní orientace pro člověka.
- `AGENTS.md` – společná pravidla práce v repozitáři.
- `.logs/` – kanonická chronologická pracovní historie; aktuální stav patří do `docs/agent-context/` a fyzická historie do Gitu.
- `docs/agent-context/` – autoritativní znalosti o projektu.
- `.agents/profiles/` – kanonické, platformně neutrální definice konkrétních pracovníků.
- `.agents/skills/` – přenositelné opakovatelné postupy ve formátu Agent Skills.
- `toolkit/` – jediný kořen všech exaktních nástrojů; `agent-infrastructure/`, `domain/`, `development/`, `skills/` a `runtime/` oddělují odpovědnosti.
- `resources/` – projektové vstupy pro vyhledávání a analýzu, například data, XML, schémata, snapshoty nebo cizí zdrojový kód.
- `.codex/`, `.claude/`, `.gemini/`, `.github/` – volitelný tenký konektor pouze pro výslovně zvolenou platformu a její vynucení oprávnění.

## Použití

### Repo-scoped použití

Zkopírujte vybrané skills do cílového repozitáře:

```text
TARGET_REPO/.agents/skills/
```

Codex a Gemini CLI tuto cestu načítají přímo. Pro Claude Code lze konektor vytvořit pomocí skillu `add-platform-connector`.

### Uživatelské použití

Celou sadu lze umístit do:

```text
~/.agents/skills/
```

nebo jednotlivé skills nainstalovat podle možností konkrétního klienta.

### Doporučený pracovní tok pro nový repozitář

1. Aktivujte `initialize-agent-ready-repository`.
2. Doplňte skutečné údaje do `README.md`, `AGENTS.md` a `docs/agent-context/`.
3. Popište vstupní zdroje v `resources/README.md`; pokud projekt žádné nemá, ponechte zde účel a pravidla pro jejich budoucí přidání.
4. Přidejte kanonické profily a projektové skills.
5. Přidejte konektor jen tehdy, když je požadován. Při práci v Codexu lze bez jiné preference použít Codex; v neznámém prostředí se zeptejte a nabídněte i variantu bez konektoru.
6. Spusťte `validate-repository-architecture`.

### Doporučený pracovní tok pro existující repozitář

1. Aktivujte `audit-repository-structure`.
2. Projděte migrační mapu a otevřené otázky.
3. Potvrďte nejednoznačné nebo rizikové přesuny.
4. Aktivujte `migrate-repository-structure`.
5. Přidejte pouze požadovaný platformní konektor, případně žádný.
6. Aktivujte `validate-repository-architecture` a spusťte projektové testy.

## Nástroje

Produkt obsahuje pomocné skripty v `product/tools/agent-infrastructure/`:

```bash
python product/tools/agent-infrastructure/repository_architecture.py audit /path/to/repository
python product/tools/agent-infrastructure/repository_architecture.py init /path/to/new-repository --name "Project Name"
python product/tools/agent-infrastructure/repository_architecture.py validate /path/to/repository
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name work-log
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name decision-records
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name domain-inventories
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name client-project
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name project-documentation
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name client-offers
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name documentation-sync
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name development-testing
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name product-repository
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name authoring-repository
# aktualizace již instalované capability po kontrole lokálních změn:
python product/tools/agent-infrastructure/repository_architecture.py install-capability /path/to/repository --name domain-inventories --force
python product/tools/agent-infrastructure/render_platform_connectors.py /path/to/repository --platform codex
python product/tools/agent-infrastructure/validate_skill_collection.py product
python product/tools/work-log/work-log.py validate .
```

Pokud cílový repozitář už obsahuje `.claude/skills/`, instalace capability
automaticky udržuje označenou Claude kopii synchronní s `.agents/skills/`.
Ručně upravené neoznačené kopie se nepřepisují.

Nástroje neřeší doménová rozhodnutí za uživatele. Automatizují pouze bezpečné a deterministické části práce.

## Platformní scénáře

Konektor je volitelný a vytváří se pouze pro zvolenou platformu. Pokud není preference uvedena a práce probíhá v Codexu, lze použít Codex. V jiném nebo neznámém prostředí je nutné se zeptat; platnou odpovědí je i žádný konektor. Nikdy se bez požadavku nevytvářejí konektory pro více platforem.

Codex konektor doplňuje zejména `.codex/config.toml` a případné profily v `.codex/agents/`. Samotné `AGENTS.md` a `.agents/skills/` často postačují, takže ani v Codexu není nutné vytvářet prázdnou či nepotřebnou konfiguraci.

Další podporované scénáře:

- Claude Code: `CLAUDE.md`, `.claude/agents/` a zpřístupnění kanonických skills v `.claude/skills/`.
- Gemini CLI: `GEMINI.md`, volitelná `.gemini/settings.json`; `.agents/skills/` je podporovaná interoperabilní cesta.
- GitHub Copilot: `.github/copilot-instructions.md` a `.github/agents/*.agent.md`.

Podrobnosti jsou v `product/references/platform-connector-scenarios.md`.

## Důležité zásady

- Starý soubor se nepřesouvá jen podle názvu; nejprve se určí jeho skutečná funkce.
- Migrační skill musí zachovat historii pomocí `git mv`, kdykoli je to praktické.
- Generované adaptéry se neupravují ručně.
- Citlivé hodnoty, tokeny a lokální osobní konfigurace se necommitují.
- Textová instrukce není bezpečnostní hranice; práva musí vynucovat platforma, sandbox, operační systém nebo CI.
- `docs/agent-context/` je dokumentace projektu, ne skladiště promptů.
- Všechny nástroje pod `toolkit/` musí být použitelné bez AI; `.agents/` nesmí obsahovat spustitelné nástroje.

## Stav konvencí

Platformní formáty se vyvíjejí. Scénáře v tomto balíčku byly ověřeny k **2026-07-21**. Před změnou generátorů zkontrolujte aktuální oficiální dokumentaci příslušné platformy.
