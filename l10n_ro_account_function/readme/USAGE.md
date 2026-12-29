Modulul completează singur câmpul **Funcțiune** pe conturi, la instalare și la crearea fiecărui cont.
Verificați valorile și setați excepțiile pe cont.

**Pasul 1 — Verificați funcțiunea după instalare**

1. Deschideți **Facturare → Configurare → Contabilitate → Plan de Conturi**. Pe o bază cu aplicația
   Contabilitate din Enterprise, meniul pornește din **Contabilitate**.
2. Apăsați pictograma coloanelor opționale din dreapta antetului și bifați **Funcțiune**.

Rezultat: fiecare cont are **Activ**, **Pasiv** sau **Bifuncțional**. Funcțiunea nu urmează coloana
**Tip**: 409100 are tipul **Datorii Curente** și funcțiunea **Activ**.

![Lista Plan de Conturi cu coloana Funcțiune evidențiată: 101100, 117500, amortizarea, furnizorii, TVA de plată și veniturile au Pasiv; creanțele, băncile, 581000 (după excepția din Pasul 4) și cheltuielile au Activ; 442810 are Bifuncțional](static/description/01_plan_conturi_functiune.png)

**Pasul 2 — Citiți funcțiunea unui cont**

1. Deschideți contul 281300 **Amortizarea instalațiilor și mijloacelor de transport**.

Rezultat: în pagina **Contabilitate**, **Tip** are valoarea **Depreciere**, iar **Funcțiune** are
valoarea **Pasiv**. Amortizările și ajustările (28x, 29x, 39x, 49x, 59x) sunt conturi rectificative,
deci au funcțiunea Pasiv.

![Formularul contului 281300, pagina Contabilitate: Tip Depreciere și Funcțiune Pasiv, ambele evidențiate](static/description/02_cont_amortizare_pasiv.png)

**Pasul 3 — Creați un cont analitic**

1. În **Plan de Conturi**, apăsați **Nou**.
2. Completați **Cod** 401001 și **Nume Cont** „Furnizori servicii IT”. Selectați **Tip** **Datorii**.
3. Nu completați câmpul **Funcțiune**. Salvați.

Rezultat: modulul ia funcțiunea din contul sintetic, întâi din primele 4 cifre, apoi din primele 3.
Contul 401001 primește **Pasiv**, funcțiunea contului 401.

![Formularul noului cont 401001 Furnizori servicii IT: Cod 401001 și Funcțiune Pasiv, completată de modul, sunt evidențiate](static/description/03_cont_nou_functiune.png)

**Pasul 4 — Setați o excepție pe cont**

Dacă firma ține un cont cu altă funcțiune decât cea din ordin, modificați câmpul manual. Exemplu:
581 este (A/P) în plan, deci modulul îi pune **Bifuncțional**.

1. Deschideți contul 581000 **Viramente interne**.
2. În câmpul **Funcțiune**, selectați **Activ**. Salvați.

Rezultat: valoarea manuală rămâne pe cont și după actualizarea modulului. Excepție: la prima
trecere la versiunea 19.0.1.1.0 sau 20.0.1.1.0, un **Bifuncțional** pus manual pe 891, 892, 903, 921–925, 931 sau 933 devine
**Activ**.

![Formularul contului 581000 Viramente interne: Cod 581000 și Funcțiune Activ, setată manual, sunt evidențiate](static/description/04_exceptie_581_activ.png)

**Pasul 5 — Verificați conturile pe grupe**

1. În **Plan de Conturi**, deschideți meniul căutării.
2. La **Grupează după**, adăugați gruparea personalizată **Funcțiune**.

Rezultat: conturile apar în grupele **Activ**, **Pasiv** și **Bifuncțional**. Grupa
**Bifuncțional** conține conturile (A/P) din plan, conturile 80x, 901 și 902 și excepțiile manuale.

![Lista Plan de Conturi grupată după Funcțiune: grupa Activ (6), grupa Bifuncțional (1) cu 442810 și grupa Pasiv (7)](static/description/05_conturi_grupate_functiune.png)

**Reguli de completare**

- Dacă valoarea **Funcțiune** vine completată la creare (de exemplu la import), modulul o păstrează.
- Clasele 6 și 7 primesc funcțiunea după sensul de mișcare: cheltuieli → **Activ**, venituri →
  **Pasiv**. Excepții: 609 **Pasiv**, 709 **Activ**, 711 și 712 **Bifuncțional**.
- Conturile 891, 892, 903, 921–925, 931 și 933, cu analiticele lor, primesc **Activ**. Celelalte
  conturi din clasele 8 și 9 și codurile nenumerice primesc **Bifuncțional**.
- Dacă modificați codul unui cont existent, modulul nu recalculează funcțiunea. Modificați manual
  câmpul **Funcțiune**.
- Câmpul apare în formularul contului doar dacă țara fiscală a companiei este România.
