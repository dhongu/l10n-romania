`l10n_ro_config` (OCA) tratează o companie ca românească doar dacă are planul de conturi `ro`
(`res.company._check_is_l10n_ro_record`). Pentru celelalte companii ascunde, în ecranele
modelelor care folosesc mixinul lui (inclusiv Setări), orice câmp al cărui nume conține
`l10n_ro`, din orice modul, plus filtrele și butoanele românești, iar din meniul Acțiune scoate
acțiunile modulelor `l10n_ro*`. Criteriul ignoră `account_fiscal_country_id`, așa că o companie
românească din punct de vedere fiscal, dar care nu folosește planul de conturi `ro`, pierde tacit
toate setările `l10n_ro_*` definite de alte module (de exemplu tipul de export ANAF sau standardul
de reevaluare valutară).

Acest modul lărgește criteriul de „înregistrare românească" folosit de `l10n_ro_config`, ca să
includă și `account_fiscal_country_id.code == 'RO'`, fără să modifice codul OCA. Criteriul lărgit
se aplică peste tot unde îl folosește `l10n_ro_config` și modulele OCA care depind de el, inclusiv
în logica lor; câmpul `l10n_ro_accounting` („Folosește Contabilitatea Română") nu se schimbă.
