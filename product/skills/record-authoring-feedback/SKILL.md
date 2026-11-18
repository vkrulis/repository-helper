---
name: record-authoring-feedback
description: Zapíše nebo ověří strukturovaný Authoring Feedback Event pro skutečné použití FCL capability v klientském projektu. Použij při smysluplném checkpointu nebo dokončení authoringového běhu; nepoužívej pouhé načtení skillu jako důkaz použití.
---

# Record authoring feedback

Tato dovednost je společný zapisovací adaptér Repository Foundation. Význam eventu,
identitu capability a počítání určuje kontrakt FCL `authoring-feedback-event-v1.1`;
vrstvové produkty dodávají pouze své feedback profily a doménovou interpretaci.

1. Urči klientský projekt, jeden stabilní `run_id` a účel běhu. Odkazuj na existující
   zadání, Issue, Epic, Session, Checkpoint, capability lock, výstupy a validace;
   nevkládej do eventu celé chaty, prompty, secrets ani produkční data.
2. Rozliš `selected`, `loaded`, `executed`, `validated` a `rated`. `loaded` není
   skutečné použití. Jeden logical use stejné verze a role v jednom runu eviduj jednou;
   retry patří do `retry_count`, ne do dalšího usage.
3. Chybu připiš routingu, guidance, toolu, hostu, vstupu nebo vykonavateli jen s
   doloženou evidencí. Jinak použij `unknown`. Uveď, kdo chybu zjistil a kdo ji opravil;
   recovered error je samostatný pozitivní signál diagnostické capability.
4. Slepé cesty popiš pouze pozorovatelným krokem, důvodem opuštění a náhradou.
   Nezapisuj skryté uvažování.
5. Lidské hodnocení 1–5 žádej nepovinně po smysluplném celku, ne po každém tool callu.
   Neodpovězení neblokuje dokončení; zapiš `not_provided`. Inference z běžného textu
   není `human_explicit` hodnocení.
6. Event nejprve ověř a poté jej append-only zapiš nástrojem:

```powershell
python tools/authoring-feedback/authoring_feedback.py validate-event --event <event.json>
python tools/authoring-feedback/authoring_feedback.py record <projekt> --event <event.json>
python tools/authoring-feedback/authoring_feedback.py validate <projekt>
```

Pro pravidelné read-only vyhodnocení použij `scan`. Agregát je odvozený report, ne
autorita klientského projektu ani povolení měnit produktovou skill.

```powershell
python tools/authoring-feedback/authoring_feedback.py scan <projekt>
```

Pokud cílový host nemá zapisovací adaptér, připrav validní event jako návrh a transparentně
uveď, že nebyl uložen. Nevytvářej náhradní `0.6`; Repository Foundation je mimo A–E / 1–6.

## Uzavření nového běhu

Načti `fcl/references/authoring-feedback-lifecycle.md` z připnuté sestavy. Pro nové
eventy použij v1.1 a kumulativní checkpoint. Před zápisem porovnej návrh s průběhem:
vrácené opravy, neúspěšné pokusy a rozpory výsledku s artefakty/metadaty nesmějí
zmizet. Lokální evidence refs jsou relativní ke kořeni projektu; Markdown odkazy
v denním logu uprav pro složku logu. Změněné soubory nepřebírej z celého Git diffu.

Po zápisu ověř `check-completion <projekt> --run-id <id> --event <event.json>` a do
předání uveď event ID a log. Bez adaptéru uchovej validní návrh a překážku zápisu;
absence lidské známky není překážka. Kontrola návrhu nenahrazuje nezávislý trace.

Pro vyhodnocení více projektů použij `collect <projekt-1> <projekt-2> --store
<privatni-slozka>/feedback.sqlite` a `report --store <cesta>`. Import je offline,
explicitní a idempotentní; databázi drž mimo produkt a veřejný Git. Neimportuj další
projekty ani nic neodesílej bez odpovídajícího zadání. Podrobné příkazy a význam
metrik jsou v `tools/authoring-feedback/README.md` z kořene Foundation produktu.
