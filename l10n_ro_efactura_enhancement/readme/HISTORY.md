## 19.0.0.5.21 (2026-12-26)

- **Citirea stării din SPV nu se mai oprește când răspunsul ANAF nu se poate descărca.**
  Dacă descărcarea dădea eroare (token expirat, limită de cereri, SPV indisponibil), nucleul
  `l10n_ro_edi` cădea cu `KeyError: 'error'`: se oprea tot lotul și se pierdeau stările deja
  citite. Acum eroarea se scrie în istoricul facturii, factura rămâne *Trimis*, iar starea se
  citește din nou, pe același index, la rularea următoare. Celelalte facturi din lot își
  primesc starea (#960).

## 19.0.0.5.20 (2026-12-16)

- **Un lot căzut nu mai oprește trimiterea automată în SPV.** Lotul următor se programa abia
  la finalul lotului curent. Dacă acesta cădea cu o eroare (de exemplu o comandă importată
  modifica în aceeași secundă o factură sau un client din lot), facturile rămase așteptau până
  a doua zi. Acum eroarea se scrie în log, iar cron-ul se reia după 5 minute. După 5 loturi
  căzute la rând nu se mai reia, iar rularea apare ca eșuată în Odoo, până la rularea zilnică
  următoare (tichet #10211).
- **Indexul ANAF nu se mai pierde dacă salvarea pică imediat după încărcare.** Factura era la
  ANAF, dar în Odoo rămânea netrimisă, pleca din nou la lotul următor și era refuzată ca
  dublură. Acum indexul se salvează separat, cu până la 3 încercări.
- O eroare la citirea stării facturilor, la începutul lotului, nu mai împiedică trimiterea.

## 19.0.0.5.19 (2026-12-04)

- **Factura pe un contact al firmei: `PartyLegalEntity` e al firmei, nu al persoanei.**
  `RegistrationName` (BT-44) și `CompanyID` (nr. de registru) se luau de pe contactul
  facturii (`partner.name` / `partner.nrc`), nu de pe `commercial_partner_id`. La o factură
  emisă pe un contact persoană al unei firme, XML-ul trimis în SPV avea numele persoanei
  împreună cu CUI-ul și nr. de registru ale societății, iar în SPV factura apărea ca
  făcută pe persoană fizică. Acum, atât la client, cât și la furnizor, denumirea legală și
  nr. de registru sunt cele ale firmei. Facturile pe firmă (fără contact) se exportă ca înainte.

## 19.0.0.5.18 (2026-12-01)

- **Fișa consultant: Pasul 11 complet.** Importul unei facturi 380 cu total negativ are
  acum captura, calea din meniu, mesajul din istoric în română și cazul de vânzări (nota
  de credit client, fără contul firmei creat la client), plus verificarea din secțiunea 8.
  Codul nu se schimbă (tichet #9900).

## 19.0.0.5.17 (2026-12-01)

- **Contul bancar nu mai e preluat din XML pe facturile cu total negativ.** Odoo
  transformă un Invoice (380) cu total negativ în notă de credit înainte să citească
  contul din `PayeeFinancialAccount`, apoi caută titularul după tipul convertit: pe
  achiziții la compania proprie, pe vânzări la client. Pe un 380 contul e însă al
  emitentului facturii, deci pe vânzări contul nostru putea fi creat la client, iar pe
  achiziții contul furnizorului era căutat la compania proprie. Acum, pe documentele
  convertite, contul din XML nu mai e preluat (rămâne contul propus implicit de Odoo,
  dacă există) și importul explică motivul în istoricul documentului. Un CreditNote (381) original și facturile cu total pozitiv se importă
  ca înainte (tichet #9900). Fișa consultant are pasul nou (Pasul 11) și verificarea
  corespunzătoare.

## 19.0.0.5.16 (2026-11-22)

- **Testele comparației CUI urmează noul comportament din core.** Din 18.11.2026
  (odoo/odoo@b206dd0a2e), `_vat_is_equal` din `account_edi_ubl_cii` ignoră singur
  prefixul de țară, deci `RO12345675` și `12345675` sunt considerate egale și când
  cifra de control e invalidă. Au fost scoase cazurile de test care cereau contrariul și
  cele două teste care fixau vechiul comportament din core. Override-ul modulului rămâne
  pentru instalările cu un core mai vechi; importul facturilor nu se schimbă.

## 19.0.0.5.15 (2026-11-18)

- **Generarea XML-ului nu mai scrie `company_registry` pe clientul fără CUI.** Pentru o
  persoană fizică fără CUI, modulul punea `0000000000000` pe fișa partenerului în
  tranzacția cron-ului „E-Factura: Send TO SPV”. Posibil ca această scriere să dea
  „could not serialize access due to concurrent update”: la PTC, commit-ul a picat pe
  `UPDATE res_partner SET company_registry`, tot lotul s-a anulat și lanțul de loturi
  s-a oprit. Conflictul apare doar dacă același partener e rescris de altcineva (la
  PTC, importul de comenzi marketplace) cât ține lotul tranzacția deschisă, deci nu
  apare la toți clienții. Valoarea o pune singur `l10n_ro_edi` în XML
  (`PartyTaxScheme` și `PartyLegalEntity`), deci XML-ul trimis la ANAF rămâne la fel
  (tichet #10006).
- **Adresa lipsă a clienților persoane fizice se completează înainte de lot, în
  tranzacții scurte.** Generarea XML-ului scria `street = "Principala"` și
  `city = "SECTOR1"` pe partener (aceleași condiții ca înainte: doar persoane fizice din
  România; `street` gol, respectiv București cu oraș gol sau fără „SECTOR") în tranzacția
  lungă a lotului, cu același risc de conflict. Acum cron-ul scrie aceste valori înainte
  de lot, pe fiecare partener, cu commit imediat și până la 3 reîncercări la
  `SerializationFailure`; dacă tot nu reușește, lotul continuă, iar la generarea XML-ului
  scrierea se mai încearcă o dată, ca înainte. Trimiterea manuală nu se schimbă.

## 19.0.0.5.14 (2026-11-17)

- **Cron-ul „E-Factura: Fetch From SPV” nu mai ia facturile încărcate în ultimele 10
  minute.** Când rula în paralel cu trimiterea automată, citea și scria pe facturile
  lotului aflat în trimitere, iar commit-ul trimiterii pica cu „could not serialize
  access due to concurrent update”. Lanțul de loturi se oprea, iar facturile rămase
  plecau abia la rularea din noaptea următoare (tichet #10006).

## 19.0.0.5.13 (2026-11-16)

**Changed**

- Apps Store page (`static/description/index.html`) regenerated with the Terrabit template.

## 19.0.0.5.12 (2026-11-03)

- **No longer depends directly on the OCA module `l10n_ro_config`.** The only field
  used from it, `res.partner.bank.l10n_ro_print_report` (bank accounts written in the
  e-Factura XML when `efactura.get_all_banks` is enabled), is now taken from
  `l10n_ro_report_common`, which defines it with the same name and column, so
  existing data is kept. No functional change; requires a module update.

## 19.0.0.5.11 (2026-10-30)

- **Limita de 3 reîncercări la trimiterea automată în SPV are efect.** Pe
  Odoo 19+ o încărcare eșuată nu mai lasă niciun document e-Factura, deci limita nu
  avea ce număra și factura era retrimisă la fiecare rulare.
  - Cron-ul numără acum eșecurile pe factură (câmpul „Trimiteri SPV eșuate (cron)”);
    după 3 eșecuri factura apare la „Sărite — reîncercări epuizate” în raport.
  - Facturile netrimise încă au prioritate în lot față de cele care au mai eșuat.
  - Readucerea facturii în ciornă resetează contorul.
- **Cron-ul de trimitere se reia la 5 minute doar dacă a avansat.** Se reia când au
  rămas facturi peste lot și cel puțin una a ajuns în SPV la rularea curentă; dacă
  toate trimiterile eșuează (ANAF indisponibil, token expirat), se așteaptă rularea
  următoare.
- Necesită actualizarea modulului (câmp nou pe factură).

## 19.0.0.5.10 (2026-10-30)

- **Cron-ul de fetch status nu se mai reia la nesfârșit.**
  `_cron_l10n_ro_edi_fetch_status` se reprograma la +2 minute oricând exista o
  factură `invoice_sent` în ultimele 30 de zile, chiar dacă ANAF nu răspundea și
  nu se schimba nimic. Acum se reia doar dacă lotul a fost plin (`limit`) **și**
  cel puțin o factură a ieșit din `invoice_sent`; altfel așteaptă intervalul
  normal al cron-ului. Pauza de 2 minute (`_trigger(at)`) rămâne, pentru ANAF.
  - Apelul intern din `_cron_l10n_ro_edi_auto_send` urmează aceeași regulă.

## 19.0.0.5.9 (2026-10-27)

- **Furnizorul nu se mai dublează la importul e-Factura când CUI-ul diferă doar prin
  prefixul RO.** Dacă partenerul are CUI-ul salvat cu `RO` și factura vine fără (sau
  invers), importul XML (inclusiv din SPV) folosește partenerul existent în loc să
  creeze unul nou.
  - Se compară doar CUI-uri românești valide (cifră de control corectă), indiferent
    de majuscule și spații; CUI-urile diferite sau invalide rămân distincte.
  - Partenerii, facturile și reconcilierile existente nu se modifică.

## 19.0.0.5.8 (2026-10-23)

- **Buton „Resetează trimiterea SPV” pentru facturile rămase fără index.** Când SPV
  nu returnează indexul la trimitere, factura rămâne în „așteaptă răspunsul de la
  SPV” și nu poate fi retrimisă. Standardul o deblochează abia după 3 zile, la
  sincronizare.
  - Butonul apare doar în această stare, pentru utilizatorii cu drept de facturare.
  - Cere confirmare, apoi sincronizează întâi cu ANAF. Dacă factura e găsită în SPV,
    i se completează starea și nu se resetează nimic, deci nu apare un dublet.
  - Altfel, trimiterea e marcată ca eșuată, cu nota în chatter, iar factura se
    retrimite din „Trimite” sau din „Retrimite în SPV”.
  - Necesită actualizarea modulului (buton nou în formularul facturii).

## 19.0.0.5.7 (2026-10-22)

- Listed on Odoo Apps as *e-Factura Enhancements* (was *eFactura Enhancement*). The technical name `l10n_ro_efactura_enhancement` does not change.

## 19.0.0.5.6 (2026-10-17)

- **Stornourile pleacă în SPV cu referința facturii corectate.** Nota de credit
  trimisă în e-Factura nu conținea `cac:BillingReference` (BT-25 / BT-26): în 19.0
  standardul lasă nodul gol pentru CIUS-RO. Cumpărătorul nu putea lega stornoul de
  factura inițială, iar art. 319 alin. (20) lit. r) din Codul fiscal cere numărul și
  data facturii corectate.
  - Numărul și data se iau din factura stornată (`reversed_entry_id`).
  - Stornourile create fără legătură cu o factură și facturile obișnuite nu se schimbă.
  - Doar cod Python, nu necesită actualizarea modulului.
  - Fixes dhongu/l10n-romania#637 (EFACTURA-001).

## 19.0.0.5.5 (2026-10-09)

- Odoo Apps banner (`static/description/main_screenshot.png`), generated from `banner.json`. Removed the obsolete root `description/` folder with the old generic banner.

## 19.0.0.5.4 (2026-09-30)

- Own module icon in the flat style of the Terrabit modules, instead of the missing or generic one.

## 19.0.0.5.3 (2026-09-23)

- **O firmă din România fără CUI nu mai pleacă în SPV.** `l10n_ro_edi` completează
  CUI-ul lipsă al clientului cu `0000000000000`. Valoarea e corectă pentru persoane
  fizice fără CNP, dar nucleul o pune și pe firme: verifică doar CUI-ul
  furnizorului, nu și pe al clientului. O factură către o firmă cu CUI-ul
  necompletat ajungea astfel la ANAF fără cumpărător identificat.
  - Blocajul se aplică clienților marcați ca firmă (`is_company`), cu țara România,
    fără CUI sau cu CUI `0000000000000`.
  - Verificarea apare la generarea XML-ului (avertisment în „Trimite și tipărește")
    și încă o dată chiar înainte de transmiterea în SPV, pentru XML-urile generate
    mai devreme. Motivul se scrie în chatter-ul facturii.
  - Persoanele fizice și clienții din alte țări nu sunt afectați.
  - Doar cod Python, nu necesită actualizarea modulului; traducerea în română a
    mesajului se încarcă la actualizare.
- Explicația opțiunii „Nu importa automat facturile primite din SPV" nu apărea în
  română: în `ro.po` textul avea altă ghilimea decât în cod, iar Odoo sărea tăcut
  traducerea.

## 19.0.0.5.2 (2026-09-23)

- **Facturile din POS pleacă din nou în e-Factura cu tipul 751.** Pe 18.0 modulul
  schimba `InvoiceTypeCode` din 380 în 751 pentru orice factură legată de o comandă
  POS (vânzare deja înregistrată pe bonul fiscal). Regula s-a pierdut la rescrierea
  modulului pe 19.0, iar de la migrare facturile din POS au plecat cu 380: ANAF
  număra vânzarea și TVA-ul de două ori (casa de marcat + factura). Semnalat pe
  o instanță de client, confirmat și la un al doilea client (751 până în mai 2026, 380 după
  trecerea pe 19).
  - Stornourile (381) și autofacturarea (389) rămân neschimbate.
  - XML-urile deja trimise nu se modifică.
  - Doar cod Python, nu necesită actualizarea modulului.

## 19.0.0.4.4 (2026-09-10)

- **Trunchiere referință aviz de expediție (BT-16) la 200 de caractere.**
  Modulul `deltatech_account_edi_ubl_advice` (când e instalat) concatenează în
  `cac:DespatchDocumentReference/cbc:ID` numele tuturor livrărilor (pickingurilor)
  facturate, fără nicio limită de lungime. Pe comenzi cu multe livrări parțiale
  acumulate în timp, lista depășea cele 200 de caractere admise de
  ANAF pentru BT-16, iar factura era respinsă la transmitere cu **BR-RO-L200**.
  - Suprascriem `_get_invoice_node` (nu `_add_invoice_header_nodes`), ca fix-ul
    să nu depindă de ordinea de încărcare față de
    `deltatech_account_edi_ubl_advice`: la momentul în care `super()` se
    termină, `document_node` e deja complet construit. Dacă acel modul nu e
    instalat, nodul lipsește și nu se face nimic — zero dependență nouă.
  - Trunchierea păstrează cât mai multe referințe întregi de picking, în loc să
    taie în mijlocul unui nume (simetric cu `_l10n_ro_shorten_payment_identifier`
    de la BT-13/14).
  - Doar cod Python, nu necesită actualizarea modulului.

## 19.0.0.4.3 (2026-09-09)

- **Limita reală pentru Avizul de plată (BT-83) e 140 de caractere, nu 200.**
  Trunchierea livrată anterior tăia `cbc:PaymentID` /
  `cbc:InstructionID` la 200 de caractere, dar limita impusă de CIUS-RO pentru
  BT-83 este 140, verificată de schematronul ANAF prin regula **BR-RO-L140**.
  Cifra 200 fusese preluată din corespondența unui client, nu din
  răspunsul ANAF — facturile lungi rămâneau respinse și după trunchiere (11
  refuzuri BR-RO-L140 între 01.09 și 09.09.2026).
  - Testele ancorează acum limita în regula de schematron și reproduc
    referința reală respinsă (43 de comenzi pe PTCDRO20689).

## 19.0.0.4.2 (2026-09-08)

- **Fix: `cbc:PrepaidAmount` / `cbc:PayableAmount` nu mai depind de plățile
  alocate în Odoo.** Cât timp factura nu e stinsă, XML-ul trimis la ANAF declară
  din nou `PrepaidAmount = 0` și `PayableAmount` = totalul facturii. E
  comportamentul cerut de livrările cu plata la ramburs: încasarea se
  înregistrează în Odoo pe fluxul de curierat, dar factura trebuie să ceară tot
  totalul.
  - **De ce se pierduse**: logica stătea pe `_add_invoice_monetary_total_vals`,
    un hook care în Odoo 19 e `pass` în standard și nu mai e apelat de nimeni.
    `super()` mergea, deci nu apărea nicio eroare -- valorile pur și simplu nu
    ajungeau în XML. Am mutat-o pe hook-ul real,
    `_ubl_add_legal_monetary_total_prepaid_payable_amount_node`.
  - **Impact practic**: facturile parțial încasate (și cele în „în curs de
    plată") plecau cu o sumă de plată mai mică decât cea datorată de client.
    Facturile complet neîncasate nu erau afectate, fiindcă acolo standardul
    ajunge la aceleași valori.
  - Facturile stinse rămân pe comportamentul standard EN16931
    (BT-115 = BT-112 − BT-113).
  - Test nou (`tests/test_monetary_total_payable.py`) care verifică valorile în
    XML-ul generat, nu metoda în izolare -- exact regresia care a trecut
    neobservată de la migrarea pe 19.0.

## 19.0.0.4.0 (2026-08-21)

- **Importul automat al facturilor primite din SPV este acum oprit implicit.**
  Câmpul `l10n_ro_edi_no_auto_bill` are `default=True`, deci o companie nouă nu
  mai primește ciorne create de cronul nativ „E-Factura: Synchronize with ANAF".
  Fluxul de referință este factura introdusă din comanda de achiziție (sau
  creată din mesajul SPV și legată la comandă); ciorna adusă în paralel de cron
  se dublează cu ea, iar deduplicarea nativă compară doar (CUI, total, dată) și
  nu verifică deloc sensul invers — factura introdusă *după* ce ciorna există
  deja. Pe un client în producție am găsit 6 astfel de dubluri, toate cu ciorna
  creată prima.
  - **Companiile existente nu sunt afectate**: `default` se aplică doar
    companiilor create ulterior, valoarea stocată a celor actuale rămâne
    neschimbată.
  - **Atenție la instalările noi**: comportamentul nativ Odoo 19 (import
    automat) nu mai este cel implicit. Dacă îl vreți, debifați „Nu importa
    automat facturile primite din SPV" din Setări → Contabilitate → eFactura
    SPV.
  - Trimiterea facturilor și sincronizarea statusului (acceptat/refuzat) rămân
    neatinse, ca și până acum.

## 19.0.0.3.23 (2026-07-29)

- **O singură regulă decide dacă factura merge în SPV.** Cele patru căi de
  trimitere se contraziceau pe partenerul fără țară: wizardul „Send & Print" îl
  considera eligibil, în timp ce butonul manual „Trimite în SPV", cronul de
  auto-trimitere și indicatorii din dashboard îl excludeau — deci aceeași
  factură era trimisă pe o cale și ignorată pe alta, iar cifrele din dashboard
  nu corespundeau cu ce se trimitea. Decizia e acum centralizată în
  `account.move._l10n_ro_is_spv_target()`, cu domeniul de căutare echivalent în
  `_l10n_ro_spv_target_domain()`, folosite de toate cele patru.
- **Partenerul fără țară facturat în RON este considerat client român.** Lipsa
  țării pe contact e de regulă o factură internă B2C incompletă, nu un client
  extern, așa că moneda facturii decide: RON înseamnă intern (merge în SPV),
  orice altă monedă înseamnă extern (nu merge). Atenție la reversul regulii —
  un client român real facturat în EUR căruia i-a scăpat țara pe fișă nu mai
  este propus pentru SPV; țara pe partener rămâne singura sursă sigură.
  Eligibilitatea nu înseamnă însă că factura se poate trimite: exportul CIUS-RO
  cere țara, județul, orașul și strada clientului, deci o astfel de factură
  eșuează zgomotos pe constrângerile de export până la completarea fișei
  partenerului — semnalul corect, față de o neconformare ascunsă.
- Indicatorii din dashboard filtrează acum pe partenerul comercial
  (`commercial_partner_id`), nu pe contactul de pe factură (`partner_id`), la
  fel ca logica de trimitere. Cifrele se pot modifica ușor pentru facturile
  emise către un contact al unei companii.

## 19.0.0.3.22 (2026-07-29)

- **Răspunsurile neașteptate de la SPV nu mai crapă interfața.** ANAF răspunde
  frecvent cu HTTP 200 și un corp care nu este payload-ul așteptat (JSON de
  eroare la limita de apeluri sau `id_incarcare` inexistent, text simplu, pagină
  HTML de gateway în mentenanță). `make_efactura_request` din `l10n_ro_edi`
  tratează doar codurile 204/400/401/403/500, așa că un asemenea corp ajungea la
  apelanți și crăpa cu `lxml.etree.XMLSyntaxError: Start tag expected, '<' not
  found` pe *Fetch status* (`stareMesaj`), cu `BadZipFile` pe `descarcare` sau
  cu un PDF corupt salvat de la `transformare`.
  - Se validează primii octeți ai răspunsului față de payload-ul așteptat pe
    endpoint (XML pe `upload`/`uploadb2c`/`stareMesaj`, ZIP pe `descarcare`,
    PDF pe `transformare`, JSON pe listele de mesaje).
  - Când răspunsul nu poate fi payload-ul așteptat, se întoarce `{'error': ...}`
    cu mesajul de eroare ANAF extras din JSON (sau un extras curățat din corpul
    brut), care apare în chatter-ul facturii și în log — deci și diagnosticul
    devine posibil, fără RPC_ERROR.
  - Endpoint-urile necunoscute nu sunt validate, ca să nu blocăm fluxuri noi.
  - Acoperă și copia funcției din `l10n_ro_message_spv`. Doar cod Python, nu
    necesită actualizarea modulului — este suficient un restart.

## 19.0.0.3.21 (2026-07-29)

Port of the 18.0 fix (18.0.0.2.15 / 18.0.0.2.16) that was never forwarded to
19.0: the 19.0 catch-up port of this module predates it.

- **Foreign-customer invoices are no longer offered for SPV upload in "Send &
  Print".** The core `_is_ro_edi_applicable` only checks the issuing company is
  Romanian (`country_code == 'RO'`), so invoices issued to foreign customers
  (e.g. the HU series of a Romanian company) were uploaded to the SPV. The
  check now also excludes invoices whose commercial partner has a country
  explicitly set to something other than RO, matching the filter already
  present on the auto-send cron and on `action_send_to_spv_only`. Partners
  without a country are left untouched to avoid regressions on domestic B2C
  invoices. In 19.0 the wizard builds its checkboxes from
  `_get_default_extra_edis`, so the "Send E-Factura to SPV" checkbox no longer
  shows up at all for those invoices.
- **No more double customer email.** An invoice could be emailed twice: once by
  the operator's manual "Send & Print" at posting time, and again by the
  validated-invoice cron after the SPV validated it (the
  `l10n_ro_spv_validated_email_sent` flag was only set by the cron, so a manual
  send went unnoticed). `account.move.send._send_mails` now sets the flag for
  every invoice actually emailed to the customer through any path. The SPV
  upload path uses `sending_methods={"manual"}` (no email), so cron-only
  invoices are still emailed once, after validation.

## 19.0.0.3.20 (2026-07-28)

- **Import SPV: linia se recalculează din `cbc:LineExtensionAmount` când
  furnizorul completează greșit `cac:Price/cbc:BaseQuantity`.** Core-ul Odoo
  derivă prețul unitar din BT-146 / BT-149 și suprascrie astfel valoarea
  calculată din BT-131. Când furnizorul transmite `BaseQuantity` egal cu
  `InvoicedQuantity` în loc de 1 — tipar întâlnit la mai multe programe de
  facturare — prețul unitar rezultat este de `InvoicedQuantity` ori mai mic
  (ex. 0,00315 lei/m în loc de 1,26 lei/m), iar diferența ajunge tăcut într-o
  linie „Rounding" **fără TVA**. Factura intră cu total corect, dar cu **TVA
  subevaluat**, fără nicio eroare afișată.
  - BT-131 (`cbc:LineExtensionAmount`) este câmp obligatoriu și reprezintă
    valoarea autoritativă a liniei, în timp ce BT-149 este opțional și
    servește doar la exprimarea prețului. Când cele două se contrazic, linia
    se recalculează din BT-131.
  - Se compară subtotalul importat cu BT-131 și se corectează **doar** peste
    toleranța de rotunjire dedusă din numărul de zecimale al BT-146; abaterile
    mici, legitime (preț unitar transmis rotunjit la 2 zecimale), rămân pe
    seama liniei de rotunjire din core.
  - Fiecare linie corectată este semnalată în logurile importului, deci apare
    în chatter-ul facturii.
  - Doar cod Python, nu necesită actualizarea modulului.

## 19.0.0.3.18 (2026-07-03)

- **Opțiune de dezactivare a importului automat de facturi primite din SPV.**
  Cron-ul nativ `E-Factura: Synchronize with ANAF` creează automat ciorne de
  facturi de la furnizori din mesajele primite în SPV (funcție nouă în Odoo 19,
  inexistentă pe 18). S-a adăugat un câmp per companie `l10n_ro_edi_no_auto_bill`
  (Setări → Contabilitate → secțiunea „eFactura SPV") care, când e activat, sare
  peste crearea automată a acestor facturi.
  - Implicit **dezactivat** (`False`): comportamentul nativ rămâne neschimbat;
    activarea este o alegere explicită per companie.
  - Este gardată **doar** metoda dedicată `_l10n_ro_edi_process_bill_messages`;
    procesarea răspunsurilor pentru facturile trimise (acceptat/refuzat) și
    curățarea facturilor neindexate din același cron rămân neatinse.

## 19.0.0.3.17 (2026-07-03)

- **Descrierea nu mai apare dublată în Description + Name.** Când linia avea o
  descriere suplimentară, același text era pus atât în `cbc:Description` cât
  și în `cbc:Name`, rezultând două tag-uri identice. Comportamentul rămâne cel
  al parametrului (descrierea liniei merge în `cbc:Name`), dar tag-ul
  `cbc:Description` se omite când ar fi identic cu `cbc:Name` — rămâne prezent
  doar când descrierea depășește 100 de caractere, ca să poarte textul complet
  (Name e trunchiat la 100, Description la 200). Doar cod Python, nu necesită
  actualizarea modulului.

## 19.0.0.3.16 (2026-07-03)

- **Tag-ul `cbc:Description` este omis când linia nu are descriere proprie.**
  Cu `efactura.use_line_description` activ, dacă numele liniei este identic cu
  `display_name`-ul produsului (linie generată automat, fără text suplimentar),
  în XML ajungea numele produsului (inclusiv codul `[COD]`) ca descriere.
  `get_description` returnează acum doar descrierea suplimentară a liniei
  (numele liniei fără numele produsului), iar când aceasta este goală nodul
  `cbc:Description` (opțional, BT-154) este pus pe `None` și tag-ul nu mai
  apare deloc în XML. `cbc:Name` rămâne numele produsului.
  - Eliminat și fallback-ul pe `product.name` la descrierea implicită
    (independent de parametru): numele produsului nu mai este duplicat în
    Description — el există deja în `cbc:Name` și în
    `cac:SellersItemIdentification`.
  - Doar cod Python, nu necesită actualizarea modulului.

## 19.0.0.3.15 (2026-07-01)

- **Emailul către client este acum un cron separat.** Trimiterea emailului
  pentru facturile validate de SPV era executată în interiorul cron-ului de
  fetch (`_cron_l10n_ro_edi_fetch_status`). Munca este însă complet condusă de
  query și idempotentă (facturi `invoice_validated` cu
  `l10n_ro_spv_validated_email_sent = False`), deci a fost mutată într-un cron
  propriu, `E-Factura: Trimite email facturi validate`
  (`_cron_l10n_ro_spv_send_validated_emails`, rulează la 15 minute).
  - Emailul rulează independent de fluxul de citire/scriere SPV, pe orarul lui.
  - Fiecare companie este izolată în propriul `savepoint`: un eșec la o companie
    nu oprește emailurile pentru celelalte și lasă flag-ul nesetat, deci se reia
    la rularea următoare.
  - Necesită actualizarea modulului (`-u`) pentru a instala noul `ir.cron`.

## 19.0.0.3.14 (2026-07-01)

- **Emailul este complet separat de trimiterea facturilor în SPV.** Cron-ul de
  trimitere (`E-Factura: Send TO SPV`) rula fetch status → trimitere SPV →
  email de raport → reprogramare într-o singură tranzacție. Când emailul de
  raport eșua cu `SerializationFailure: could not serialize access due to
  concurrent update` (conflict pe `account_move` cu importul din marketplace,
  declanșat de `flush`-ul din `unlink`-ul mailului cu `auto_delete`), se făcea
  rollback la **tot**: la trimiterile efective (facturile reapăreau ca „de
  trimis") și la reprogramarea cron-ului (lanțul de auto-trimitere se rupea,
  lăsând restul loturilor netrimise ore întregi).
  - Trimiterile în SPV se **comit imediat** după `_generate_and_send_invoices`,
    înainte de orice pas de email (fără commit în modul test).
  - Emailul de raport este izolat în `savepoint` + `try/except` (eșecul se
    loghează, nu oprește cron-ul) și trecut pe livrare prin coada de mail
    (`force_send=False`), scoțând SMTP-ul și `unlink`-ul cu `auto_delete` din
    tranzacția cron-ului.
  - Emailul către client (după validare SPV, în cron-ul de fetch) este izolat
    la fel: un eșec de email nu mai poate da rollback la statusurile citite din
    SPV, iar factura se reia la rularea următoare (flag-ul
    `l10n_ro_spv_validated_email_sent` rămâne nesetat).

## 19.0.0.3.13 (2026-06-30)

- **Trunchiere referință comandă (BT-13) la 200 de caractere.** Pe facturile de
  revânzare cu multe comenzi consolidate, câmpul „Referință client" (`ref`)
  putea depăși 200 de caractere și ajungea ca atare în `cac:OrderReference/cbc:ID`
  (BT-13), iar ANAF respingea transmiterea cu eroarea **BR-RO-L200** („Numărul
  maxim permis de caractere pentru Referința comenzii (BT-13) este 200").
  Acum BT-13 este limitat la 200 de caractere la generarea XML-ului, simetric
  cu limitarea deja existentă pe `cbc:SalesOrderID` (BT-14), în
  `_ubl_add_order_reference_node`.
