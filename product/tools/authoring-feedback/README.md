# Authoring feedback: lokální eventy a společná evidence

Foundation implementuje FCL kontrakty v1.0 (historie) a v1.1 (nové kumulativní běhy).
Význam a checkpoint pravidla vlastní FCL `references/authoring-feedback-lifecycle.md`.
Používá pouze Python stdlib; síť ani klientské operace nespouští.

```powershell
python tools/authoring-feedback/authoring_feedback.py validate-event --event <event.json>
python tools/authoring-feedback/authoring_feedback.py record <projekt> --event <event.json>
python tools/authoring-feedback/authoring_feedback.py validate <projekt>
python tools/authoring-feedback/authoring_feedback.py check-completion <projekt> --run-id <id> --event <event.json>
python tools/authoring-feedback/authoring_feedback.py scan <projekt>
python tools/authoring-feedback/authoring_feedback.py collect <projekt-1> <projekt-2> --store <privatni-slozka>/feedback.sqlite
python tools/authoring-feedback/authoring_feedback.py report --store <privatni-slozka>/feedback.sqlite
python tools/authoring-feedback/authoring_feedback.py report --store <privatni-slozka>/feedback.sqlite --environment DEV --task-type xds-build
```

`validate` dovoluje staré logy bez eventu. `check-completion` vyžaduje finální v1.1
checkpoint zadaného runu, porovná jej s aktuálním návrhem a ověří existenci lokálních
evidence refs od kořene projektu. Volitelné `--expected-usage`, `--expected-error` a
`--expected-observation` lze opakovat. URI vrací jako externě neověřené. Neověřuje
pravdivost obsahu, oprávnění, úplnost trace ani identitu souboru odkazovaného jen cestou.

`collect` importuje jen zadané projekty do explicitní lokální SQLite databáze mimo
product/.logs/.git/credentials. Databáze obsahuje privátní eventy a zdrojové cesty:
nevkládat do produktu ani verzovaných veřejných souborů. Opakovaný import je
idempotentní, konflikt identity/payloadu nebo checkpointů vrací celou dávku.
Nejde o automatický ingest ani cloudovou službu. Zdrojové logy se nemění; smazání
projektového logu nemaže dříve importovanou historii. Vlastník řídí přístup a retenci.

`scan`/`report` používají poslední kumulativní snapshot na project/run. Logical use
je project/run/product/kind/id/verze/role; selected/loaded se od skutečného executed
liší. `call_count` zahrnuje retries. `recovered_errors` označuje napravené chyby
připsané původci, `detected_errors` kredit detekce a `recovery_credit` kredit nápravy.
Nepřiřazené chyby zůstávají v `unattributed_errors`. Run rating se nepřenáší na skill.
Reporty uvádějí jmenovatel úspěšnosti, velikost vzorku, kontext, kvalitu evidence a
legacy nejasnosti. Kontextové klíče jsou JSON task_type/environment/host/runtime_version.
Výsledky nejsou důkazem příčiny ani automatickým rankingem. Chybějící relace bez
nezávislé instrumentace nelze změřit.
