# Authoring feedback: aktuální Foundation adaptér

FCL vlastní oba event kontrakty a lifecycle pravidla. Foundation zachovává v1.0
historii a pro nové běhy implementuje v1.1 kumulativní checkpointy, kontrolu předání
a explicitní offline SQLite sběr více klientských projektů. Autoritou zůstává
denní log, databáze je obnovitelná privátní odvozená evidence s konfliktní branou.

Příkazy, provenance, transakční hranice a omezení statistik popisuje produktový
`tools/authoring-feedback/README.md`. Struktura musí projít `validate`, uzavření
konkrétního runu navíc `check-completion` s aktuálním bezpečným návrhem eventu.
Report odděluje původce, detekci, nápravu, fyzická volání a logická použití;
legacy checkpointy hlásí jako nejasné a chybějící běhy bez trace neumí měřit.
