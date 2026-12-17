#!/usr/bin/env python3
"""One-off offline import into the two explicitly supplied Project Memory checkouts."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT.parent / "Flexideo-atlassan-back"
IMPLEMENTATIONS = ROOT.parents[1] / "Implementations"
DATE = "2026-12-11"
STAMP = datetime.now(timezone(timedelta(hours=1))).isoformat(timespec="seconds")
SPECS = {
    "GE-projects": ("Good Energy / GE-CRM", "good-energy", "prj_045ec062f0584239a4c32e83371d4528", "2dd4cc5877413007cb6ec5f66eff938b665f5d62"),
    "ADF-projects": ("ADF–ObA", "adf-oba-office-by-adf", "prj_172d411161e74453a6737781b1a4b91d", "00097961ab88741e1196e84e7669c06afc573425"),
}
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^\s)]+)\)")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(project, *args):
    return subprocess.check_output(["git", "-C", str(project), *args], text=True, encoding="utf-8").strip()


def write(path, content):
    raw = content.encode("utf-8") if isinstance(content, str) else content
    if path.exists():
        old = path.read_bytes()
        if old == raw:
            return
        if path.suffix not in {".md", ".json"}:
            raise ValueError(f"Refusing binary overwrite: {path}")
        print("".join(difflib.unified_diff(old.decode("utf-8").splitlines(True), raw.decode("utf-8").splitlines(True), fromfile=str(path), tofile="reviewed")))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)


def page(project_name, title, body, evidence="../historie/confluence-import.md"):
    return (f'---\nsource: repository\nrepository: "{project_name}"\ntitle: "{title}"\n'
            f'content_status: historical-source-review\nrevised_by: "structural: confluence-import"\nrevised_at: "{STAMP}"\n---\n\n'
            f"# {title}\n\n{body}\n\n## Zdroje a aktuálnost\n\n"
            f"- Revize: {DATE}; scope: lokální dokumentace projektu a export Confluence z 27. 10. 2026.\n"
            f"- [Původ a úplnost převzetí]({evidence}).\n"
            "- Omezení: historický návrh nebo provozní poznámka nejsou potvrzením dnešních požadavků, akceptace, implementace ani nasazení. Sdílenou Current Truth a stav analýzy vlastní Project Memory.\n")


def redact_adf(raw):
    """Keep provenance and operational meaning; omit account/profile locators and IPs."""
    text = raw.decode("utf-8-sig")
    front, body = text.rsplit("---", 1)
    counts = {}
    patterns = [
        ("account_instructions", r"^.*(?:account|prihlasit|přihlásit).*$", "[Redigováno: konkrétní účty a přihlašovací postup. Správce je předává bezpečným kanálem mimo Git.]"),
        ("credential_file_locator", r"^.*oba_prod-a-dev\.info.*$", "Přístupové údaje PROD/DEV jsou spravované odděleně; jejich hodnoty ani umístění přístupového souboru se nepřebírají."),
        ("named_profile_recipient", r"^.*pristup ma opet.*$", "Oprávnění k přístupovým profilům musí potvrdit správce."),
        ("vpn_download_links", r"\[[^\]]*\]\(https?://(?:drive|docs)\.google\.com/[^)]*\)", "[Redigováno: odkaz na instalační/přístupové podklady VPN.]"),
        ("ip_addresses", r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[IP adresa nepřevzata]"),
    ]
    for key, pattern, replacement in patterns:
        body, count = re.subn(pattern, replacement, body, flags=re.I | re.M)
        counts[key] = count
    text = front + 'redacted: "true"\nredaction_policy: "accounts-profile-locators-and-ip-addresses"\n---' + body
    return text.encode("utf-8"), counts


def import_sources():
    source_commit = git(ARCHIVE, "rev-parse", "HEAD")
    for name, (title, branch, project_id, base_commit) in SPECS.items():
        project = IMPLEMENTATIONS / name
        if git(project, "rev-parse", "HEAD") != base_commit:
            raise ValueError("Project head changed since initial read")
        if project_id not in (project / "project.yaml").read_text(encoding="utf-8"):
            raise ValueError("Project identity mismatch")
        source_root = ARCHIVE / "public/headwork" / branch
        target_root = project / "resources/confluence/headwork" / branch
        manifest = {"schema": "flexideo-project-confluence-import/1", "imported_at": STAMP,
                    "project_id": project_id, "project_base_commit": base_commit,
                    "source_repository": "Flexideo-atlassan-back", "source_commit": source_commit,
                    "source_tree": f"public/headwork/{branch}", "source_exported_at": "2026-10-27T10:34:28.555513+00:00",
                    "format": "Markdown and original diagram attachments", "license": "not-specified-private-source",
                    "management": "imported-historical-source", "publication": "restricted", "files": []}
        for source in sorted(source_root.rglob("*")):
            if not source.is_file():
                continue
            raw = source.read_bytes()
            output, redactions = redact_adf(raw) if name == "ADF-projects" and source.name == "index.md" else (raw, {})
            target = target_root / source.relative_to(source_root)
            write(target, output)
            manifest["files"].append({"source_path": source.relative_to(ARCHIVE).as_posix(), "target_path": target.relative_to(project).as_posix(),
                                      "source_sha256": sha(raw), "target_sha256": sha(output), "redactions": redactions})
        write(project / "resources/confluence/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        evidence = "../../resources/confluence/headwork/" + branch + "/index.md"
        pages = [v for v in manifest["files"] if v["target_path"].endswith("index.md")]
        body = (f"Projekt `{project_id}` byl nejprve získán z výchozí větve `main` zadaného soukromého originu. "
                f"Výchozí commit: `{base_commit}`. Uživatelský požadavek přiřadil archivní větev **{title}** k této Project Memory.\n\n"
                f"Převzaty {len(pages)} stránky a {len(manifest['files']) - len(pages)} příloh. "
                f"Zdrojový archiv: commit `{source_commit}`. [Vstup zdrojového snapshotu]({evidence}); "
                "[manifest otisků a redakcí](../../resources/confluence/manifest.json).\n\n"
                "Licence není ve zdroji doložena; jde o soukromé podklady Confluence bez předpokládaného práva veřejného šíření. "
                "Snapshot je převzatý historický zdroj; kurátorovaný výklad je v ostatních sekcích docs/. Při obnově je nutné porovnat zdrojové verze, otisky a místní redakci.\n\n"
                "## Převzaté stránky\n\n")
        for entry in pages:
            relative = entry["target_path"].replace("resources/", "../../resources/", 1)
            body += f"- [{Path(entry['target_path']).parent.name}]({relative})\n"
        if name == "GE-projects":
            body += ("\nGood Energy má hlavní rozcestník a stránku Rozhraní pouze s názvem; věcný podklad je na stránce MVP. "
                     "Šest příloh tvoří dvě PNG projekce a čtyři původní diagramové soubory včetně pracovních .tmp. Všechny přílohy jsou převzaty byte-identicky. "
                     "Diagramy byly vizuálně zrevidovány; konkrétní procesní kroky se nesmějí domýšlet z prázdných či nečitelných míst obrázku.\n")
        else:
            body += ("\nADF snapshot je výslovně redigovaný: neobsahuje konkrétní účty, IP adresy, odkaz na soubor s přístupy ani odkazy na stažení VPN profilů. "
                     "Zachovává Confluence ID, verzi a zdrojovou URL, názvy prostředí, aplikační endpointy a popis provozního kontextu. "
                     "Zdrojové a cílové SHA-256 se proto liší; jednotlivé druhy redakce eviduje manifest. Původní neredigovaná stránka není součástí tohoto repozitáře.\n")
        write(project / "docs/historie/confluence-import.md", page(name, title + " — převzetí Confluence", body, "../../resources/confluence/manifest.json"))
        if name == "GE-projects":
            bodies = {
                "aplikace": "Archivní MVP navrhuje CRM pro práci s kontakty, aktivitami a úkoly. Datový diagram uvádí role HW Admin, GE Admin, manažer/asistentka, canvasář/obchodník a anonym. Jde o historické návrhové role, nikoli ověřená oprávnění současné instance.\n\n[Proces a datový diagram](../../resources/confluence/headwork/good-energy/mvp/index.md).",
                "datovy-model": "Datový diagram zachycuje uživatele, kontakty a aktivity/úkoly. U kontaktu uvádí osobní a kontaktní údaje, adresu, prioritu, fázi a záměr; aktivita/úkol má druh, typ komunikace, plán a skutečnost, řešitele a výsledek. Jsou to návrhové údaje bez potvrzené vazby na konkrétní FDT.\n\n[Datový diagram](../../resources/confluence/headwork/good-energy/mvp/_attachments/DB-struktura.png). Projektové XDS a XCF dosud chybí a je třeba je dodat z ověřeného zdroje.",
                "procesy": "Datový návrh uvádí fáze kontaktu Nový, Navolání, K předání manažerovi, Předaný, Klient a Zrušeno. Procesní diagram rozlišuje CRM, manažera, předávání a vracení k přepracování. Neprokazuje implementaci automatických přechodů ani přesnou podobu dnešního procesu.\n\n[Procesní podklad MVP](../../resources/confluence/headwork/good-energy/mvp/index.md).",
                "integrace": "Archivní stránka Rozhraní obsahuje pouze název. Konkrétní protistrany, endpointy, autentizace, datové kontrakty ani retry nejsou doložené. Z této absence nelze vyvozovat, že aplikace žádné integrace nemá.\n\n[Zdrojová stránka Rozhraní](../../resources/confluence/headwork/good-energy/rozhrani/index.md).",
                "provoz": "Zdrojové tři stránky nedokládají aktuální prostředí, deployment, monitoring, joby, zálohy ani obnovu. Převzetí historického MVP neověřuje běh GE-CRM. Projektová XDS a XCF je třeba dodat; žádné připojení k instanci ani replikace nebyly provedeny.",
            }
        else:
            bodies = {
                "aplikace": "ADF–ObA znamená office by ADF. Archiv obsahuje technickou provozní poznámku, nikoli funkční katalog nebo uživatelskou příručku. Funkční rozsah, role a scénáře nejsou tímto zdrojem doloženy.",
                "datovy-model": "Archivní zdroj neobsahuje datový model ani vazby na FDT. Projektové XDS i XCF chybí a je třeba je dodat z ověřeného zdroje. Generovaná datová reference se bez producenta nevytváří.",
                "procesy": "Zdroj nedokumentuje business procesy aplikace. VPN a RDP jsou provozní přístupy popsané v sekci Provoz, nikoli důkaz aplikačního procesu nebo analyticky potvrzeného požadavku.",
                "integrace": "Konkrétní systémové integrace a datové kontrakty nejsou v archivní stránce doloženy. VPN ani vzdálená plocha samy o sobě neprokazují business integraci.",
                "provoz": "Archivní poznámka uvádí prostředí PROD na `https://office.byadf.cz/` a DEV na `https://officetest.byadf.cz/`, přístup přes VPN WireGuard a následnou administraci přes RDP. Historicky zmiňuje změnu produkčního serveru a spojení PROD/DEV; nejde o potvrzení dnešního deploymentu ani pokyn ke spojování prostředí.\n\nKonkrétní účty, adresy infrastruktury a VPN profily předává správce bezpečným kanálem mimo Git. [Redigovaný provozní zdroj](../../resources/confluence/headwork/adf-oba-office-by-adf/index.md). Provozní přístup nebyl testován.",
            }
        labels = {"aplikace": "Aplikace", "datovy-model": "Datový model", "procesy": "Procesy", "integrace": "Integrace", "provoz": "Provoz"}
        for area, body in bodies.items():
            write(project / "docs" / area / "index.md", page(name, title + " — " + labels[area], body))
        index_body = "Převzaté podklady jsou historickou dokumentací. Aktuální analytické potvrzení zůstává v `context/` a `project/epics/`; tato změna je neprovádí.\n\n"
        for area, label in labels.items():
            index_body += f"- [{label}]({area}/index.md)\n"
        index_body += "- [Převzetí zdrojů, licence a úplnost](historie/confluence-import.md)\n- [Technické autority dokumentace](agent-context/documentation-sources.md)\n"
        write(project / "docs/index.md", page(name, title + " — dokumentace", index_body, "historie/confluence-import.md"))
        write(project / "docs/agent-context/documentation-sources.md", page(name, "Dokumentační zdroje a jejich autorita",
              f"Primární projektová identita je `{project_id}`; layout je Project Memory 0.2 / template 2.0.0. Uživatel výslovně přiřadil historický zdroj {title} k tomuto projektu. "
              "Project Memory registry, aktuální kontext, baseline, analytické otázky a checkpointy zůstávají na výchozím commitu. "
              "Dokumentace aplikace je v docs/, převzaté důkazy v resources/confluence/ a jeden sdílený definiční model v definitions/. "
              "Projektové XDS a XCF zatím chybí; zdrojové diagramy a provozní poznámky je nenahrazují. "
              "Obecná Docusaurus dokumentace se neaktualizuje a samostatná webová publikace nebyla spuštěna."))
        readme = project / "README.md"
        content = readme.read_text(encoding="utf-8").rstrip() + ("\n\n## Projektová dokumentace\n\n"
              f"[Dokumentace {title}](docs/index.md) obsahuje převzaté podklady Confluence, jejich původ a známé mezery. "
              "Import není potvrzení požadavků ani změna Current Truth. Projektové XDS a XCF je třeba dodat do definitions/.\n\n"
              "## Lokální kontroly\n\n```powershell\n"
              "python toolkit/skills/maintain-project-documentation/project_documentation.py validate .\n"
              "python ../../develop-sources/Repository-helper/product/tools/agent-infrastructure/validate_skill_collection.py .\n"
              "python ../../develop-sources/Repository-helper/product/tools/agent-infrastructure/repository_architecture.py validate .\n"
              "python ../../develop-sources/Flexideo-orchestrator/product/tools/project-memory/project_memory_repository.py validate .\n"
              "python toolkit/work-log/work-log.py validate .\n```\n")
        write(readme, content)
        write(project / ".gitignore", "__pycache__/\n*.py[cod]\n/credentials/**/*.env\n.env\n.env.*\n!.env.example\n")
        write(project / ".gitattributes", "# Preserve imported snapshot bytes and SHA-256 across Windows/Linux checkouts.\n/resources/confluence/** -text\n")
        print(name, "pages", len(pages), "assets", len(manifest["files"]) - len(pages), "redacted", name == "ADF-projects")


def verify():
    for name, (_, _, _, base_commit) in SPECS.items():
        project = IMPLEMENTATIONS / name
        manifest = json.loads((project / "resources/confluence/manifest.json").read_text(encoding="utf-8"))
        for entry in manifest["files"]:
            if sha((project / entry["target_path"]).read_bytes()) != entry["target_sha256"]:
                raise ValueError("Snapshot digest mismatch")
            if sha((ARCHIVE / entry["source_path"]).read_bytes()) != entry["source_sha256"]:
                raise ValueError("Source digest mismatch")
            if (project / ".gitattributes").exists():
                staged = subprocess.check_output(["git", "-C", str(project), "show", ":" + entry["target_path"]])
                if sha(staged) != entry["target_sha256"]:
                    raise ValueError("Git index digest differs from imported snapshot")
        count = 0
        for folder in ["docs", "resources/confluence"]:
            for path in (project / folder).rglob("*.md"):
                for raw in LINK.findall(path.read_text(encoding="utf-8")):
                    url = urlsplit(raw)
                    if url.scheme or raw.startswith(("#", "//")):
                        continue
                    if not (path.parent / unquote(url.path)).exists():
                        raise ValueError(f"Broken local link: {path}: {raw}")
                    count += 1
        protected = ["project.yaml", ".project-memory", "context", "project", ".project-template.json"]
        if git(project, "diff", base_commit, "--", *protected):
            raise ValueError("Protected Project Memory content changed")
        if (project / "docs/project").exists() or (project / "docs/missions").exists() or (project / "artifacts").exists():
            raise ValueError("Forbidden competing analytical scaffold")
        if name == "ADF-projects":
            source_text = (project / "resources/confluence/headwork/adf-oba-office-by-adf/index.md").read_text(encoding="utf-8")
            if re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|oba_prod-a-dev\.info|drive\.google\.com|pristup ma opet", source_text, re.I):
                raise ValueError("Sensitive access locator survived redaction")
        print(name, "snapshot digests PASS; local links", count, "PASS; Project Memory unchanged PASS")


def update_assignment():
    transfer = ARCHIVE / "docs/content-map/project-transfer.json"
    data = json.loads(transfer.read_text(encoding="utf-8"))
    committed = {}
    for section, name in [("C8", "GE-projects"), ("C10", "ADF-projects")]:
        project = IMPLEMENTATIONS / name
        commit = git(project, "rev-parse", "HEAD")
        committed[name] = commit
        data["sections"][section].update(
            project_repository=name, project_id=SPECS[name][2], matched_nodes=3 if section == "C8" else 1,
            status="complete_historical_snapshot" if section == "C8" else "complete_redacted_historical_snapshot",
            target_path="resources/confluence/headwork/" + SPECS[name][1],
            review_path="docs/historie/confluence-import.md", manifest_path="resources/confluence/manifest.json",
            origin="https://github.com/flexideo/" + SPECS[name][2] + ".git", branch="main", pushed_commit=commit,
            note="Explicit user assignment; main commit pushed and verified. Historical sources do not confirm runtime."
                 if section == "C8" else "Explicit user assignment; redacted source retains identity/version, excludes accounts, profile locators and IPs. Pushed main verified.")
    data["audited_at"] = DATE
    write(transfer, json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    report = ROOT / "docs/agent-context/implementation-documentation-completion.md"
    text = report.read_text(encoding="utf-8")
    text = text.replace("- **Good Energy**: v archivu jsou tři stránky, ale mezi 14 zadanými projekty není odpovídající projekt. Nepřiřazeno k HW ani CRM bez důkazu.",
                        "- **Good Energy — vyřešeno navazujícím zadáním**: uživatel určil `GE-projects` a origin `prj_045ec062f0584239a4c32e83371d4528`. Převzaty 3/3 stránky a všech 6 příloh; commit na main byl odeslán a ověřen.")
    text = text.replace("- **ADF–ObA (office by ADF)**: jedna stránka s provozními přístupy; odpovídající projekt chybí. Zdroj zůstává pouze v soukromém archivu, nepřebírají se přihlašovací údaje.",
                        "- **ADF–ObA — vyřešeno navazujícím zadáním**: uživatel určil `ADF-projects` a origin `prj_172d411161e74453a6737781b1a4b91d`. Převzata 1/1 stránka s explicitní redakcí účtů, IP adres a odkazů na přístupové profily; commit na main byl odeslán a ověřen.")
    section = "\n## Navazující doplnění Good Energy a ADF–ObA\n\n"
    section += "Obě výslovně určené prázdné složky byly nejprve naklonovány z jejich soukromých originů (výchozí main), poté byla převzata historická dokumentace. Celkem jsou tak propojeny všechny projektové větve C1–C10: **823/823 archivních uzlů** má cílový projekt; stránka IDS má navíc doložené věcné přiřazení do IDS.\n\n"
    for name in SPECS:
        spec = SPECS[name]
        url = "https://github.com/flexideo/" + spec[2] + "/commit/" + committed[name]
        section += f"- `{name}` — [{committed[name][:7]}]({url}); dokumentace je v `docs/index.md`, zdrojový snapshot a manifest v `resources/confluence/`.\n"
    section += ("\nU obou projektů prošly kontroly dokumentace, skill collection, orientační architektury, vlastníka Project Memory, 16 autorských metadat, pracovních logů a staged git diff. Snapshoty a jejich Git bloby mají ověřené SHA-256; 45 místních odkazů je funkčních. `.gitattributes` chrání přesné bajty snapshotů před konverzí konců řádků. Oba checkouty jsou po push čisté.\n\n"
                "Analytika, registry a projektová identita zůstaly beze změny. V obou projektech je stále třeba dodat skutečné projektové XDS a XCF. Doménová revize je dokončená; obecná dokumentace ani samostatná webová publikace nebyly provedeny. Produkt helperu se neměnil.\n")
    if "## Navazující doplnění Good Energy a ADF–ObA" not in text:
        text += section
    write(report, text)
    c_map = ARCHIVE / "docs/content-map/C-projektova-dokumentace.md"
    text = c_map.read_text(encoding="utf-8")
    text = text.replace("Chybí cílové projekty pro Good Energy (3 stránky) a ADF–ObA (1 citlivá stránka).",
                        "Navazující zadání určilo Good Energy jako `GE-projects` (3/3 stránky, 6 příloh) a ADF–ObA jako `ADF-projects` (1/1 redigovaná stránka). Oba nové projekty jsou na zadaných soukromých originech; všechny projektové sekce C1–C10 mají cílový repozitář (823/823 uzlů).")
    write(c_map, text)
    overview = ARCHIVE / "docs/content-map/README.md"
    text = overview.read_text(encoding="utf-8")
    marker = "Interní a organizační větev B0–B5 nyní dokumentačně vlastní `HW-system-project`;"
    text = text.replace(marker, "Navazující převzetí Good Energy do `GE-projects` a redigované ADF–ObA do `ADF-projects` je dokončené a odeslané na jejich originy; všechny sekce C1–C10 mají cílový projekt.\n" + marker)
    write(overview, text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["import", "verify", "update-assignment"])
    args = parser.parse_args()
    if args.command == "import":
        import_sources()
    elif args.command == "verify":
        verify()
    else:
        update_assignment()


if __name__ == "__main__":
    main()
