## 20.0.1.1.0 (2026-12-29)

- Conturile 891, 892, 903, 921–925, 931 și 933, cu analiticele lor, primesc implicit funcțiunea
  **Activ**, nu **Bifuncțional**. Ordinul nu dă funcțiune claselor 8 și 9: valoarea e o convenție de
  raportare. Celelalte conturi din clasele 8 și 9 rămân **Bifuncțional**.
- La actualizare și la instalarea peste `l10n_ro_storno_enhancement`, conturile de mai sus rămase pe
  **Bifuncțional** trec pe **Activ**. Un **Bifuncțional** pus manual pe ele nu se poate deosebi de
  valoarea implicită și se schimbă și el. O bază care vine de pe 19.0.1.1.0 a trecut deja prin
  această schimbare: valorile ei rămân.
- Port din 19.0.1.1.0.

## 20.0.1.0.1 (2026-12-23)

- Bannerul din Odoo Apps arată o captură a modulului, ca la celelalte module din suită.

## 20.0.1.0.0 (2026-12-23)

- Migrare la Odoo 20.0.
- Corecție: un cont creat din formular pornește cu **Funcțiune** necompletată, deci primește
  funcțiunea din contul sintetic. Înainte rămânea **Bifuncțional**.

## 19.0.1.0.0 (2026-12-22)

- Modul nou: câmpul `l10n_ro_usage` (funcțiunea contului), mutat din
  `l10n_ro_storno_enhancement`, și tabela funcțiunilor din OMFP 1802/2014, mutată din
  `l10n_ro_saft_export_fix`. Funcțiunea se completează din codul contului la creare și la
  instalare; valorile existente pe bazele cu storno se păstrează.
