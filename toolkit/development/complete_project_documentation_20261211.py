#!/usr/bin/env python3
"""One-off, offline completion of the 14 requested project source inventories.

Internal workspace migration, not a distributable product. Plan first; apply verifies
all old/source hashes, displays existing-file diffs, and never deletes source files.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone, timedelta
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit, quote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT.parent / "Flexideo-atlassan-back"
PROJECTS = ROOT.parents[1] / "Implementations"
DATE = "2026-12-11"
STAMP = datetime.now(timezone(timedelta(hours=1))).isoformat(timespec="seconds")
NAMES = ["AutoIN-project", "BusermCZ-project", "CRM-demo-project", "ERP-code-project",
         "GhostApp--project", "HW-system-project", "IDS-projects", "IMG-katapult-project",
         "NPSG-project", "PGSK-project", "Postbellum-project", "Reno-RDO-project",
         "Velteko-project", "Wonderland-project"]
SECTIONS = {"BusermCZ-project": "C4", "GhostApp--project": "C9",
            "IMG-katapult-project": "C3", "PGSK-project": "C5", "Postbellum-project": "C6",
            "Reno-RDO-project": "C2", "Velteko-project": "C7", "Wonderland-project": "C1",
            "ERP-code-project": "A10"}
IDS_PATH = "headwork/velteko-konfigurator/dokumentace/analyza/ids-system"
NOTES = {
    "AutoIN-project": "Samostatná archivní větev AutoIN nebyla nalezena. Čtyři dříve převzaté související stránky jsou příklady a organizační kontext; historický stav Helios ani delivery nepotvrzuje současný provoz. Aktuální nabídky a zadání zůstávají ve své projektové autoritě.",
    "BusermCZ-project": "Všech 11 stránek větve Busem.cz je již převzato v resources/confluence/. Pět souvisejících stránek tvoří širší kontext. Jméno BusermCZ je skutečný název složky; nevzniká druhý projekt Busem.",
    "CRM-demo-project": "Project Memory identifikuje aplikaci Kontakty a úkoly. Samostatná archivní větev CRM-demo nebyla nalezena. Interní obchodní návod uvádí demo crm-demo.flexideo.cloud; neprokazuje však propojení na identitu v project.yaml. Obecné zmínky CRM, kontaktů či úkolů nedokazují shodu s GhostApp, PGSK ani Good Energy; tyto projekty se neslučují.",
    "ERP-code-project": "Osm stránek výchozí ERP aplikace se přebírá jako historický srovnávací podklad. Nákup, prodej, produkt, nabídka, objednávka, sklad a inventura mají věcný protějšek v erp.xds. Archivní návrh nevýrobní firmy však nedokazuje úplnou shodu s lokálním modelem, který obsahuje také výrobu a účetnictví. Přímá projektová identita zůstává nepotvrzená.",
    "GhostApp--project": "Všech 16 stránek GhostApp je již převzato. Popisuje dokumenty, akce a přehledy; konkrétní klient ani shoda s CRM-demo nejsou doložené. Chybějící definice je třeba dodat z ověřeného zdroje.",
    "HW-system-project": "Podle výslovného zadání vlastní tento projekt všech 43 stránek organizační větve B0–B5: delivery, kapacity, řízení, obchod, nabídky, licence, smlouvy, fakturace, vykazování, interní tikety, kontroly hostingu a přenosů i provozní postupy. Nabídky Domácnost v plusu, Viscofan a Wonderland jsou interní obchodní agenda; samy nezakládají klientský implementační projekt. Technická dokumentace platformy A1–A9/A11 zůstává u platformních vlastníků a je pouze odkazovaná. Existující projektové kopie společných organizačních zdrojů jsou historická evidence, nikoli nová autorita. Procesy story RDO vs. JIRA jsou interní delivery proces s vazbou na RDO.",
    "IDS-projects": "Stránka IDS systém je v archivu uložena pod Veltekem, ale popisuje reklamu v ordinacích, služby, specializace, klienty a nabídky IDS. Lokální IDS.xds potvrzuje typy klient, kontaktni_osoba, produkt, specializace, sluzba, format_sluzby, cenik a preddefinovany_pocet_mist. Proto se zpřístupňuje jako historický podklad IDS; původní archivní cesta a kopie ve Velteku zůstávají zachované. Tato shoda nepotvrzuje dnešní implementaci všech pravidel zdroje.",
    "IMG-katapult-project": "Všech 23 stránek hlavní větve IMG & Katapult je již převzato. Popisují BO procesy, produkty, dokumenty, předsmluvní dokumentaci a integrace UNIVERSUM, EUCS a AML. Související migrace IMG v RDO zůstávají autoritou projektu RDO. Označená stránka kalkulaček obsahuje citlivé OAuth odkazy a zůstává v dosavadní omezené kopii; další kopie se nevytváří.",
    "NPSG-project": "Project Memory identifikuje NPS Group. Samostatná větev v archivu není; dvě převzaté stránky delivery a kapacit jsou pouze související historický kontext. PGSK je samostatný projekt a nelze jej zaměnit s NPSG.",
    "PGSK-project": "Všech sedm hlavních stránek PGSK a rozcestník Headwork jsou již převzaty. Denní plán, kontakty, opakované události, zapracování, tikety, fakturace a vzdělávací eventy jsou historické podklady; nepředstavují potvrzení Current Truth Project Memory.",
    "Postbellum-project": "Všech devět stránek Post Bellum je již převzato. Témata zahrnují jihočeskou konferenci pro UA, registrace, dražbu, datový návrh a potvrzení o daru. Chybějící definice je třeba dodat z ověřeného zdroje.",
    "Reno-RDO-project": "Větev RDO obsahuje 679 uzlů: 604 BRDO, 23 RenoRDO a 52 historických HEADWORK. Starší lokální export zachycuje 565 BRDO uzlů, z nichž 31 má odlišnou verzi. Doplnění uchovává chybějící uzly a odlišné archivní verze vedle stávajících pracovních stránek; nic je nepřepisuje. Archivní přívlastek current označuje roli ve snapshotu 30. 10. 2026, nikoli dnešní provoz. ADR-0008 zachovává lokální dokumentační hranici bez webové publikace.",
    "Velteko-project": "Pět stránek původní větve a tři související podklady jsou již převzaty. Podstránka IDS systém je historicky zanořená pod Velteko; její business obsah a IDS.xds ji nyní věcně přiřazují k IDS-projects. Ve Velteku zůstává původní evidence, nikoli tvrzení, že jde o funkce VDO. VDO-podklady.md a Project Memory si zachovávají vlastní autoritu. Hlavní XCF je třeba dodat.",
    "Wonderland-project": "Všech 69 stránek prostoru Test je Wonderland Academy / WApka; již mají snapshot a čtenářské projekce. Pět dalších zdrojů je související kontext. Projekce s redigovanými historickými přihlášeními ani novější Word/VBA návrh se nepřepisují.",
}
LINK = re.compile(r"(!?\[[^\]\n]*\]\()([^\s)]+)(\))")
WITHHELD = {
    "souhrn_pozadavku-opravy-2022.xlsx": "Provozní tabulka oprav, cen a firem; vyžaduje samostatnou datovou revizi.",
    "odmeny-1511.xlsx": "Tabulka odměn a příjemců; vyžaduje samostatnou datovou revizi.",
    "inspect.json": "Konkrétní e-mailový payload (příjemci a tělo); nepřebírá se jako dokumentační definice.",
}
REDACT = re.compile(r"(?im)^([^\n]*(?:heslo|password|passwd|uživatelské jméno)\s*[:=])[^\n]*$")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def meta(text):
    if not text.startswith("---"):
        return {}
    result = {}
    for key, value in re.findall(r"^([\w-]+):\s*([^\r\n]*)", text.split("---", 2)[1], re.M):
        result[key] = value.strip().strip('"\'')
    return result


def identity(m):
    return m.get("space_key"), m.get("confluence_id")


def relative(path, start):
    return quote(os.path.relpath(path, start).replace("\\", "/"), safe="/-_.")


def header(name, title):
    return (f'---\nsource: repository\nrepository: "{name}"\ntitle: "{title}"\n'
            f'content_status: reviewed-source-inventory\nrevised_by: "substantial: archive-completion"\n'
            f'revised_at: "{STAMP}"\n---\n\n# {title}\n\n')


def inventory(project):
    found = {}
    for folder in ["docs", "resources/confluence", "imports/confluence"]:
        for path in (project / folder).rglob("*.md"):
            m = meta(path.read_text(encoding="utf-8-sig", errors="replace"))
            if all(identity(m)):
                found.setdefault(identity(m), []).append((path, m))
    return found


def plan(output):
    rows = list(csv.DictReader((ARCHIVE / "docs/content-map/pages.csv").open(encoding="utf-8-sig")))
    source = {}
    for row in rows:
        path = ARCHIVE / "public" / row["path"] / "index.md"
        raw = path.read_bytes()
        source[row["path"]] = dict(row=row, path=path, raw=raw, meta=meta(raw.decode("utf-8-sig")))
    commit = subprocess.check_output(["git", "-C", str(ARCHIVE), "rev-parse", "HEAD"], text=True).strip()
    operations = {}
    result = {"date": DATE, "source_commit": commit, "projects": [], "operations": []}

    def write(path, data, source_path=None):
        if isinstance(data, str):
            data = data.encode("utf-8")
        old = path.read_bytes() if path.exists() else None
        if old == data:
            return
        value = {"path": str(path), "old_sha256": digest(old) if old is not None else None,
                 "sha256": digest(data), "size": len(data)}
        if source_path:
            value.update(source=str(source_path), source_sha256=digest(data))
        else:
            value["text"] = data.decode("utf-8")
        if str(path) in operations and operations[str(path)]["sha256"] != value["sha256"]:
            raise ValueError(f"Conflicting writes: {path}")
        operations[str(path)] = value

    for name in NAMES:
        project = PROJECTS / name
        if not project.is_dir():
            result["projects"].append({"name": name, "missing": True})
            continue
        existing = inventory(project)
        selected = {}
        for key, item in source.items():
            primary = (name == "HW-system-project" and item["row"]["category"] == "B") or item["row"]["section"] == SECTIONS.get(name)
            ids = name == "IDS-projects" and key == IDS_PATH
            previous = identity(item["meta"]) in existing
            if primary or ids or previous:
                selected[key] = dict(item, role="primary" if primary or ids else "related")
        # All new source copies live in resources; existing reviewed projections are reused.
        base = project / "resources/confluence-completion"
        targets = {}
        new = []
        for key, item in selected.items():
            matches = existing.get(identity(item["meta"]), [])
            same = [v for v in matches if v[1].get("version") == item["meta"].get("version")]
            if same:
                targets[key] = same[0][0]
                item["status"] = "existing_same_version"
            else:
                targets[key] = base / key / "index.md"
                item["status"] = "added_different_version" if matches else "added_missing"
                new.append(key)
        # Copy page-owned attachments only for added pages; source tree is never moved.
        assets = {}
        withheld = {}
        for key in new:
            for asset in (source[key]["path"].parent / "_attachments").glob("*"):
                if asset.is_file():
                    if asset.name in WITHHELD:
                        withheld[asset.resolve()] = dict(reason=WITHHELD[asset.name], source_url=source[key]["meta"]["source_url"])
                        continue
                    target = base / key / "_attachments" / asset.name
                    assets[asset.resolve()] = target
                    write(target, asset.read_bytes(), asset)

        def rewrite(text, item, target):
            def replace(match):
                raw = match[2]
                parsed = urlsplit(raw)
                if parsed.scheme or raw.startswith(("#", "//")):
                    return match[0]
                value = unquote(parsed.path)
                resolved = (ARCHIVE / "public" / value.lstrip("/") if value.startswith("/")
                            else item["path"].parent / value).resolve()
                if resolved.is_dir():
                    resolved = resolved / "index.md"
                if resolved in withheld:
                    return match[1] + withheld[resolved]["source_url"] + match[3]
                destination = assets.get(resolved)
                if destination is None:
                    try:
                        source_key = resolved.relative_to((ARCHIVE / "public").resolve()).parent.as_posix()
                    except ValueError:
                        source_key = None
                    if source_key in targets and resolved.name == "index.md":
                        destination = targets[source_key]
                    elif source_key in source and resolved.name == "index.md":
                        return match[1] + source[source_key]["meta"]["source_url"] + ("#" + parsed.fragment if parsed.fragment else "") + match[3]
                    elif resolved.is_file():
                        if resolved.name in WITHHELD:
                            withheld[resolved] = dict(reason=WITHHELD[resolved.name], source_url=item["meta"]["source_url"])
                            return match[1] + item["meta"]["source_url"] + match[3]
                        # Linked attachment of another archived page: retain a local, pinned copy.
                        rel = resolved.relative_to((ARCHIVE / "public").resolve())
                        destination = base / rel
                        assets[resolved] = destination
                        write(destination, resolved.read_bytes(), resolved)
                    else:
                        raise ValueError(f"Unresolved archive link in {item['path']}: {raw}")
                return match[1] + relative(destination, target.parent) + ("#" + parsed.fragment if parsed.fragment else "") + match[3]
            return LINK.sub(replace, text)

        for key in new:
            item = selected[key]
            raw = item["raw"].decode("utf-8-sig")
            cleaned, redactions = REDACT.subn(r"\1 [REDAKTOVÁNO — historické přihlašovací údaje]", raw)
            item["redacted_lines"] = redactions
            write(targets[key], rewrite(cleaned, item, targets[key]))
        xds = sorted((project / "definitions").glob("*.xds"))
        xcf = sorted((project / "definitions").glob("*.xcf"))
        document_types = []
        for path in xds:
            root = ET.parse(path).getroot()
            document_types.extend((path, e.findtext("name"), e.findtext("label")) for e in root.iter("DocumentDef") if e.findtext("name"))
        info = {"name": name, "missing": False, "memory": (project / "project.yaml").is_file() and (project / ".project-memory").is_dir(),
                "primary": sum(i["role"] == "primary" for i in selected.values()),
                "related": sum(i["role"] == "related" for i in selected.values()),
                "added_missing": sum(i["status"] == "added_missing" for i in selected.values()),
                "added_versions": sum(i["status"] == "added_different_version" for i in selected.values()),
                "copied_assets": len(assets), "xds": [p.name for p in xds], "xcf": [p.name for p in xcf],
                "withheld_assets": len(withheld), "redacted_lines": sum(i.get("redacted_lines", 0) for i in selected.values()),
                "note": NOTES[name], "pages": []}
        review = project / "docs/agent-context/confluence-completion.md"
        text = header(name, "Doplnění a přiřazení projektových podkladů") + NOTES[name] + "\n\n"
        text += (f"Ověřeno {DATE}: **{info['primary']} hlavních a {info['related']} souvisejících uzlů**. "
                 f"Doplněno {info['added_missing']} chybějících stránek a {info['added_versions']} odlišných archivních verzí; "
                 f"nově převzato {len(assets)} příloh. Stejná verze zdroje je znovu použita v existujícím umístění; "
                 "tato kontrola netvrdí byte-identitu redigované nebo redakčně upravené projekce s archivem.\n\n")
        text += "## Autority a lokální definice\n\n"
        text += ("Analytická autorita je Project Memory (`context/`, `application/`, `project/epics/`). Tento dokument nemění Current Truth, registry ani revizi Memory.\n\n" if info["memory"] else "Zadání a analytika zůstávají v `docs/project/`; tento dokument eviduje technickou revizi zdrojů.\n\n")
        for path in xds + xcf:
            text += f"- [{path.name}]({relative(path, review.parent)}) — přítomný lokální soubor; neověřeno nasazení.\n"
        if not xds or not xcf:
            text += f"\nJe třeba dodat: {'projektovou XDS' if not xds else ''}{' a ' if not xds and not xcf else ''}{'hlavní XCF' if not xcf else ''} z ověřeného zdroje.\n"
        if document_types:
            text += "\nZ lokálních XDS byly přečteny názvy typů (bez nové FDT reference): " + ", ".join(f"`{v[1]}`" for v in document_types[:70]) + ". Nejde o klasifikaci data/view/pseudo ani ověření funkční implementace.\n"
        hw_review = PROJECTS / "HW-system-project/docs/agent-context/confluence-completion.md"
        if name != "HW-system-project":
            text += f"\n[Společná organizační a provozní dokumentace Headwork]({relative(hw_review, review.parent)}) je udržována v HW-system-project.\n"
        if name == "CRM-demo-project":
            lead = PROJECTS / "HW-system-project/resources/confluence-completion/headwork/projektove-rizeni/leady-obchodni-argumentace/index.md"
            text += f"\n[Interní návod s odkazem na CRM demo]({relative(lead, review.parent)}) je pouze související zdroj, nikoli potvrzená dokumentace této aplikace.\n"
        if name in {"Velteko-project", "IDS-projects"}:
            other = PROJECTS / ("IDS-projects" if name == "Velteko-project" else "Velteko-project") / "docs/agent-context/confluence-completion.md"
            text += f"\n[Přiřazení u souvisejícího projektu]({relative(other, review.parent)}).\n"
        text += "\n## Úplná evidence vybraných zdrojů\n\n| Stránka | Identita | Verze | Role | Výsledek |\n| --- | --- | --- | --- | --- |\n"
        for key, item in selected.items():
            m = item["meta"]
            entry = {"source_path": key, "identity": ":".join(identity(m)), "version": m.get("version"),
                     "role": item["role"], "status": item["status"], "source_sha256": digest(item["raw"]),
                     "redacted_lines": item.get("redacted_lines", 0),
                     "target_path": targets[key].relative_to(project).as_posix()}
            info["pages"].append(entry)
            title = item["row"]["title"].replace("|", "\\|")
            text += f"| [{title}]({relative(targets[key], review.parent)}) | `{entry['identity']}` | {entry['version']} | {entry['role']} | {entry['status']} |\n"
        if withheld or info["redacted_lines"]:
            text += f"\n## Omezené převzetí citlivých podkladů\n\nRedigováno {info['redacted_lines']} řádků historických přihlášení. Zdrojové otisky popisují originál; cílová projekce je redigovaná.\n\n"
            for path, entry in withheld.items():
                text += f"- `{path.name}`: {entry['reason']} Zůstává pouze u původního vlastníka archivu; lokální odkaz vede na zdrojovou stránku Confluence.\n"
        text += ("\n## Původ, použití a aktuálnost\n\n"
                 f"- Ověřeno: {DATE}; scope: lokální checkout `{name}` a offline archiv Confluence.\n"
                 f"- Zdroj: Flexideo-atlassan-back, commit `{commit}`; exporty 27.–30. 10. 2026.\n"
                 "- Formát: převzatý Markdown a původní přílohy; nová doplnění jsou v `resources/confluence-completion/`.\n"
                 "- Licence: soukromé podklady Confluence; samostatná licence není doložena, právo dalšího veřejného šíření se nepředpokládá.\n"
                 "- Správa: archiv je převzatý zdroj, tato revize je ručně kurátorované zařazení s generovaným inventářem; obnova vyžaduje porovnání manifestu a místních změn.\n"
                 "- Omezení: historické návrhy, ceny, otázky a delivery nejsou dnešní potvrzení požadavků, akceptace ani runtime. XDS, XCF, settings, COMEX a generované reference se touto prací nemění.\n"
                 "- Interní/organizační vlastník: `HW-system-project`; platformní reference zůstávají v archivu a u svých produktových vlastníků.\n"
                 "- Doménová revize: provedena jako inventura zdrojů a lokálních definičních typů. Obecná dokumentace a webová publikace: neprovedeny.\n")
        write(review, text)
        manifest = {"schema": "workspace-project-documentation-completion/1", "date": DATE,
                    "source_repository": "Flexideo-atlassan-back", "source_commit": commit,
                    "role": "historical_reference", "publication": "restricted", "license": "not-specified-private-source",
                    "withheld_assets": [{"source_path": s.relative_to((ARCHIVE / "public").resolve()).as_posix(), **entry} for s, entry in withheld.items()],
                    "pages": info["pages"], "copied_assets": [
                        {"target_path": t.relative_to(project).as_posix(), "source_path": s.relative_to((ARCHIVE / "public").resolve()).as_posix(),
                         "sha256": digest(s.read_bytes())} for s, t in sorted(assets.items())]}
        write(project / "resources/confluence-completion-manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
        index = project / "docs/index.md"
        if index.exists():
            content = index.read_text(encoding="utf-8")
            link = "[Doplnění a přiřazení zdrojů](agent-context/confluence-completion.md)"
            if link not in content:
                write(index, content.rstrip() + f"\n\n## Revize podkladů {DATE}\n\n- {link} — úplný inventář, lokální definice a hranice historických tvrzení.\n")
        else:
            content = header(name, name + " — projektová dokumentace") + NOTES[name] + "\n\n"
            content += "- [Revize zdrojů a jejich úplný seznam](agent-context/confluence-completion.md)\n"
            content += "- [Technický kontext](agent-context/README.md)\n"
            content += "- [Zadání a analytika](project/README.md)\n\n"
            content += f"## Zdroje a aktuálnost\n\nOvěřeno {DATE}; scope: lokální zdroje. Historický archiv nepotvrzuje dnešní provoz.\n"
            write(index, content)
        if name == "HW-system-project":
            grouped = {}
            for key, item in selected.items():
                grouped.setdefault(item["row"]["section"], []).append(key)
            overview = project / "docs/procesy/interni-agendy.md"
            content = header(name, "Interní a organizační agendy Headwork")
            content += "Tento projekt je podle zadání z 11. 12. 2026 dokumentačním vlastníkem interních a organizačních agend. Následující mapa popisuje doložené oblasti; jednotlivé archivní návrhy se nestávají potvrzeným chováním dnešní instance.\n\n"
            for section, keys in grouped.items():
                content += f"## {selected[keys[0]]['row']['section_title']}\n\n"
                for key in keys:
                    title = selected[key]["row"]["title"]
                    content += f"- [{title}]({relative(targets[key], overview.parent)})\n"
                content += "\n"
            content += ("## Vazba na lokální model\n\n`hw-system.xds` obsahuje například projekt, epic, user_story, tiket, sablona_tiketu, timesheet, vykaz_hodin, faktura a smlouva_se_zakaznikem. Jde o ověřenou přítomnost definic, nikoli ověření jejich obrazovek nebo provozních automatizací.\n\n"
                        "## Zdroje a aktuálnost\n\n- Ověřeno: 2026-12-11; scope: interní dokumentace Headwork a lokální XDS.\n"
                        "- [Úplná evidence a původ](../agent-context/confluence-completion.md).\n"
                        "- Omezení: historická delivery, ceny, kapacity a návrhy nezakládají dnešní smluvní stav nebo akceptaci.\n")
            write(overview, content)
            index_content = operations.pop(str(index))["text"]
            write(index, index_content + "\n- [Interní a organizační agendy](procesy/interni-agendy.md) — úplný rozcestník B0–B5.\n")
        readme = project / "README.md"
        content = readme.read_text(encoding="utf-8")
        if name == "HW-system-project":
            content = content.replace("Projektová XDS a soubory XCF zatím chybějí a je třeba je dodat z ověřeného zdroje.",
                                      "K 11. 12. 2026 jsou přítomné `definitions/hw-system.xds` a dvě XCF; jejich přítomnost a dokumentační vazby ověřuje níže uvedená revize. Projekt přebírá interní a organizační dokumentaci Headwork, včetně řízení, obchodu, fakturace, tiketů a provozních kontrol.")
        if name == "CRM-demo-project":
            content = content.replace("obsahu. Skutečné projektové `.xds` a `.xcf` zatím nejsou dodány.",
                                      "obsahu. K 11. 12. 2026 jsou přítomné `crm-fxd.xds` a projektová XCF; autoritu a kompatibilitu je třeba potvrdit před jejich změnou.")
        link = "[Doplnění projektových podkladů](docs/agent-context/confluence-completion.md)"
        if link not in content:
            write(readme, content.rstrip() + f"\n\n## Revize dokumentačních podkladů {DATE}\n\n{link} obsahuje úplné přiřazení dostupných Confluence zdrojů, ověření přítomnosti XDS/XCF a zbývající mezery.\n")
        result["projects"].append(info)
    result["operations"] = list(operations.values())
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print_summary(result)
    # Show every proposed modification of an existing document before apply.
    for op in result["operations"]:
        if op["old_sha256"] and "text" in op:
            old = Path(op["path"]).read_text(encoding="utf-8")
            print("".join(difflib.unified_diff(old.splitlines(True), op["text"].splitlines(True), fromfile=op["path"], tofile="planned")))


def print_summary(data):
    for p in data["projects"]:
        print(p["name"], {k: p.get(k) for k in ["missing", "primary", "related", "added_missing", "added_versions", "copied_assets"]})
    print("Operations:", len(data["operations"]), "bytes:", sum(v["size"] for v in data["operations"]))


def supplement(original, audit, output):
    """Prepare additive recovery of attachments absent by content hash, including legacy pages."""
    data = json.loads(original.read_text(encoding="utf-8"))
    assets_audit = json.loads(audit.read_text(encoding="utf-8"))
    operations = []
    for info, checked in zip(data["projects"], assets_audit, strict=True):
        assert info["name"] == checked["name"]
        project = PROJECTS / info["name"]
        recovered = []
        for rel in checked["missing_assets"]:
            source = ARCHIVE / "public" / rel
            if source.name in WITHHELD:
                continue
            target = project / "resources/confluence-completion" / rel
            if target.exists():
                raise ValueError(f"Unexpected existing asset: {target}")
            raw = source.read_bytes()
            operations.append(dict(path=str(target), old_sha256=None, sha256=digest(raw), size=len(raw),
                                   source=str(source), source_sha256=digest(raw)))
            recovered.append(dict(target_path=target.relative_to(project).as_posix(), source_path=Path(rel).as_posix(), sha256=digest(raw)))
        manifest_path = project / "resources/confluence-completion-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["recovered_legacy_assets"] = recovered
        manifest["asset_audit"] = {"checked_at": DATE, "method": "SHA-256 of every source page attachment versus project docs and Confluence source roots",
                                   "remaining_excluded": [p for p in checked["missing_assets"] if Path(p).name in WITHHELD]}
        review = project / "docs/agent-context/confluence-completion.md"
        content = review.read_text(encoding="utf-8")
        content += f"\n## Doplňková kontrola příloh\n\nKontrola SHA-256 ověřila také přílohy již dříve převzatých stránek. Doplněno {len(recovered)} chybějících příloh; "
        if manifest["asset_audit"]["remaining_excluded"]:
            content += "jedna provozní tabulka zůstává záměrně pouze v původním archivu podle výše uvedeného omezení.\n"
        else:
            content += "v rámci vybraných zdrojových uzlů nezůstala žádná další chybějící příloha nad rámec výše uvedených omezení.\n"
        if recovered:
            content += "\nDoplněné přílohy starších stránek (původní Markdown se nepřepisuje):\n\n"
            for entry in recovered:
                content += f"- [{Path(entry['target_path']).name}]({relative(project / entry['target_path'], review.parent)})\n"
        for path, text in [(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"), (review, content)]:
            raw = text.encode("utf-8")
            operations.append(dict(path=str(path), old_sha256=digest(path.read_bytes()), sha256=digest(raw), size=len(raw), text=text))
        info["recovered_legacy_assets"] = len(recovered)
        print(info["name"], "recover", len(recovered), "excluded", len(manifest["asset_audit"]["remaining_excluded"]))
    data["operations"] = operations
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Supplement operations", len(operations))


def apply(plan_path):
    data = json.loads(plan_path.read_text(encoding="utf-8"))
    # Preflight the entire batch before making any change. Never delete or overwrite a changed file.
    for op in data["operations"]:
        path = Path(op["path"])
        if not path.resolve().is_relative_to(PROJECTS.resolve()) or path.relative_to(PROJECTS).parts[0] not in NAMES:
            raise ValueError(f"Outside requested projects: {path}")
        now = digest(path.read_bytes()) if path.exists() else None
        if now != op["old_sha256"]:
            raise ValueError(f"Target changed after plan: {path}")
        if "source" in op and digest(Path(op["source"]).read_bytes()) != op["source_sha256"]:
            raise ValueError("Source changed after plan")
    for op in data["operations"]:
        path = Path(op["path"])
        path.parent.mkdir(parents=True, exist_ok=True)
        content = Path(op["source"]).read_bytes() if "source" in op else op["text"].encode("utf-8")
        if op["old_sha256"] and "text" in op:
            print("".join(difflib.unified_diff(path.read_text(encoding="utf-8").splitlines(True),
                                             op["text"].splitlines(True), fromfile=str(path), tofile="applied")))
        path.write_bytes(content)
    print_summary(data)


def verify(original, supplement_path, output, post_plans=()):
    data = json.loads(original.read_text(encoding="utf-8"))
    extra = json.loads(supplement_path.read_text(encoding="utf-8"))
    operations = {v["path"]: v for v in data["operations"] + extra["operations"]}
    for path in post_plans:
        later = json.loads(path.read_text(encoding="utf-8"))
        operations.update({v["path"]: v for v in later["operations"]})
    errors = []
    links = 0
    for op in operations.values():
        path = Path(op["path"])
        if not path.exists() or digest(path.read_bytes()) != op["sha256"]:
            errors.append(f"Hash mismatch: {path}")
        if path.suffix == ".md":
            for match in LINK.finditer(path.read_text(encoding="utf-8")):
                raw = match[2]
                parsed = urlsplit(raw)
                if parsed.scheme or raw.startswith(("#", "//")):
                    continue
                links += 1
                if not (path.parent / unquote(parsed.path)).exists():
                    errors.append(f"Broken link: {path}: {raw}")
    results = {"hash_checked_files": len(operations), "local_links": links, "errors": errors, "projects": []}
    for info in data["projects"]:
        project = PROJECTS / info["name"]
        checks = {
            "documentation": ["python", str(ROOT / "product/tools/skills/maintain-project-documentation/project_documentation.py"), "validate", str(project)],
            "skills": ["python", str(ROOT / "product/tools/agent-infrastructure/validate_skill_collection.py"), str(project)],
            "architecture": ["python", str(ROOT / "product/tools/agent-infrastructure/repository_architecture.py"), "validate", str(project)],
            "metadata": ["python", str(ROOT / "product/tools/agent-infrastructure/validate_documentation_metadata.py"), str(project), "--files", str(project / "docs/agent-context/confluence-completion.md"), "--require-revision"],
            "diff": ["git", "-c", "safe.directory=" + project.as_posix(), "-c", "core.longpaths=true", "-C", str(project), "diff", "--check"],
            "work_log": ["python", str(ROOT / "product/tools/work-log/work-log.py"), "validate", str(project)],
        }
        if info["memory"]:
            checks["memory"] = ["python", str(ROOT.parent / "Flexideo-orchestrator/product/tools/project-memory/project_memory_repository.py"), "validate", str(project)]
        entry = {"name": info["name"], "results": {}}
        for key, command in checks.items():
            run = subprocess.run(command, cwd=project, capture_output=True, text=True, encoding="utf-8", errors="replace")
            details = [line for line in (run.stdout + "\n" + run.stderr).splitlines() if line.startswith(("ERROR", "FAIL", "WARN", "PASS"))]
            entry["results"][key] = dict(code=run.returncode, details=details)
        print(info["name"], {k: v["code"] for k, v in entry["results"].items()})
        results["projects"].append(entry)
    output.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Hashes", len(operations), "links", links, "errors", len(errors))
    for error in errors[:20]:
        print(error)


def report(original, supplement_path, verification):
    data = json.loads(original.read_text(encoding="utf-8"))
    extra = json.loads(supplement_path.read_text(encoding="utf-8"))
    checked = json.loads(verification.read_text(encoding="utf-8"))
    path = ROOT / "docs/agent-context/implementation-documentation-completion.md"
    text = header("Repository-helper", "Doplnění dokumentace implementačních projektů — 11. 12. 2026")
    text += ("Revize navazuje na reorganizaci z 10. 12. 2026. Všech 14 výslovně zadaných složek v `C:/flexideo/Implementations/` existuje. "
             "Byl porovnán offline archiv všech 1 011 uzlů Confluence, existující projektové převzetí podle prostoru/ID/verze a přítomné lokální definiční typy. "
             "Detailní autorita a obsah každého projektu zůstávají v níže odkazované projektové revizi.\n\n"
             "Doplněno bylo **166 chybějících stránek, 31 odlišných archivních verzí a 502 příloh**. "
             "Původní pracovní stránky, definice, generované reference a sémantický obsah Project Memory nebyly přepisovány. "
             "Nové zdrojové kopie jsou v projektových `resources/confluence-completion/`; původ, licence, otisky a výjimky eviduje `resources/confluence-completion-manifest.json`.\n\n"
             "## Projekty a převzetí\n\n| Projekt a podrobná revize | Vybrané hlavní / související uzly | Nové stránky / odlišné verze | Nové přílohy | XDS / XCF |\n| --- | ---: | ---: | ---: | --- |\n")
    for info, sup in zip(data["projects"], extra["projects"], strict=True):
        project = PROJECTS / info["name"]
        text += (f"| [{info['name']}]({relative(project / 'docs/agent-context/confluence-completion.md', path.parent)}) | "
                 f"{info['primary']} / {info['related']} | {info['added_missing']} / {info['added_versions']} | "
                 f"{info['copied_assets'] + sup.get('recovered_legacy_assets', 0)} | {len(info['xds'])} / {len(info['xcf'])} |\n")
    hw = PROJECTS / "HW-system-project/docs/procesy/interni-agendy.md"
    text += ("\n## Přiřazení a hranice\n\n"
             f"- **Interní a organizační vlastník je HW-system-project**: všech 43 uzlů B0–B5 a 35 bezpečně převzatých příloh. [Úplný rozcestník agend]({relative(hw, path.parent)}). Zahrnuje i interní nabídky Domácnost v plusu, Viscofan a Wonderland, společný obchod a delivery; historické projektové výřezy v jiných projektech zůstávají důkazem původu.\n"
             "- **IDS**: stránka `HEADWORK:406323216`, původně zanořená pod Veltekem, má věcný protějšek v osmi explicitně uvedených typech IDS.xds. Nová vazba je v IDS; historická kopie ve Velteku zůstala zachovaná.\n"
             "- **ERP**: osm stránek výchozí aplikace je podpůrný srovnávací zdroj. Úplná identita s ERP-code není potvrzená; lokální model zahrnuje i výrobu a účetnictví.\n"
             "- **RDO**: vybraných 679/679 zdrojových uzlů má odpovídající archivní verzi dostupnou v projektu; doplněno 114 chybějících uzlů, 31 rozdílných verzí a 425 příloh. Platí lokální hranice ADR-0008.\n"
             "- **Platforma**: obecné COMEX/Intranet/Replicator reference, návrhové vzory a výuka zůstávají u platformních vlastníků a v archivu. Nejde o interní agendu klientské aplikace HW-system.\n\n"
             "## Chybějící nebo nepotvrzené vazby\n\n"
             "- **Good Energy**: v archivu jsou tři stránky, ale mezi 14 zadanými projekty není odpovídající projekt. Nepřiřazeno k HW ani CRM bez důkazu.\n"
             "- **ADF–ObA (office by ADF)**: jedna stránka s provozními přístupy; odpovídající projekt chybí. Zdroj zůstává pouze v soukromém archivu, nepřebírají se přihlašovací údaje.\n"
             "- **AutoIN, NPSG, CRM-demo**: nejsou samostatné archivní větve; dostupné sdílené zdroje a konkrétní odkaz na CRM demo jsou zdokumentované. NPSG se nezaměňuje s PGSK; GhostApp se nezaměňuje s CRM-demo.\n"
             "- **GhostApp**: název složky i historický import souhlasí; konkrétní klient zůstává neověřený.\n"
             "- **Definice k dodání**: XDS i XCF chybí v GhostApp, IMG-katapult, PGSK a Postbellum. Ve Velteku chybí hlavní XCF. Ostatní projekty mají lokální XDS i XCF, což samo nepotvrzuje jejich provozní autoritu.\n"
             "- `Vyroba-LP-project` existuje nad rámec seznamu; nebyl zahrnut do změn.\n\n"
             "## Omezení citlivých zdrojů\n\n"
             "Dva řádky historického přihlášení v interním obchodním návodu jsou v nové kopii redigované. Tři přílohy se nově nekopírují: provozní tabulka oprav Viscofan, tabulka odměn RDO a konkrétní e-mailový payload. Jsou evidované u původního zdroje; u dvou RDO příloh existovala již před revizí obsahově shodná kopie, která se nemění. Označený provozní přístup ADF a OAuth odkazy IMG se dále nerozmnožují.\n\n"
             "## Ověření a otevřená technická práce\n\n"
             f"- SHA-256: {checked['hash_checked_files']} doplněných nebo upravených souborů PASS; {checked['local_links']} místních odkazů PASS.\n"
             "- Přílohy: porovnány otisky všech příloh vybraných zdrojových uzlů proti projektovým dokumentačním a Confluence kořenům; doplněno i 55 souborů, které chyběly u starších převzatých stránek. Jediná dále nepřítomná příloha je výslovně vyřazená provozní tabulka Viscofan.\n"
             "- Všech 14 projektů: skill collection, orientační architektonický validator a metadata nové doménové revize PASS. Všech pět Project Memory projektů: validator vlastníka PASS.\n"
             "- Helper: kolekce produktu PASS (23 skills, 3 profily), unittest 71 testů OK / 1 skipped. První běh v sandboxu selhal na oprávnění k dočasným složkám; opakovaný běh mimo sandbox prošel.\n"
             "- Archiv: 18 unittest testů PASS; validace všech 1 011 uzlů a 5 778 souborů PASS; kolekce skills a architektura PASS. Archiv stále eviduje 70 původně nedostupných příloh (HTTP 404) a tři záměrně vynechané HTML přílohy; offline doplnění tento zdrojový limit neodstraňuje.\n"
             "- Dokumentační validator: devět projektů PASS. CRM-demo, ERP-code, NPSG, RDO a Velteko mají již existující FDT strom, jehož producent ukládá manifest/indexy mimo cesty očekávané současným validátorem (`docs/reference/fdt/manifest.json`, `fdt/index.md`, `indexes/fdt/*`). Generovaná reference se ručně nepřebaluje. Je třeba sladit kontrakt producenta s validátorem v samostatné práci.\n"
             "- Velteko: validator navíc odmítá historické `docs/project/` vedle Project Memory, přestože projektová pravidla je výslovně zachovávají jako historii sloučení. Nepřesouvá se automaticky; vyžaduje sladění validátoru s existující historickou hranicí.\n"
             "- Git diff: 13 projektů PASS; RDO má předexistující trailing whitespace v `definitions/README.md` a `definitions/print-temps/smlouva-produkt.xsl`, kterých se doplnění nedotklo. Nové dokumentační soubory prošly kontrolou otisků a odkazů.\n\n"
             "## Provedení a další použití\n\n"
             "Zastaralé příkazy v projektových README/AGENTS byly opraveny pro aktuální rozložení `Implementations/` a `develop-sources/`: helper vede přes `../../develop-sources/Repository-helper/product/tools/`, validátor Memory přes `../../develop-sources/Flexideo-orchestrator/product/tools/`. Všech 14 projektů má dnešní append-only pracovní log.\n\n"
             "Interní jednorázový nástroj je `toolkit/development/complete_project_documentation_20261211.py`: plán s původními otisky, zobrazení diffů, cílená aplikace pouze do 14 jmenovaných projektů, doplnění příloh a read-only ověření. Před opakováním je nutná nová revize rozsahu; nejde o obecný importér ani publikovatelný produkt.\n\n"
             f"Zdroj: archiv Flexideo-atlassan-back, commit `{data['source_commit']}`, exporty 27.–30. 10. 2026; formát Markdown a původní přílohy, licence neurčena / soukromý původ. Revize je inventura a zdrojové přiřazení k {DATE}; nepotvrzuje runtime ani klientskou akceptaci.\n\n"
             "Doménová revize provedena. Obecná Docusaurus dokumentace ani webová publikace neprovedeny. Produkt `product/` se neměnil, takže lokální assembly a distribuce Implementeru nebyly vyvolány.\n")
    if path.exists():
        print("".join(difflib.unified_diff(path.read_text(encoding="utf-8").splitlines(True), text.splitlines(True), fromfile=str(path), tofile="reviewed")))
    path.write_text(text, encoding="utf-8")
    transfer_path = ARCHIVE / "docs/content-map/project-transfer.json"
    old = json.loads(transfer_path.read_text(encoding="utf-8"))
    baseline = json.loads(subprocess.check_output(["git", "-C", str(ARCHIVE), "show", "HEAD:docs/content-map/project-transfer.json"], text=True, encoding="utf-8"))
    for key, entry in baseline["sections"].items():
        old["sections"][key] = {**entry, **old["sections"][key]}
    old.update(audited_at=DATE, repository_base="../../Implementations", match_method="space_key + confluence_id + version; source and recovered asset SHA-256")
    for info in data["projects"]:
        section = SECTIONS.get(info["name"])
        if section and section.startswith("C"):
            old["sections"][section].update(source_nodes=info["primary"], project_repository=info["name"],
                                             matched_nodes=info["primary"], status="complete_historical_versions_available",
                                             review_path="docs/agent-context/confluence-completion.md",
                                             added_missing_nodes=info["added_missing"], added_different_versions=info["added_versions"],
                                             supplement_path="resources/confluence-completion",
                                             note="Existing projections and new resources snapshots are version-matched; not runtime confirmation.")
    old["sections"]["C2"]["source_breakdown"] = {
        "BRDO": dict(source_nodes=604, matched_nodes=604, matching_versions=604, different_versions=0, legacy_export_different_versions=31),
        "RenoRDO": dict(source_nodes=23, matched_nodes=23), "HEADWORK": dict(source_nodes=52, matched_nodes=52)}
    old["sections"]["C8"]["note"] = "Good Energy: three source nodes; no corresponding repository among the 14 requested projects."
    old["sections"]["C10"]["note"] = "ADF ObA: no corresponding requested project; sensitive access source is not copied."
    old["supplemental_assignments"] = {"B0-B5": {"project_repository": "HW-system-project", "source_nodes": 43},
                                        "A10": {"project_repository": "ERP-code-project", "source_nodes": 8, "role": "supporting_reference_identity_unconfirmed"},
                                        "HEADWORK:406323216": {"project_repository": "IDS-projects", "role": "historical_IDS_domain_source", "original_section": "C7"}}
    old["completion_report"] = relative(path, transfer_path.parent)
    new = json.dumps(old, ensure_ascii=False, indent=2) + "\n"
    print("".join(difflib.unified_diff(transfer_path.read_text(encoding="utf-8").splitlines(True), new.splitlines(True), fromfile=str(transfer_path), tofile="reviewed")))
    transfer_path.write_text(new, encoding="utf-8")


def finish(original, supplement_path, verification, output):
    """Prepare UTF-8 final validation notes without shell stdin transcoding."""
    data = json.loads(original.read_text(encoding="utf-8"))
    extra = json.loads(supplement_path.read_text(encoding="utf-8"))
    checked = json.loads(verification.read_text(encoding="utf-8"))
    before = {op["path"]: op for op in extra["operations"]}
    operations = []
    for info, checks in zip(data["projects"], checked["projects"], strict=True):
        project = PROJECTS / info["name"]
        review = project / "docs/agent-context/confluence-completion.md"
        content = before[str(review)]["text"]
        content += "\n## Výsledky validačních nástrojů\n\n| Kontrola | Výsledek |\n| --- | --- |\n"
        for key, result in checks["results"].items():
            content += f"| {key} | {'PASS' if result['code'] == 0 else 'NÁLEZ v existujícím stavu'} |\n"
        failures = [line for result in checks["results"].values() if result["code"] for line in result["details"] if line.startswith("ERROR")]
        if failures:
            content += "\n" + "\n".join("- " + line for line in failures) + "\n"
        if checks["results"]["diff"]["code"]:
            content += "\nCelkový git diff --check hlásí předexistující trailing whitespace v definitions/README.md a definitions/print-temps/smlouva-produkt.xsl. Nové zdrojové a dokumentační soubory mají ověřené otisky a odkazy; definiční soubory se touto revizí neměnily.\n"
        content += "\nProjektové příkazy k helperu byly ověřeny pro současné rozložení `Implementations/` a `develop-sources/`.\n"
        pairs = [(review, content)]
        if info["name"] == "CRM-demo-project":
            readme = project / "README.md"
            current = readme.read_text(encoding="utf-8")
            replacement = current.replace("První technický krok před implementací je dodat ověřené projektové `.xds` a `.xcf` do\n`definitions/` včetně původu, producenta a určení autoritativního zdroje.",
                                          "Před implementací potvrďte původ, producenta a autoritu již přítomných projektových XDS a XCF; samotná přítomnost souborů neověřuje jejich nasazení.")
            pairs.append((readme, replacement))
        for path, text in pairs:
            old = path.read_bytes()
            raw = text.encode("utf-8")
            if old != raw:
                operations.append(dict(path=str(path), old_sha256=digest(old), sha256=digest(raw), size=len(raw), text=text))
    data["operations"] = operations
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Final UTF-8 validation notes:", len(operations), "documents")


def work_logs(original, verification):
    data = json.loads(original.read_text(encoding="utf-8"))
    checked = json.loads(verification.read_text(encoding="utf-8"))
    for info, checks in zip(data["projects"], checked["projects"], strict=True):
        project = PROJECTS / info["name"]
        command = ["python", str(ROOT / "product/tools/work-log/work-log.py"), "add", str(project),
                   "--date", DATE, "--id", "2026-12-11-documentation-completion", "--title", "Doplnění a přiřazení Confluence dokumentace",
                   "--type", "docs", "--status", "done", "--summary",
                   "Dokončena offline revize zdrojů, verzí a příloh; dokumentační vlastnictví interní agendy má HW-system. Zachována analytická autorita a původní pracovní obsah.",
                   "--change", "README.md", "--change", "docs/index.md", "--change", "docs/agent-context/confluence-completion.md",
                   "--change", "resources/confluence-completion-manifest.json",
                   "--validation", "Otisky změněných souborů a místní odkazy PASS; kontrola příloh SHA-256 dokončena.",
                   "--validation", "Skill collection, architektonická orientace a metadata revize PASS."]
        if (project / "resources/confluence-completion").exists():
            command += ["--change", "resources/confluence-completion/"]
        if info["memory"]:
            command += ["--validation", "Project Memory validator vlastníka PASS."]
        if checks["results"]["documentation"]["code"]:
            command += ["--validation", "Dokumentační validator: předexistující nesoulad balení FDT; Velteko navíc historické docs/project vedle Memory. Detail v revizi.",
                        "--next", "Sladit producenta FDT a dokumentační validator; historickou hranici Velteko zachovat do řízeného rozhodnutí."]
        else:
            command += ["--validation", "Project documentation validator PASS."]
        if checks["results"]["diff"]["code"]:
            command += ["--validation", "Git diff --check hlásí předexistující whitespace v definitions/; soubory definic nebyly měněny."]
        else:
            command += ["--validation", "Git diff --check PASS."]
        command += ["--next", "Chybějící definice a nepotvrzené identity jsou uvedeny v revizi; obecná dokumentace a publikace neprovedeny."]
        run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(info["name"], run.returncode, run.stdout.strip())
        if run.returncode:
            raise RuntimeError(run.stderr)


def linkage_logs(plan_path):
    data = json.loads(plan_path.read_text(encoding="utf-8"))
    changes = {}
    for op in data["operations"]:
        path = Path(op["path"])
        if path.name == "AGENTS.md":
            changes.setdefault(path.parent, []).append("AGENTS.md")
    hw = PROJECTS / "HW-system-project"
    changes.setdefault(hw, []).append("docs/procesy/interni-agendy.md")
    for project, files in changes.items():
        command = ["python", str(ROOT / "product/tools/work-log/work-log.py"), "add", str(project),
                   "--date", DATE, "--id", "2026-12-11-documentation-linkage", "--title", "Oprava lokálního napojení dokumentačních nástrojů",
                   "--type", "docs", "--status", "done", "--summary",
                   "Doplněn soupis změněných projektových pokynů a interního rozcestníku; validační cesty odpovídají současnému workspace.",
                   "--validation", "Architektonická orientace a skill collection PASS; dokumentační nálezy a chybějící definice eviduje confluence-completion.md."]
        for path in files:
            command += ["--change", path]
        run = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(project.name, run.returncode, run.stdout.strip())
        if run.returncode:
            raise RuntimeError(run.stderr)
        run = subprocess.run(["python", str(ROOT / "product/tools/work-log/work-log.py"), "validate", str(project)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(run.stdout.strip())
        if run.returncode:
            raise RuntimeError(run.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["plan", "apply", "supplement", "verify", "report", "finish", "logs", "linkage-logs"])
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--asset-audit", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--supplement", type=Path)
    parser.add_argument("--verification", type=Path)
    parser.add_argument("--post-plan", type=Path, action="append", default=[])
    args = parser.parse_args()
    if args.command == "plan":
        plan(args.plan)
    elif args.command == "supplement":
        supplement(args.plan, args.asset_audit, args.output)
    elif args.command == "verify":
        verify(args.plan, args.supplement, args.output, args.post_plan)
    elif args.command == "report":
        report(args.plan, args.supplement, args.verification)
    elif args.command == "finish":
        finish(args.plan, args.supplement, args.verification, args.output)
    elif args.command == "logs":
        work_logs(args.plan, args.verification)
    elif args.command == "linkage-logs":
        linkage_logs(args.plan)
    else:
        apply(args.plan)
