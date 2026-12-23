Cu setarea **Contabilitate storno** bifată, Odoo înregistrează în roșu liniile unei note diverse
stornate: aceleași conturi, pe aceleași părți, cu sume negative. Modulul marchează nota întreagă cu
**Este storno**. Pentru corecțiile introduse manual, folosiți opțiunea **Storno (red reversal)** pe
nota diversă.

**Pasul 1 — Deschideți nota greșită**

1. Deschideți **Facturare → Contabilitate → Note contabile**. Pe o bază cu aplicația Contabilitate
   din Enterprise, meniul pornește din **Contabilitate**.
2. Deschideți nota postată. Apăsați **Intrare inversă**.

![Nota postată MISC/2026/12/0001, Bon de consum BC-12: 602200 cu Debit 500,00 lei și 302200 cu Credit 500,00 lei; butonul Intrare inversă este evidențiat](static/description/01_nota_initiala.png)

**Pasul 2 — Stornați nota**

1. În asistentul **Inversare**, verificați **Jurnal** și completați **Dată Inversare**.
2. Apăsați **Inversare**.

![Asistentul Inversare: Jurnal Diverse operații, câmpul Dată Inversare și butonul Inversare sunt evidențiate](static/description/02_asistent_inversare.png)

Rezultat: Odoo creează și postează nota storno. Conturile sunt aceleași, fiecare sumă rămâne pe aceeași
parte, cu minus.

![Nota storno MISC/2026/12/0002: 602200 cu Debit −500,00 lei și 302200 cu Credit −500,00 lei](static/description/03_nota_storno.png)

**Pasul 3 — Verificați marcajul storno**

1. În nota storno, deschideți pagina **Alte informații**.

Rezultat: **Inversare a** arată nota inițială, iar **Este storno** este bifat automat.

![Nota storno, pagina Alte informații: Inversare a MISC/2026/12/0001 și Este storno bifat, ambele evidențiate](static/description/04_nota_storno_alte_informatii.png)

**Pasul 4 — Stornați o notă storno, dacă este cazul**

1. Deschideți nota storno și apăsați **Intrare inversă**, apoi **Inversare**.

Rezultat: Odoo creează o notă normală, cu sume pozitive, iar **Este storno** nu este bifat.

![Nota MISC/2026/12/0003, stornarea notei storno: 602200 cu Debit 500,00 lei și 302200 cu Credit 500,00 lei](static/description/05_inversare_nota_storno.png)

**Pasul 5 — Introduceți o corecție manuală în roșu**

Opțiunea **Storno (red reversal)** există doar pe notele diverse și se poate modifica doar în ciornă.

1. În **Note contabile**, apăsați **Nou**. Selectați jurnalul **Diverse operații**.
2. În pagina **Alte informații**, bifați **Storno (red reversal)**.
3. În pagina **Elemente jurnal**, adăugați liniile pe aceleași conturi și părți ca nota corectată, cu
   sume negative. Exemplu: 602200 cu Debit −200, 302200 cu Credit −200.
4. Apăsați **Postează**.

![Notă diversă în ciornă, pagina Alte informații: Storno (red reversal) bifat și evidențiat, Este storno bifat automat](static/description/06_optiune_storno_manual.png)

Rezultat: toate liniile notei sunt în roșu.

![Nota storno manuală MISC/2026/12/0004: 602200 cu Debit −200,00 lei și 302200 cu Credit −200,00 lei](static/description/07_nota_storno_manuala.png)

**Pasul 6 — Verificați rulajele**

1. Deschideți **Facturare → Examinare → Elemente jurnal**.
2. Filtrați după conturile notelor și grupați după **Cont**.

Rezultat: sumele storno apar pe aceeași parte ca nota corectată. Totalul fiecărui cont este egal cu
valoarea reală a operației: 500 − 500 + 500 − 200 = 300 lei.

![Elemente jurnal grupate după cont: 602200 cu Debit 300,00 lei și Credit 0,00 lei, 302200 cu Credit 300,00 lei și Debit 0,00 lei; antetele coloanelor Debit și Credit sunt evidențiate](static/description/08_elemente_jurnal_rulaje.png)

**De reținut**

- Stornarea în roșu cere setarea **Contabilitate storno** a companiei bifată (**Facturare →
  Configurare → Setări**). Pentru țara fiscală România, Odoo o bifează automat. Dacă setarea este
  debifată, stornarea rămâne pe partea opusă, deși nota arată **Este storno** bifat.
- Cu opțiunea **Storno (red reversal)**, introduceți întotdeauna sume negative, pe partea notei
  corectate. O sumă pozitivă pe partea opusă rămâne o stornare în negru.
- Câmpul **Funcțiune** al contului vine din modulul `l10n_ro_account_function`. Fișa acelui modul
  descrie completarea și excepțiile.
