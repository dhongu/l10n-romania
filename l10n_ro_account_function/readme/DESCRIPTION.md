Modulul adaugă pe cont câmpul **Funcțiune**: Activ, Pasiv sau
Bifuncțional, după planul general de conturi din OMFP 1802/2014.

- **O singură sursă** pentru funcțiunea contului, citită de balanța de verificare
  (`l10n_ro_reports_fix`) și de exportul SAF-T D406 (`l10n_ro_saft_export_fix`). Câmpul era
  definit înainte în `l10n_ro_storno_enhancement`, care acum instalează acest modul.
- **Completare automată**: la crearea unui cont, funcțiunea se ia din contul sintetic
  (întâi gradul 2, apoi gradul 1). La instalare, toate conturile companiilor cu țara fiscală
  România primesc funcțiunea din OMFP.
- **Excepții pe cont**: valoarea se poate schimba manual pe orice cont, din
  **Facturare → Configurare → Contabilitate → Plan de Conturi**.
- Clasele 6 și 7 primesc funcțiunea după sensul de mișcare (cheltuieli → Activ, venituri →
  Pasiv). Clasele 8 și 9 nu au funcțiune în ordin: conturile 891, 892, 903, 921–925, 931 și 933
  primesc Activ, iar celelalte rămân Bifuncționale.
- Pe bazele unde câmpul exista deja din `l10n_ro_storno_enhancement`, valorile existente se
  păstrează la instalare. Excepție: conturile 891, 892, 903, 921–925, 931 și 933 rămase pe
  Bifuncțional trec pe Activ.
