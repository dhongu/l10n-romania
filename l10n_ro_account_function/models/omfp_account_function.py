# © 2026 Deltatech
# See README.rst file on addons root folder for license details
"""Funcțiunea conturilor sintetice din planul general de conturi (OMFP 1802/2014).

A = activ, P = pasiv, B = bifuncțional. Cheile sunt conturile de grad 1 (3 cifre) și, unde gradul 2
(4 cifre) are altă funcțiune decât contul lui de grad 1, și conturile de grad 2. Un cont analitic
moștenește funcțiunea contului sintetic (practică contabilă: pct. 593 alin. (1) permite doar
dezvoltarea sinteticelor pe analitice, fără să spună expres că funcțiunea se preia).

Folosit pentru câmpul `l10n_ro_usage` al contului, citit de balanța de verificare și de SAF-T D406
(`AccountType`, MF.GLA.7, și partea soldului pe partener, în MasterFiles Customers / Suppliers).

Sursa: OMFP 1802/2014, Capitolul 14, pct. 594 (marcajele (A), (P), (A/P) din planul de conturi) și
Capitolul 16 (funcțiunea conturilor), forma consolidată la 13.10.2026.

- Clasele 6 și 7 nu au funcțiune în ordin: valorile sunt deduse din sensul de mișcare (cheltuielile
  se debitează → A, veniturile se creditează → P; 609 și 709 invers; 711 și 712 pe ambele părți),
  după regula generală de la pct. 593 alin. (2) (activ: active și cheltuieli; pasiv: datorii,
  capitaluri proprii, venituri și ajustări).
- 581: planul îl marchează (A/P), Capitolul 16 îl numește „cont de activ”; urmăm planul (B).
- 512: Capitolul 16 îl dă bifuncțional, planul marchează 5121, 5124, 5125 cu (A).
- 4428: bifuncțional (A/P în plan). Împărțirea în 44281 / 44282 vine din planul Odoo, nu din ordin.
- Diferențele de preț (308, 348, 368, 378, 388) sunt (A/P) în plan: B, nu P.
- Clasele 8 și 9: planul nu le marchează (A), (P) sau (A/P), iar Capitolul 16 nu le califică, deci
  `get_omfp_function` întoarce `None`. Câmpul `l10n_ro_usage` le pune bifuncționale (conturile în afara bilanțului se debitează și
  se creditează după operațiune, pct. 593 alin. (3)), în afară de `CLASS_8_9_ACTIVE_ACCOUNTS`.
"""

import re

# fmt: off
OMFP_ACCOUNT_FUNCTION = {
    # Clasa 1
    "101": "P", "103": "B", "1031": "P", "104": "P", "105": "P", "106": "P", "107": "B", "108": "B",
    "109": "A", "117": "B", "1175": "P", "121": "B", "129": "A", "141": "P", "149": "A", "151": "P",
    "161": "P", "162": "P", "166": "P", "167": "P", "168": "P", "169": "A",
    # Clasa 2
    "201": "A", "203": "A", "205": "A", "206": "A", "207": "B", "2071": "A", "2075": "P", "208": "A",
    "211": "A", "212": "A", "213": "A", "214": "A", "215": "A", "216": "A", "217": "A",
    "223": "A", "224": "A", "227": "A", "231": "A", "235": "A",
    "261": "A", "262": "A", "263": "A", "264": "A", "265": "A", "266": "A", "267": "A", "269": "P",
    "280": "P", "281": "P", "290": "P", "291": "P", "293": "P", "296": "P",
    # Clasa 3
    "301": "A", "302": "A", "303": "A", "308": "B", "321": "A", "322": "A", "323": "A", "326": "A",
    "327": "A", "328": "A", "331": "A", "332": "A", "341": "A", "345": "A", "346": "A", "347": "A",
    "348": "B", "351": "A", "354": "A", "356": "A", "357": "A", "358": "A", "361": "A", "368": "B",
    "371": "A", "378": "B", "381": "A", "388": "B",
    "391": "P", "392": "P", "393": "P", "394": "P", "395": "P", "396": "P", "397": "P", "398": "P",
    # Clasa 4
    "401": "P", "403": "P", "404": "P", "405": "P", "408": "P", "409": "A", "411": "A", "413": "A",
    "418": "A", "419": "P", "421": "P", "423": "P", "424": "P", "425": "A", "426": "P", "427": "P",
    "428": "B", "4281": "P", "4282": "A", "431": "P", "436": "P", "437": "P",
    "438": "B", "4381": "P", "4382": "A", "441": "P",
    "442": "B", "4423": "P", "4424": "A", "4426": "A", "4427": "P",
    "444": "P", "445": "A", "446": "P", "447": "P", "448": "B", "4481": "P", "4482": "A",
    "451": "B", "453": "B", "455": "P", "456": "B", "457": "P", "458": "B", "4581": "P", "4582": "A",
    "461": "A", "462": "P", "463": "A", "466": "B", "4661": "P", "4662": "A", "467": "P",
    "471": "A", "472": "P", "473": "B", "475": "P", "478": "P", "481": "B", "482": "B",
    "490": "P", "491": "P", "495": "P", "496": "P",
    # Clasa 5
    "501": "A", "505": "A", "506": "A", "507": "A", "508": "A", "509": "P", "511": "A",
    "512": "B", "5121": "A", "5124": "A", "5125": "A", "518": "B", "5186": "P", "5187": "A",
    "519": "P", "531": "A", "532": "A", "541": "A", "542": "A", "581": "B",
    "591": "P", "595": "P", "596": "P", "598": "P",
    # Clasa 6 (dedus din sensul de mișcare)
    "601": "A", "602": "A", "603": "A", "604": "A", "605": "A", "606": "A", "607": "A", "608": "A",
    "609": "P",
    "611": "A", "612": "A", "613": "A", "614": "A", "615": "A", "616": "A", "617": "A", "618": "A",
    "621": "A", "622": "A", "623": "A", "624": "A", "625": "A", "626": "A", "627": "A", "628": "A",
    "635": "A", "641": "A", "642": "A", "643": "A", "644": "A", "645": "A", "646": "A",
    "651": "A", "652": "A", "654": "A", "655": "A", "658": "A",
    "663": "A", "664": "A", "665": "A", "666": "A", "667": "A", "668": "A",
    "681": "A", "686": "A", "691": "A", "694": "A", "695": "A", "697": "A", "698": "A",
    # Clasa 7 (dedus din sensul de mișcare)
    "701": "P", "702": "P", "703": "P", "704": "P", "705": "P", "706": "P", "707": "P", "708": "P",
    "709": "A", "711": "B", "712": "B", "721": "P", "722": "P", "725": "P",
    "741": "P", "751": "P", "754": "P", "755": "P", "758": "P",
    "761": "P", "762": "P", "764": "P", "765": "P", "766": "P", "767": "P", "768": "P",
    "781": "P", "786": "P", "794": "P",
}
# fmt: on

# Conturile din clasele 8 și 9 cu funcțiunea implicită Activ. Nu vine din ordin: e o convenție de
# raportare, după planul de conturi folosit în practică (tichetul 10251, mesajul din 22.12.2026).
CLASS_8_9_ACTIVE_ACCOUNTS = ("891", "892", "903", "921", "922", "923", "924", "925", "931", "933")

USAGE_BY_FUNCTION = {"A": "activ", "P": "pasiv", "B": "bifunctional"}


def get_omfp_function(code):
    """Funcțiunea OMFP a contului cu acest cod: `A`, `P`, `B` sau `None` (clasele 8 și 9, cod nenumeric).

    Întâi contul de grad 2 (4 cifre), apoi cel de grad 1 (3 cifre).
    """
    digits = re.match(r"\d*", code or "").group(0)
    for length in (4, 3):
        if len(digits) >= length:
            function = OMFP_ACCOUNT_FUNCTION.get(digits[:length])
            if function:
                return function
    return None


def get_omfp_usage(code):
    """Valoarea implicită `l10n_ro_usage`: funcțiunea OMFP, altfel Activ pe conturile din
    `CLASS_8_9_ACTIVE_ACCOUNTS` și pe analiticele lor, altfel `bifunctional`."""
    if (code or "").startswith(CLASS_8_9_ACTIVE_ACCOUNTS):
        return "activ"
    return USAGE_BY_FUNCTION.get(get_omfp_function(code), "bifunctional")
