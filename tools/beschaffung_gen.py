"""Baut den Beschaffungs-Block (Klausur Woche ab 14.12.2026) in data.js.

Alle Ergebnisse werden hier gerechnet (Decimal, kaufmännisch gerundet), nichts von Hand.
Lauf: py -I tools/beschaffung_gen.py   (aus dem lernapp-Ordner)
Ersetzt den Bereich zwischen den Markern in data.js, darf also mehrfach laufen.
Quellen (nur hier im Kommentar, nicht in der App): Moodle Beschaffung 09_Zusammenfassung,
Optimale Bestellmenge (1) bis (4), GSL_ABC-Analyse_Aufgabe, 03_Angebotsvergleich, 08-01, 08-02.
"""
import json
import math
import re
from decimal import Decimal as D, ROUND_HALF_UP, ROUND_CEILING
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "// ===== BESCHAFFUNG-KLAUSUR START =====", "// ===== BESCHAFFUNG-KLAUSUR END ====="
CAT = "bs-klausur"


def r2(x):
    return D(x).quantize(D("0.01"), ROUND_HALF_UP)


def up(x):
    return int(D(x).to_integral_value(ROUND_CEILING))


def de(x, dec=2):
    """Deutsche Schreibweise: 1.234,56"""
    s = f"{float(x):,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def eur(x):
    return de(x) + " €"


def num(x):
    return float(r2(x)) if D(x) != D(x).to_integral_value() else int(x)


def F(label, answer, unit=None, tol=None):
    f = {"label": label, "answer": num(answer)}
    if unit:
        f["unit"] = unit
    if tol is not None:
        f["tol"] = float(tol)
    return f


def OPT(label, options, answer):
    assert answer in options, (answer, options)
    return {"label": label, "options": options, "answer": answer}


CALCS, QUESTIONS, CARDS, OPEN, LEARN = [], [], [], [], []


def calc(topic, situation, fields, explanation):
    CALCS.append({"topic": topic, "situation": situation, "fields": fields, "explanation": explanation})


# ---------------------------------------------------------------- optimale Bestellmenge
def andler(J, B, p=None, rate=None, lk_stueck=None):
    """q = Wurzel(2 · J · B ÷ (p · Lagerkostensatz)); bei Lagerkosten je Stück steht die direkt im Nenner."""
    nenner = D(lk_stueck) if lk_stueck is not None else D(p) * D(rate)
    return math.sqrt(float(2 * D(J) * D(B) / nenner))


def tabelle(J, B, ns, p=None, rate=None, lk_stueck=None, mindest=0, aufrunden=False):
    rows = []
    for n in ns:
        menge = D(J) / n
        if aufrunden:
            menge = D(up(menge))
        dlb = menge / 2 + mindest
        if aufrunden:
            dlb = D(up(dlb))
        if lk_stueck is not None:
            lb_eur = None
            lk = r2(dlb * D(lk_stueck))
        else:
            lb_eur = r2(dlb * D(p))
            lk = r2(lb_eur * D(rate))
        bk = r2(D(n) * D(B))
        rows.append({"n": n, "menge": menge, "dlb": dlb, "lb_eur": lb_eur, "lk": lk, "bk": bk, "gk": lk + bk})
    best = min(rows, key=lambda r: r["gk"])
    return rows, best


def tabelle_text(rows, mit_eur=True):
    out = []
    for r in rows:
        teile = [f"{r['n']}× bestellen: Menge {de(r['menge'], 0 if r['menge'] == int(r['menge']) else 2)}",
                 f"Ø Lager {de(r['dlb'], 0 if r['dlb'] == int(r['dlb']) else 1)}"]
        if mit_eur and r["lb_eur"] is not None:
            teile.append(f"Ø Lager {eur(r['lb_eur'])}")
        teile += [f"Lagerkosten {eur(r['lk'])}", f"Bestellkosten {eur(r['bk'])}", f"Gesamt {eur(r['gk'])}"]
        out.append(" · ".join(teile))
    return "\n".join(out)


def opt_label(n):
    return f"{n}× bestellen"


# eigene Tabellenaufgaben: Jahresbedarf so gewählt, dass alles glatt aufgeht
TAB = [
    ("Kaffeebohnen (kg)", 2400, 120, D("12.50"), D("0.10"), [1, 2, 3, 4, 6, 8]),
    ("Druckerpapier (Kartons)", 3600, 80, D("24.00"), D("0.12"), [2, 4, 6, 8, 10]),
    ("Fahrradschläuche", 6000, 140, D("4.00"), D("0.15"), [2, 3, 4, 5, 6]),
    ("Yogamatten", 1200, 60, D("18.00"), D("0.20"), [1, 2, 3, 4, 5]),
    ("Handyhüllen", 12000, 180, D("2.50"), D("0.08"), [2, 3, 4, 5, 6]),
    ("Gartenschläuche", 1800, 90, D("15.00"), D("0.12"), [1, 2, 3, 4, 6]),
]
for name, J, B, p, rate, ns in TAB:
    rows, best = tabelle(J, B, ns, p=p, rate=rate)
    fields = []
    for r in rows:
        fields += [F(f"{r['n']}×: Lagerkosten", r["lk"]), F(f"{r['n']}×: Bestellkosten", r["bk"]), F(f"{r['n']}×: Gesamtkosten", r["gk"])]
    fields.append(OPT("Optimal laut Tabelle", [opt_label(n) for n in ns], opt_label(best["n"])))
    sit = (f"Artikel: {name}\nJahresbedarf {de(J, 0)} Stück · Einstandspreis {eur(p)} · Kosten je Bestellung {eur(B)} · "
           f"Lagerkostensatz {de(rate * 100, 0)} %\n\nFülle die Tabelle für {', '.join(str(n) for n in ns)} Bestellungen im Jahr aus. "
           "Ø Lagerbestand = Bestellmenge ÷ 2. Welche Häufigkeit ist am günstigsten?")
    expl = ("Bestellmenge = Jahresbedarf ÷ Anzahl Bestellungen. Ø Lagerbestand = Bestellmenge ÷ 2, in € mal Einstandspreis. "
            "Lagerkosten = Ø Lagerbestand in € × Lagerkostensatz. Bestellkosten = Anzahl × Kosten je Bestellung.\n\n"
            + tabelle_text(rows) + f"\n\nAm günstigsten: {best['n']}× mit {eur(best['gk'])}.")
    calc("bs-tabelle", sit, fields, expl)

# Variante: Lagerkosten je Stück statt Lagerkostensatz
TAB_STK = [
    ("Schrauben-Sets", 8000, 100, D("0.40"), [2, 4, 5, 8, 10]),
    ("Thermobecher", 3000, 75, D("0.50"), [1, 2, 3, 5, 6]),
    ("Kartonagen", 24000, 300, D("0.10"), [2, 3, 4, 6, 8]),
]
for name, J, B, lks, ns in TAB_STK:
    rows, best = tabelle(J, B, ns, lk_stueck=lks)
    fields = []
    for r in rows:
        fields += [F(f"{r['n']}×: Lagerkosten", r["lk"]), F(f"{r['n']}×: Gesamtkosten", r["gk"])]
    fields.append(OPT("Optimal laut Tabelle", [opt_label(n) for n in ns], opt_label(best["n"])))
    sit = (f"Artikel: {name}\nJahresbedarf {de(J, 0)} Stück · Kosten je Bestellung {eur(B)} · Lagerkosten je Stück und Jahr {eur(lks)}\n\n"
           f"Berechne für {', '.join(str(n) for n in ns)} Bestellungen die Lager- und Gesamtkosten. Ø Lagerbestand = Bestellmenge ÷ 2.")
    expl = ("Hier gibt es keinen Lagerkostensatz, sondern feste Lagerkosten je Stück. Also: Lagerkosten = Ø Lagerbestand (Stück) × Lagerkosten je Stück. "
            "Bestellkosten = Anzahl × Kosten je Bestellung.\n\n" + tabelle_text(rows, mit_eur=False)
            + f"\n\nAm günstigsten: {best['n']}× mit {eur(best['gk'])}.")
    calc("bs-tabelle", sit, fields, expl)

# eigene Andler-Aufgaben
ANDLER = [
    ("Druckerpatronen", 5000, 50, D("20.00"), D("0.10")),
    ("Laufschuhe", 2000, 120, D("60.00"), D("0.15")),
    ("Smartphone-Ladekabel", 40000, 180, D("3.00"), D("0.12")),
    ("Bio-Hundefutter (Sack)", 7200, 95, D("28.00"), D("0.18")),
    ("Kerzen", 18000, 60, D("1.20"), D("0.10")),
    ("Bürostühle", 900, 250, D("140.00"), D("0.16")),
    ("Trinkflaschen", 25000, 400, D("6.40"), D("0.09")),
    ("Bluetooth-Kopfhörer", 3600, 210, D("35.00"), D("0.14")),
    ("Tennisbälle (Dose)", 15000, 75, D("4.50"), D("0.11")),
    ("LED-Leuchtmittel", 50000, 320, D("2.10"), D("0.13")),
]
for name, J, B, p, rate in ANDLER:
    q = andler(J, B, p, rate)
    qa = up(D(str(q)))
    n = r2(D(J) / qa)
    sit = (f"Artikel: {name}\nJahresbedarf {de(J, 0)} Stück · Kosten je Bestellung {eur(B)} · Einstandspreis {eur(p)} · "
           f"Lagerkostensatz {de(rate * 100, 0)} %\n\nBerechne die optimale Bestellmenge mit der Andler-Formel (auf ganze Stück aufrunden) "
           "und wie oft im Jahr dann bestellt wird (2 Nachkommastellen).")
    expl = (f"q = Wurzel(2 × Jahresbedarf × Bestellkosten ÷ (Einstandspreis × Lagerkostensatz))\n"
            f"= Wurzel(2 × {de(J, 0)} × {de(B)} ÷ ({de(p)} × {de(rate, 2)}))\n"
            f"= Wurzel({de(2 * J * B, 0)} ÷ {de(p * rate, 4)}) = {de(q, 2)} → aufgerundet {de(qa, 0)} Stück\n"
            f"Bestellhäufigkeit = {de(J, 0)} ÷ {de(qa, 0)} = {de(n)} mal im Jahr.\n"
            "Falle: Lagerkostensatz als Dezimalzahl einsetzen (10 % = 0,10), und erst unter der Wurzel teilen, dann die Wurzel ziehen.")
    calc("bs-andler", sit, [F("Optimale Bestellmenge", qa, "Stück", 1), F("Bestellhäufigkeit", n, "mal", "0.02")], expl)

# Andler-Kontrolle: im Optimum sind Lager- und Bestellkosten gleich
for name, J, B, p, rate in ANDLER[:4]:
    q = D(str(andler(J, B, p, rate)))
    lk = r2(q / 2 * p * rate)
    bk = r2(D(J) / q * B)
    sit = (f"Artikel: {name}\nJahresbedarf {de(J, 0)} Stück · Kosten je Bestellung {eur(B)} · Einstandspreis {eur(p)} · Lagerkostensatz {de(rate * 100, 0)} %\n\n"
           f"Die exakte optimale Bestellmenge liegt bei {de(q, 2)} Stück. Berechne Lagerkosten, Bestellkosten und Gesamtkosten bei genau dieser Menge (nicht runden).")
    expl = (f"Lagerkosten = q ÷ 2 × Einstandspreis × Lagerkostensatz = {de(q, 2)} ÷ 2 × {de(p)} × {de(rate)} = {eur(lk)}\n"
            f"Bestellkosten = Jahresbedarf ÷ q × Kosten je Bestellung = {de(J, 0)} ÷ {de(q, 2)} × {de(B)} = {eur(bk)}\n"
            f"Gesamt = {eur(lk + bk)}. Merke: Im Optimum sind Lager- und Bestellkosten gleich hoch. So kann man das Ergebnis der Andler-Formel kontrollieren.")
    calc("bs-andler", sit, [F("Lagerkosten", lk, tol="0.05"), F("Bestellkosten", bk, tol="0.05"), F("Gesamtkosten", lk + bk, tol="0.1")], expl)

# ---------------------------------------------------------------- Sammelaufgaben (Originale gelöst)
S = "bs-sammel"
# Sanitätshaus, Desinfektionsmittel, mit Mindestbestand 50 l
J, B, p, rate, mind = 9000, 90, D("10.60"), D("0.20"), 50
ns = [30, 25, 20, 15, 10, 5, 1]
rows, best = tabelle(J, B, ns, p=p, rate=rate, mindest=mind)
q = andler(J, B, p, rate)
fields = [F(f"{r['n']}×: Gesamtkosten", r["gk"]) for r in rows]
fields += [OPT("Optimal laut Tabelle", [opt_label(n) for n in ns], opt_label(best["n"])), F("Andler: optimale Bestellmenge", up(D(str(q))), "Liter", 1)]
calc(S, ("Sanitätshaus, Wischdesinfektion: Jahresbedarf 9.000 l · Einstandspreis 10,60 € je l (frei Haus, kein Mengenrabatt) · "
         "Bestellkosten 90 € je Bestellung · Lagerhaltungskostensatz 20 % · Mindestbestand 50 l\n\n"
         "a) Entscheidungstabelle für 30, 25, 20, 15, 10, 5 und 1 Bestellung(en): Gesamtkosten je Zeile und das Optimum.\n"
         "b) Optimale Bestellmenge mit der Andler-Formel (auf ganze Liter aufrunden)."),
     fields,
     ("Ø Lagerbestand = Bestellmenge ÷ 2 + Mindestbestand (der Mindestbestand liegt immer zusätzlich im Lager). "
      "Lagerhaltungskosten = Ø Lagerbestand in € × 20 %.\n\n" + tabelle_text(rows)
      + f"\n\nOptimum laut Tabelle: {best['n']}× zu je {de(best['menge'], 0)} l, Gesamtkosten {eur(best['gk'])}.\n"
      f"Andler: Wurzel(2 × 9.000 × 90 ÷ (10,60 × 0,20)) = Wurzel(1.620.000 ÷ 2,12) = {de(q, 2)} → {up(D(str(q)))} l, also etwa {de(J / up(D(str(q))), 1)} Bestellungen im Jahr.\n"
      "Ohne Mindestbestand wären alle Lagerkosten um 50 × 10,60 × 0,20 = 106 € niedriger. Das Optimum ändert sich dadurch nicht, weil der Betrag in jeder Zeile gleich ist."))

# Übungsblatt mit Lückentabelle, Einstandspreis steckt in der Tabelle: 39.000 € ÷ 30.000 Stück = 1,30 €
J, B, p, rate = 60000, 220, D("1.30"), D("0.11")
rows, best = tabelle(J, B, [1, 2, 3, 4, 5], p=p, rate=rate)
q = andler(J, B, p, rate)
R = {r["n"]: r for r in rows}
calc(S, ("Jahresbedarf 60.000 Stück · Lagerkostensatz 11 % · bestellfixe Kosten 220 € je Bestellung · kein Mindestbestand.\n"
         "Gegeben aus der Tabelle: bei 1 Bestellung Ø Lagerbestand 30.000 Stück = 39.000 €, Lagerkosten 4.290 €.\n\n"
         "a) Fehlende Werte der Tabelle ergänzen. b) Optimum laut Tabelle. c) Optimale Bestellmenge mit Andler (aufrunden)."),
     [F("3×: Bestellmenge", R[3]["menge"], "Stück"), F("2×: Bestellkosten", R[2]["bk"]), F("5×: Ø Lagerbestand", R[5]["dlb"], "Stück"),
      F("4×: Ø Lagerbestand in €", R[4]["lb_eur"]), F("1×: Gesamtkosten", R[1]["gk"]), F("2×: Gesamtkosten", R[2]["gk"]),
      F("3×: Gesamtkosten", R[3]["gk"]), F("4×: Gesamtkosten", R[4]["gk"]), F("5×: Gesamtkosten", R[5]["gk"]),
      OPT("Optimal laut Tabelle", [opt_label(n) for n in range(1, 6)], opt_label(best["n"])), F("Andler: optimale Bestellmenge", up(D(str(q))), "Stück", 1)],
     ("Erst den Einstandspreis finden: 39.000 € ÷ 30.000 Stück = 1,30 €.\n\n" + tabelle_text(rows)
      + f"\n\nOptimum laut Tabelle: {best['n']}× ({de(best['menge'], 0)} Stück), {eur(best['gk'])}.\n"
      f"Andler: Wurzel(2 × 60.000 × 220 ÷ (1,30 × 0,11)) = Wurzel(26.400.000 ÷ 0,143) = {de(q, 2)} → {up(D(str(q)))} Stück.\n"
      f"d) Abweichung: Die Tabelle prüft nur ganze Bestellhäufigkeiten. Das echte Optimum liegt zwischen 4 und 5 Bestellungen "
      f"(60.000 ÷ {up(D(str(q)))} = {de(60000 / up(D(str(q))))} mal). Die Formel trifft es genau, die Tabelle nur ungefähr."))

# Übungsblatt: 15.000 Stück, 40 €, 10 %, 20 €
J, B, p, rate = 15000, 40, D("20"), D("0.10")
ns = [1, 3, 8, 20, 25, 40]
rows, best = tabelle(J, B, ns, p=p, rate=rate)
q = andler(J, B, p, rate)
nq = D(J) / D(str(q))
lk_q, bk_q = r2(D(str(q)) / 2 * p * rate), r2(nq * B)
calc(S, ("Jahresbedarf 15.000 Stück · Bestellkosten 40 € · Lagerkostensatz 10 % · Einkaufspreis 20 €\n\n"
         "1. Tabelle für 1, 3, 8, 20, 25 und 40 Bestellungen (Gesamtkosten je Zeile).\n2. Optimale Bestellmenge mit Andler (exakt, 2 Nachkommastellen).\n"
         "3. Genaue Bestellhäufigkeit dazu und die Gesamtkosten in dieser Zeile."),
     [F(f"{r['n']}×: Gesamtkosten", r["gk"]) for r in rows]
     + [OPT("Optimal laut Tabelle", [opt_label(n) for n in ns], opt_label(best["n"])), F("Andler: Bestellmenge exakt", D(str(q)), "Stück", "0.02"),
        F("Genaue Bestellhäufigkeit", nq, "mal", "0.02"), F("Gesamtkosten im Optimum", lk_q + bk_q, tol="0.5")],
     (tabelle_text(rows) + f"\n\nOptimum laut Tabelle: {best['n']}× mit {eur(best['gk'])}.\n"
      f"Andler: Wurzel(2 × 15.000 × 40 ÷ (20 × 0,10)) = Wurzel(600.000) = {de(q)} Stück (aufgerundet 775).\n"
      f"Bestellhäufigkeit = 15.000 ÷ {de(q)} = {de(nq)} mal. Ø Lagerbestand = {de(D(str(q)) / 2)} Stück = {eur(r2(D(str(q)) / 2 * p))}.\n"
      f"Lagerkosten {eur(lk_q)}, Bestellkosten {eur(bk_q)}, zusammen {eur(lk_q + bk_q)}. Beide Kostenarten sind im Optimum gleich hoch.\n"
      "4. Steigt der Einkaufspreis, steigen die Lagerkosten (mehr gebundenes Kapital). Die optimale Bestellmenge sinkt, man bestellt öfter kleinere Mengen."))

# Sechs Aufgaben mit Rundung: Stückzahlen auf ganze Stück aufrunden, Beträge auf 2 Stellen
SECHS = [
    (1, 85000, D("1550"), D("8.34"), D("0.07"), None, [1, 2, 3, 4, 5]),
    (2, 80000, D("600"), D("1.69"), D("0.08"), None, [1, 2, 3, 4, 5]),
    (3, 150000, D("1450"), D("0.70"), D("0.11"), None, [1, 2, 3]),
    (4, 50000, D("1750"), D("15.75"), D("0.04"), D("0.63"), [1, 2, 3, 4, 5]),
    (5, 55000, D("450"), D("2.95"), D("0.05"), D("0.15"), [1, 2, 3, 4]),
    (6, 100000, D("1400"), D("5.04"), D("0.05"), D("0.25"), [1, 2, 3, 4]),
]
for nr, J, B, p, rate, lks, ns in SECHS:
    rows, best = tabelle(J, B, ns, p=p, rate=rate, lk_stueck=lks, aufrunden=True)
    q = andler(J, B, p, rate)
    qa = up(D(str(q)))
    tol = (lks if lks is not None else p * rate) + D("0.01")  # ein Stück Rundungsunterschied
    if lks is None:
        kopf = f"Lagerkostensatz {de(rate * 100, 0)} %"
        andl = f"Andler: Wurzel(2 × {de(J, 0)} × {de(B)} ÷ ({de(p)} × {de(rate)})) = {de(q)} → {de(qa, 0)} Stück."
        frage_andler = "Optimale Bestellmenge nach Andler"
    else:
        kopf = f"Lagerkosten je Stück {eur(lks)}"
        andl = (f"Andler mit {de(rate * 100, 0)} % Lagerkostensatz: Wurzel(2 × {de(J, 0)} × {de(B)} ÷ ({de(p)} × {de(rate)})) = {de(q)} → {de(qa, 0)} Stück. "
                f"({de(p)} × {de(rate)} = {de(p * rate, 4)} €, das entspricht ungefähr den Lagerkosten je Stück.)")
        frage_andler = f"Andler bei {de(rate * 100, 0)} % Lagerkostensatz"
    calc(S, (f"Aufgabe {nr} (Stückzahlen auf ganze Stück aufrunden, Beträge auf 2 Nachkommastellen)\n"
             f"Jahresbedarf {de(J, 0)} Stück · {kopf} · Kosten je Bestellung {eur(B)} · Einstandspreis {eur(p)}\n\n"
             f"Tabelle für {', '.join(str(n) for n in ns)} Bestellung(en): Gesamtkosten je Zeile, Optimum, dann {frage_andler}."),
         [F(f"{r['n']}×: Gesamtkosten", r["gk"], tol=tol) for r in rows]
         + [OPT("Optimal laut Tabelle", [opt_label(n) for n in ns], opt_label(best["n"])), F(frage_andler, qa, "Stück", 1)],
         (("Lagerkosten = Ø Lagerbestand in € × Lagerkostensatz." if lks is None else "Lagerkosten = Ø Lagerbestand (Stück) × Lagerkosten je Stück.")
          + " Bestellmenge und Ø Lagerbestand jeweils auf ganze Stück aufgerundet.\n\n" + tabelle_text(rows)
          + f"\n\nOptimum laut Tabelle: {best['n']}× mit {eur(best['gk'])}.\n" + andl
          + "\nKleine Abweichungen um ein paar Cent kommen vom Runden und zählen hier als richtig."))

# ---------------------------------------------------------------- ABC-Analyse
def abc(items, a_bis, b_bis):
    """items: (name, preis, menge). a_bis/b_bis: Anzahl Artikel in A bzw. A+B nach Sortierung."""
    vals = sorted([(n, D(p) * m, p, m) for n, p, m in items], key=lambda x: -x[1])
    G = sum(v for _, v, _, _ in vals)
    out, kum = [], D(0)
    for i, (n, v, p, m) in enumerate(vals):
        ant = v / G * 100
        kum += ant
        out.append({"name": n, "wert": v, "p": p, "m": m, "anteil": ant, "kum": kum, "klasse": "A" if i < a_bis else "B" if i < b_bis else "C"})
    return out, G


def abc_task(topic, titel, items, a_bis, b_bis, frage_klassen, zusatz=""):
    out, G = abc(items, a_bis, b_bis)
    by = {o["name"]: o for o in out}
    top = out[0]
    fields = [F("Gesamtwert", G), F(f"Wertanteil {top['name']}", top["anteil"], "%", "0.06"),
              F(f"Kumuliert nach Platz {a_bis}", out[a_bis - 1]["kum"], "%", "0.06")]
    fields += [OPT(f"Klasse {n}", ["A", "B", "C"], by[n]["klasse"]) for n in frage_klassen]
    zeilen = "\n".join(f"{i + 1}. {o['name']}: {de(o['m'], 0)} × {eur(o['p'])} = {eur(o['wert'])} · {de(o['anteil'], 2)} % · kumuliert {de(o['kum'], 2)} % → {o['klasse']}"
                       for i, o in enumerate(out))
    anteile = {k: sum(o["anteil"] for o in out if o["klasse"] == k) for k in "ABC"}
    sit = titel + "\n" + "\n".join(f"{n}: {de(m, 0)} Stück à {eur(p)}" for n, p, m in items) + \
        "\n\nBerechne Gesamtwert, Wertanteile und kumulierte Anteile und ordne die Artikel den Klassen A, B, C zu (Prozent mit 2 Nachkommastellen)."
    expl = ("1. Wert je Artikel = Menge × Preis. 2. Summe = Gesamtwert. 3. Absteigend sortieren. 4. Anteil = Wert ÷ Gesamtwert × 100, dann kumulieren. "
            "5. A = die wenigen Artikel mit dem größten Wertanteil (ca. 60 bis 80 %), B = ca. 10 bis 25 %, C = der Rest (ca. 5 bis 15 %).\n\n"
            + zeilen + f"\n\nGesamtwert {eur(G)}. Wertanteile: A {de(anteile['A'])} %, B {de(anteile['B'])} %, C {de(anteile['C'])} %." + (("\n" + zusatz) if zusatz else ""))
    calc(topic, sit, fields, expl)


abc_task("bs-abc", "Elektronik-Onlineshop, Jahresabsatz:", [
    ("Laptop", 900, 100), ("Monitor", 250, 224), ("Tastatur", 40, 500), ("Maus", 20, 800),
    ("Webcam", 50, 160), ("USB-Stick", 8, 625), ("HDMI-Kabel", 5, 600), ("Mauspad", 4, 500)], 2, 4, ["Laptop", "Tastatur", "Webcam", "HDMI-Kabel"])
abc_task("bs-abc", "Sportartikel-Händler, Jahresabsatz:", [
    ("E-Bike", 2500, 40), ("Rudergerät", 800, 50), ("Hantelset", 120, 150), ("Laufband", 1500, 10),
    ("Springseil", 10, 300), ("Yogamatte", 25, 120), ("Trinkflasche", 8, 250), ("Stirnband", 4, 250)], 2, 4, ["E-Bike", "Laufband", "Springseil", "Yogamatte"])
abc_task("bs-abc", "Drogerie-Onlineshop, Jahresabsatz:", [
    ("Parfum", 60, 1500), ("Gesichtscreme", 25, 1200), ("Shampoo", 4, 2500), ("Zahnbürste", 3, 3000),
    ("Duschgel", 2, 2000), ("Haarkur", 8, 500), ("Wattepads", 1, 2000), ("Nagelfeile", 2, 500)], 2, 4, ["Gesichtscreme", "Shampoo", "Duschgel", "Wattepads"])
abc_task("bs-abc", "Möbelhaus, Jahresabsatz:", [
    ("Sofa", 1200, 75), ("Kleiderschrank", 900, 50), ("Esstisch", 600, 30), ("Stuhl", 80, 150),
    ("Lampe", 45, 100), ("Kissen", 15, 200), ("Bilderrahmen", 12, 125), ("Vase", 20, 50)], 2, 4, ["Kleiderschrank", "Esstisch", "Stuhl", "Kissen"])
# Originale
abc_task(S, "ABC-Analyse Aufgabe 1 (Artikelnummern):", [(str(n), p, m) for n, p, m in
         [(11, 50, 100), (12, 5, 200), (13, 164, 50), (14, 1180, 40), (15, 11, 200), (16, 19, 200), (17, 249, 50), (18, 50, 90), (19, 6000, 12), (20, 135, 60)]],
         2, 6, ["17", "13", "11", "18"],
         "Grenzfall: Artikel 17 bringt die Summe auf 80,05 %. Mit 19 und 14 allein liegt A bei 72,48 % (im Rahmen 60 bis 80 %), deshalb 17 in B. Wer 17 noch zu A nimmt, liegt knapp über 80 %, das kann man auch vertreten.")
abc_task(S, "ABC-Analyse Aufgabe 2 (Artikelnummern):", [(str(n), p, m) for n, p, m in
         [(601, 130, 365), (602, 250, 1000), (603, 50, 550), (604, 375, 2000), (605, 225, 5556), (606, 60, 167), (607, 310, 403), (608, 120, 104), (609, 120, 188), (610, 80, 63)]],
         2, 4, ["604", "602", "607", "601"], "Die Aufgabe ist glatt gebaut: A = 80 %, B = 15 %, C = 5 %.")

# ---------------------------------------------------------------- Bezugspreis / quantitativer Angebotsvergleich
def bezug(lep, menge, rabatt, skonto, bk):
    lp = r2(D(lep) * menge)
    rab = r2(lp * D(rabatt) / 100)
    zep = lp - rab
    sk = r2(zep * D(skonto) / 100)
    bep = zep - sk
    bzp = bep + D(bk)
    return {"lp": lp, "rab": rab, "zep": zep, "sk": sk, "bep": bep, "bk": D(bk), "bzp": bzp}


def bezug_text(name, b, rabatt, skonto):
    return (f"{name}: Listeneinkaufspreis {eur(b['lp'])} − {de(rabatt, 0)} % Rabatt {eur(b['rab'])} = Zieleinkaufspreis {eur(b['zep'])} "
            f"− {de(skonto, 0)} % Skonto {eur(b['sk'])} = Bareinkaufspreis {eur(b['bep'])} + Bezugskosten {eur(b['bk'])} = Bezugspreis {eur(b['bzp'])}")


EINZEL = [
    ("Bürostühle", D("189.00"), 20, 15, 2, D("95.00")),
    ("Kaffeemaschinen", D("74.50"), 40, 10, 3, D("120.00")),
    ("Sneaker", D("42.00"), 150, 20, 2, D("210.00")),
    ("Rucksäcke", D("29.90"), 80, 12, 3, D("64.00")),
]
for name, lep, m, rab, sk, bk in EINZEL:
    b = bezug(lep, m, rab, sk, bk)
    calc("bs-bezug", (f"Bestellung: {m} {name} zu je {eur(lep)} netto (Listeneinkaufspreis). Lieferantenrabatt {rab} %, Skonto {sk} % bei Zahlung in 10 Tagen, "
                      f"Bezugskosten (Fracht und Verpackung) pauschal {eur(bk)}.\n\nBerechne Zieleinkaufspreis, Bareinkaufspreis und Bezugspreis für die ganze Lieferung und den Bezugspreis je Stück."),
         [F("Zieleinkaufspreis", b["zep"]), F("Bareinkaufspreis", b["bep"]), F("Bezugspreis gesamt", b["bzp"]), F("Bezugspreis je Stück", r2(b["bzp"] / m))],
         bezug_text("Gesamt", b, rab, sk) + f"\nJe Stück: {eur(b['bzp'])} ÷ {m} = {eur(r2(b['bzp'] / m))}.\n"
         "Reihenfolge merken: erst Rabatt vom Listenpreis, dann Skonto vom Zieleinkaufspreis, dann Bezugskosten drauf. Die Umsatzsteuer bleibt immer draußen.")

VERGLEICH = [
    ("100 Gartenstühle", 100, [("Lieferer A", D("45.00"), 10, 2, D("150.00")), ("Lieferer B", D("42.00"), 5, 3, D("180.00")), ("Lieferer C", D("48.00"), 15, 2, D("0.00"))]),
    ("250 Teekannen", 250, [("Lieferer A", D("18.00"), 12, 2, D("90.00")), ("Lieferer B", D("16.80"), 5, 0, D("140.00")), ("Lieferer C", D("19.50"), 20, 3, D("60.00"))]),
    ("60 Akkuschrauber", 60, [("Lieferer A", D("89.00"), 10, 3, D("0.00")), ("Lieferer B", D("82.00"), 0, 2, D("120.00")), ("Lieferer C", D("95.00"), 18, 2, D("75.00"))]),
    ("500 Kopfkissen", 500, [("Lieferer A", D("11.20"), 8, 2, D("250.00")), ("Lieferer B", D("12.40"), 15, 3, D("0.00")), ("Lieferer C", D("10.60"), 0, 2, D("320.00"))]),
]
for titel, m, anb in VERGLEICH:
    res = [(n, bezug(lep, m, rab, sk, bk), rab, sk) for n, lep, rab, sk, bk in anb]
    best = min(res, key=lambda x: x[1]["bzp"])
    assert sorted(x[1]["bzp"] for x in res)[0] != sorted(x[1]["bzp"] for x in res)[1]
    sit = (f"Angebote für {titel} (netto):\n" + "\n".join(
        f"{n}: {eur(lep)} je Stück, Rabatt {rab} %, Skonto {sk} %, Bezugskosten {'frei Haus' if bk == 0 else eur(bk)}" for n, lep, rab, sk, bk in anb)
        + "\n\nBerechne den Bezugspreis jedes Angebots für die ganze Menge. Welches ist am günstigsten?")
    calc("bs-bezug", sit, [F(f"Bezugspreis {n}", b["bzp"]) for n, b, _, _ in res] + [OPT("Günstigstes Angebot", [n for n, *_ in res], best[0])],
         "\n".join(bezug_text(n, b, rab, sk) for n, b, rab, sk in res) + f"\n\nAm günstigsten: {best[0]}. Achtung: Der niedrigste Stückpreis ist nicht automatisch das beste Angebot, Rabatt, Skonto und Bezugskosten entscheiden mit.")

# ---------------------------------------------------------------- Nutzwertanalyse
def nutzwert(gewichte, bewertungen, prozent=True):
    res = {}
    for name, bew in bewertungen.items():
        res[name] = sum((D(g) / 100 if prozent else D(g)) * b for (_, g), b in zip(gewichte, bew))
    return res


NWA = [
    ("Lieferantenauswahl Verpackungsmaterial", [("Preis", 30), ("Qualität", 25), ("Lieferzeit", 20), ("Service", 15), ("Umweltaspekte", 10)],
     {"Lieferer A": [3, 1, 2, 2, 1], "Lieferer B": [2, 3, 2, 1, 3], "Lieferer C": [1, 2, 3, 3, 2]}, True, None),
    ("Auswahl eines Kaffeeröstereien-Lieferanten", [("Geschmack/Qualität", 35), ("Preis", 25), ("Bio-Zertifikat", 15), ("Lieferzuverlässigkeit", 25)],
     {"Rösterei Nord": [3, 1, 3, 2], "Rösterei Süd": [2, 3, 1, 3]}, True, None),
    ("Auswahl eines Druckdienstleisters (Gewichtung in Punkten 1 bis 10)", [("Druckqualität", 10), ("Preis", 8), ("Lieferzeit", 6), ("Erreichbarkeit", 4)],
     {"Druck24": [2, 3, 2, 1], "PrintPro": [3, 2, 1, 3], "Druckhaus Meyer": [3, 1, 3, 1]}, False, None),
    ("Auswahl eines Textil-Lieferanten mit k.o.-Kriterium: Lieferzeit höchstens 14 Tage (Lieferer B braucht 21 Tage)",
     [("Preis", 40), ("Qualität", 30), ("Zahlungsbedingungen", 20), ("Image", 10)],
     {"Lieferer A": [2, 2, 2, 2], "Lieferer B": [3, 3, 2, 3], "Lieferer C": [1, 3, 3, 2]}, True, "Lieferer B"),
]
for titel, gew, bew, proz, ko in NWA:
    res = nutzwert(gew, bew, proz)
    kandidaten = {n: v for n, v in res.items() if n != ko}
    best = max(kandidaten, key=kandidaten.get)
    werte = sorted(kandidaten.values(), reverse=True)
    assert werte[0] != werte[1]
    einheit = "%" if proz else "Punkte"
    sit = (titel + "\nBewertung: 3 = voll erfüllt, 2 = gut, 1 = weniger gut, 0 = nicht erfüllt\n"
           + "\n".join(f"{k} ({g} {einheit}): " + ", ".join(f"{n} {bew[n][i]}" for n in bew) for i, (k, g) in enumerate(gew))
           + "\n\nBerechne die gewichtete Gesamtpunktzahl jedes Angebots und wähle das beste.")
    dez = 2 if proz else 0
    zeilen = "\n".join(f"{n}: " + " + ".join(f"{g}{'%' if proz else ''} × {b}" for (_, g), b in zip(gew, bew[n])) + f" = {de(res[n], dez)}" for n in bew)
    calc("bs-nutzwert", sit, [F(f"Nutzwert {n}", res[n], "Punkte", "0.01") for n in bew] + [OPT("Beste Wahl", list(bew), best)],
         ("Gewichtung × Bewertung je Kriterium, dann addieren. Prozent als Dezimalzahl rechnen (25 % = 0,25).\n\n" if proz else
          "Gewichtungspunkte × Bewertung je Kriterium, dann addieren.\n\n") + zeilen
         + (f"\n\n{ko} hat zwar die meisten Punkte, erfüllt aber das k.o.-Kriterium nicht und fällt raus. Beste Wahl: {best}." if ko else f"\n\nBeste Wahl: {best} mit den meisten Punkten."))

# ---------------------------------------------------------------- Lagerkennziffern
KZ_KONTEN = [
    # AB, EB, Aufwendungen für Waren, Bezugskosten, Zinssatz
    ("Spielwarenhandel", 180000, 140000, 950000, 30000, D("6")),
    ("Getränkegroßhandel", 90000, 110000, 1200000, 40000, D("5")),
    ("Buchhandlung", 250000, 230000, 1100000, 20000, D("4")),
    ("Elektrofachmarkt", 400000, 360000, 2600000, 80000, D("7")),
]
for name, ab, eb, aw, bezk, zins in KZ_KONTEN:
    we = D(ab) + aw + bezk - eb
    dlb = D(ab + eb) / 2
    luh = r2(we / dlb)
    dld = r2(D(360) / luh)
    mehr = eb > ab
    calc("bs-kennziffern", (f"{name}: Warenanfangsbestand {eur(ab)} · Warenendbestand {eur(eb)} · Aufwendungen für Waren {eur(aw)} · Bezugskosten {eur(bezk)}\n\n"
                            "Berechne Wareneinsatz, durchschnittlichen Lagerbestand, Umschlagshäufigkeit (2 Nachkommastellen) und Lagerdauer (1 Nachkommastelle)."),
         [F("Wareneinsatz", we), F("Ø Lagerbestand", dlb), F("Umschlagshäufigkeit", luh, "mal", "0.02"), F("Ø Lagerdauer", dld, "Tage", "0.2")],
         (f"Wareneinsatz = Aufwendungen für Waren + Bezugskosten {'− Bestandsmehrung' if mehr else '+ Bestandsminderung'} = {eur(aw)} + {eur(bezk)} {'−' if mehr else '+'} {eur(abs(ab - eb))} = {eur(we)}\n"
          f"(gleich: AB + Einkäufe − EB = {eur(ab)} + {eur(aw + bezk)} − {eur(eb)})\n"
          f"Ø Lagerbestand = ({eur(ab)} + {eur(eb)}) ÷ 2 = {eur(dlb)}\n"
          f"Umschlagshäufigkeit = {eur(we)} ÷ {eur(dlb)} = {de(luh)}\n"
          f"Lagerdauer = 360 ÷ {de(luh)} = {de(dld, 1)} Tage"
          + ("\nHier ist der Endbestand größer: Es wurde mehr eingekauft als verkauft, die Bestandsmehrung wird abgezogen." if mehr else "")))

KZ_MONATE = [
    ("Schuhgeschäft (Paar)", 520, 6890, 3150, D("6")),
    ("Fahrradladen (Stück)", 85, 1255, 720, D("5")),
    ("Weinhandel (Kisten)", 300, 4250, 2300, D("4")),
]
for name, ab, summe12, absatz, zins in KZ_MONATE:
    dlb = r2(D(ab + summe12) / 13)
    luh = r2(D(absatz) / dlb)
    dld = r2(D(360) / luh)
    calc("bs-kennziffern", (f"{name}: Jahresanfangsbestand {de(ab, 0)} · Summe der 12 Monatsendbestände {de(summe12, 0)} · Jahresabsatz {de(absatz, 0)}\n\n"
                            "Berechne Ø Lagerbestand (2 Nachkommastellen), Umschlagshäufigkeit (2) und Lagerdauer (1) mengenmäßig."),
         [F("Ø Lagerbestand", dlb, "Stück", "0.02"), F("Umschlagshäufigkeit", luh, "mal", "0.02"), F("Ø Lagerdauer", dld, "Tage", "0.2")],
         (f"Ø Lagerbestand = (Jahresanfangsbestand + 12 Monatsendbestände) ÷ 13 = ({de(ab, 0)} + {de(summe12, 0)}) ÷ 13 = {de(dlb)}\n"
          f"Umschlagshäufigkeit = Jahresabsatz ÷ Ø Lagerbestand = {de(absatz, 0)} ÷ {de(dlb)} = {de(luh)}\n"
          f"Lagerdauer = 360 ÷ {de(luh)} = {de(dld, 1)} Tage\nFalle: durch 13 teilen, nicht durch 12, weil der Anfangsbestand dazukommt."))

KZ_RUECK = [(320000, 2880000, 8), (150000, 1650000, 6), (75000, 975000, 10)]
for ab, summe12, luh in KZ_RUECK:
    dlb = r2(D(ab + summe12) / 13)
    we = r2(dlb * luh)
    calc("bs-kennziffern", (f"Jahresanfangsbestand {eur(ab)} · Summe der 12 Monatsendbestände {eur(summe12)} · Lagerumschlagshäufigkeit {luh}\n\n"
                            "Berechne den durchschnittlichen Lagerbestand und den Wareneinsatz."),
         [F("Ø Lagerbestand", dlb), F("Wareneinsatz", we, tol="0.1")],
         (f"Ø Lagerbestand = ({eur(ab)} + {eur(summe12)}) ÷ 13 = {eur(dlb)}\n"
          f"Umschlagshäufigkeit = Wareneinsatz ÷ Ø Lagerbestand, umgestellt: Wareneinsatz = {luh} × {eur(dlb)} = {eur(we)}"))

# ---------------------------------------------------------------- Theorie: Quiz, Karten, offene Fragen
W = "bs-wissen"


def Q(q, options, correct, multi=False):
    QUESTIONS.append({"topic": W, **({"type": "multi"} if multi else {"type": "single"}), "q": q, "options": options, "correct": correct})


Q("Wodurch steigt die optimale Bestellmenge? (2 richtig)",
  ["Der Einstandspreis je Stück sinkt", "Der Einstandspreis je Stück steigt", "Der Mindestbestand wird erhöht",
   "Die bestellfixen Kosten pro Bestellung sinken", "Die bestellfixen Kosten pro Bestellung steigen"], [0, 4], True)
Q("Welche Annahmen braucht das Modell der optimalen Bestellmenge nicht? (2 richtig)",
  ["Kontinuierlicher Materialverbrauch übers Jahr", "Konstante Bestellhäufigkeit als Voraussetzung", "Fixe, mengenunabhängige Lagerkosten",
   "Feste Einstandspreise ohne Mengenrabatt", "Fixe Bestellkosten pro einzelne Bestellung"], [1, 2], True)
Q("Was ist die optimale Bestellmenge?",
  ["Die Menge, bei der die Summe aus Bestell- und Lagerkosten am kleinsten ist",
   "Die Menge, bei der die Bestellkosten im Jahr so niedrig wie möglich sind",
   "Die Menge, die genau bis zum nächsten Mindestbestand im Lager reicht",
   "Die größte Menge, die der Lieferant mit Mengenrabatt liefern kann"], [0])
Q("Was passiert mit den Kosten, wenn ein Händler seltener, aber größere Mengen bestellt?",
  ["Bestellkosten sinken, Lagerkosten steigen", "Bestellkosten steigen, Lagerkosten sinken",
   "Bestell- und Lagerkosten sinken beide gleich", "Bestell- und Lagerkosten bleiben beide gleich"], [0])
Q("Woran erkennt man im Ergebnis, dass die Andler-Formel richtig gerechnet wurde?",
  ["Lagerkosten und Bestellkosten sind im Optimum gleich hoch",
   "Die Bestellhäufigkeit ist immer eine glatte ganze Zahl",
   "Die Lagerkosten sind genau doppelt so hoch wie die Bestellkosten",
   "Die Gesamtkosten entsprechen genau dem halben Jahresbedarf"], [0])
Q("Warum weicht die optimale Bestellmenge laut Tabelle oft von der Andler-Formel ab?",
  ["Die Tabelle prüft nur ausgewählte, ganze Bestellhäufigkeiten",
   "Die Tabelle rechnet mit dem Brutto- statt dem Nettopreis",
   "Die Andler-Formel lässt die Bestellkosten komplett weg",
   "Die Andler-Formel rechnet mit dem Mindestbestand doppelt"], [0])
Q("Welche Gründe sprechen dafür, von der berechneten optimalen Bestellmenge abzuweichen? (3 richtig)",
  ["Mengenrabatte bei größeren Bestellungen", "Begrenzter Lagerplatz im eigenen Lager", "Erwartete Preissteigerungen beim Lieferanten",
   "Die Bestellkosten sind pro Bestellung fix", "Der Lagerkostensatz bleibt das ganze Jahr gleich"], [0, 1, 2], True)
Q("Wie wird der durchschnittliche Lagerbestand in der Bestellmengen-Tabelle berechnet (ohne Mindestbestand)?",
  ["Bestellmenge ÷ 2", "Jahresbedarf ÷ 2", "Bestellmenge × Lagerkostensatz", "Jahresbedarf ÷ Bestellmenge"], [0])
Q("Wie rechnet man den Lagerkostensatz in der Andler-Formel ein?",
  ["Als Dezimalzahl, 12 % werden also zu 0,12", "Als ganze Zahl, 12 % werden also zu 12",
   "Gar nicht, er steht nur in der Tabelle", "Als Kehrwert, 12 % werden also zu 8,33"], [0])
Q("Wonach werden die Artikel bei der ABC-Analyse sortiert?",
  ["Nach ihrem Jahreswert (Menge × Preis), absteigend", "Nach der verkauften Stückzahl, aufsteigend",
   "Nach dem Stückpreis, vom billigsten zum teuersten", "Nach der Artikelnummer im Warenwirtschaftssystem"], [0])
Q("Was ist typisch für A-Güter?",
  ["Wenige Artikel mit einem hohen Anteil am Gesamtwert", "Viele Artikel mit einem kleinen Anteil am Gesamtwert",
   "Artikel, die im Lager besonders viel Platz brauchen", "Artikel, die nur einmal im Jahr bestellt werden"], [0])
Q("Wie sollte man mit A-Gütern beim Einkauf umgehen?",
  ["Genau planen, Preise verhandeln, Bestände eng überwachen", "Grob schätzen und selten kontrollieren, weil sie wenig wert sind",
   "Möglichst große Mengen auf Vorrat legen, ohne Kontrolle", "Nur über den günstigsten Lieferanten ohne Vergleich bestellen"], [0])
Q("Welcher Wertanteil gilt ungefähr für C-Güter?",
  ["Etwa 5 bis 15 % des Gesamtwerts", "Etwa 60 bis 80 % des Gesamtwerts", "Etwa 10 bis 25 % des Gesamtwerts", "Etwa 40 bis 50 % des Gesamtwerts"], [0])
Q("In welcher Reihenfolge wird der Bezugspreis berechnet?",
  ["Listenpreis − Rabatt − Skonto + Bezugskosten", "Listenpreis − Skonto − Rabatt + Bezugskosten",
   "Listenpreis + Bezugskosten − Rabatt − Skonto", "Listenpreis − Rabatt + Bezugskosten − Skonto"], [0])
Q("Was gehört zu den Bezugskosten? (3 richtig)",
  ["Fracht und Versandkosten", "Transportversicherung", "Zoll", "Umsatzsteuer auf die Ware", "Lieferantenskonto"], [0, 1, 2], True)
Q("Wovon wird das Lieferantenskonto berechnet?",
  ["Vom Zieleinkaufspreis, also nach Abzug des Rabatts", "Vom Listeneinkaufspreis, also vor Abzug des Rabatts",
   "Vom Bezugspreis, also nach den Bezugskosten", "Vom Bruttopreis, also inklusive der Umsatzsteuer"], [0])
Q("Wozu dient die Nutzwertanalyse beim Angebotsvergleich?",
  ["Sie bewertet Angebote nach Kriterien, die man nicht in Euro ausdrücken kann",
   "Sie rechnet aus allen Angeboten den günstigsten Bezugspreis heraus",
   "Sie legt fest, wie viel Stück pro Bestellung gekauft werden sollen",
   "Sie teilt die Artikel nach ihrem Wertanteil in drei Klassen ein"], [0])
Q("Ein Angebot erfüllt ein k.o.-Kriterium nicht, hat aber die meisten Punkte. Was gilt?",
  ["Es fällt trotzdem raus und kommt nicht in Frage", "Es gewinnt, weil nur die Punktzahl entscheidet",
   "Seine Punkte werden einfach halbiert und neu verglichen", "Es wird nur genommen, wenn es auch das billigste ist"], [0])
Q("Was bedeutet in der Nutzwertanalyse die Bewertung 3?",
  ["Das Kriterium wird voll erfüllt", "Das Kriterium wird gut erfüllt", "Das Kriterium wird kaum erfüllt", "Das Kriterium ist ein k.o.-Kriterium"], [0])
Q("Wie wirkt eine hohe Lagerumschlagshäufigkeit?",
  ["Weniger gebundenes Kapital und kürzere Lagerdauer", "Mehr gebundenes Kapital und längere Lagerdauer",
   "Höherer Lagerzinssatz und mehr Lagerrisiko", "Längere Lagerdauer, aber geringere Lagerkosten"], [0])
Q("Warum teilt man beim durchschnittlichen Lagerbestand mit Monatswerten durch 13?",
  ["Weil der Jahresanfangsbestand zu den 12 Monatsendbeständen dazukommt", "Weil das kaufmännische Jahr 13 Monate mit je 30 Tagen hat",
   "Weil der Endbestand des Vorjahres doppelt gezählt werden muss", "Weil man so den Mindestbestand automatisch mit herausrechnet"], [0])
Q("Wie rechnet man den Wareneinsatz, wenn der Endbestand kleiner ist als der Anfangsbestand?",
  ["Einkäufe + Bezugskosten + Bestandsminderung", "Einkäufe + Bezugskosten − Bestandsminderung",
   "Einkäufe − Bezugskosten + Bestandsminderung", "Anfangsbestand − Endbestand − Einkäufe"], [0])
Q("Was passiert mit der optimalen Bestellmenge, wenn der Einkaufspreis steigt?",
  ["Sie sinkt, weil das Lagern teurer wird", "Sie steigt, weil man mehr Rabatt bekommt",
   "Sie bleibt gleich, der Preis ist egal", "Sie verdoppelt sich mit dem Preis"], [0])

Q("Was ist das Ziel der Warenwirtschaft?",
  ["Richtige Ware, richtige Menge, rechte Zeit, richtiger Preis und Ort",
   "Möglichst große Mengen einkaufen, damit Mengenrabatte sicher sind",
   "Immer beim billigsten Lieferanten kaufen, egal zu welcher Zeit",
   "Das Lager immer ganz voll halten, damit nie etwas ausverkauft ist"], [0])
Q("Was passiert, wenn Ware zu früh oder in zu großen Mengen auf Lager liegt?",
  ["Hohe Lagerkosten und viel gebundenes Kapital", "Kunden fragen nach, aber die Ware ist nicht da",
   "Die Bestellkosten steigen, weil öfter bestellt wird", "Der Lieferant gibt automatisch einen Mengenrabatt"], [0])
Q("Was passiert, wenn eine gefragte Ware nicht vorrätig ist?",
  ["Der Verkauf entgeht, der Gewinn geht verloren", "Die Lagerkosten steigen durch das volle Lager",
   "Das gebundene Kapital im Lager steigt stark", "Die Bestellkosten im Jahr sinken auf null"], [0])
Q("Was bedeutet Just in time?",
  ["Die Ware kommt erst, wenn sie gebraucht wird, fast ohne Lager",
   "Die Ware wird auf Vorrat gekauft, solange der Preis niedrig ist",
   "Die Ware wird immer pünktlich zum Monatsanfang geliefert",
   "Die Ware wird erst bezahlt, wenn sie verkauft worden ist"], [0])
Q("Was ist ein Nachteil von Just in time?",
  ["Man ist stark von pünktlichen Lieferanten abhängig", "Im Lager ist dauerhaft sehr viel Kapital gebunden",
   "Die Lagerkosten steigen durch große Vorräte stark", "Man braucht ein besonders großes eigenes Lager"], [0])
Q("Welche Vorteile hat Vorratshaltung? (2 richtig)",
  ["Sofort lieferbereit, auch bei Nachfrageschwankungen", "Mengenrabatte und Schutz vor Preissteigerungen",
   "Wenig gebundenes Kapital und niedrige Lagerkosten", "Kein Risiko mehr durch Verderb, Diebstahl oder Mode"], [0, 1], True)
Q("Welche Bezugsquellen sind Primärquellen? (2 richtig)",
  ["Lieferantenbesuch", "Probelieferung", "Messekatalog", "Fachzeitschrift"], [0, 1], True)
Q("Was unterscheidet eine Anfrage von einem Angebot?",
  ["Die Anfrage ist unverbindlich, das Angebot bindet den Anbieter",
   "Die Anfrage bindet den Käufer, das Angebot ist unverbindlich",
   "Beide sind verbindliche Willenserklärungen mit festen Fristen",
   "Beide sind unverbindlich, erst die Lieferung bindet die Partner"], [0])
Q("Ist ein Artikel im Online-Shop ein rechtlich bindendes Angebot?",
  ["Nein, nur eine Aufforderung an den Kunden, selbst zu bestellen",
   "Ja, weil der Preis und die Lieferzeit genau angegeben sind",
   "Ja, aber nur für Kunden, die dort schon einmal bestellt haben",
   "Nein, weil ein Angebot immer schriftlich per Brief kommen muss"], [0])
Q("Ein Lieferant schickt ein Angebot per E-Mail ohne Frist. Wie lange ist er ungefähr gebunden?",
  ["Etwa 24 Stunden", "Etwa eine Woche", "Etwa vier Wochen", "Etwa drei Monate"], [0])
Q("Was bewirkt die Klausel \"solange der Vorrat reicht\" in einem Angebot?",
  ["Sie schränkt die Bindung des Anbieters an das Angebot ein",
   "Sie verpflichtet den Käufer, die ganze Menge abzunehmen",
   "Sie verlängert die Bindungsfrist auf unbestimmte Zeit",
   "Sie macht aus dem Angebot automatisch eine Bestellung"], [0])

CARDS += [
    ("Ziel der Warenwirtschaft", "Richtige Ware zur rechten Zeit zum richtigen Preis in der richtigen Menge am richtigen Ort."),
    ("Zu viel oder zu wenig Lager", "Zu viel oder zu früh: hohe Lagerkosten, gebundenes Kapital. Zu wenig: Nachfrage da, Ware nicht, Gewinn verloren."),
    ("Just in time gegen Vorratshaltung", "JIT: Lieferung erst bei Bedarf, kaum Lager, abhängig vom Lieferanten. Vorrat: sofort lieferbereit, Mengenrabatt, aber hohe Lagerkosten."),
    ("Primär- und Sekundärquellen", "Primär: selbst erhoben (Lieferantenbesuch, Anfrage, Probelieferung). Sekundär: schon vorhanden (Kataloge, Verzeichnisse, Fachpresse, IHK)."),
    ("Anfrage und Angebot", "Anfrage: unverbindlich, keine Willenserklärung. Angebot: Willenserklärung, bindet den Anbieter. Online-Shop, Katalog, Schaufenster sind Anpreisungen."),
    ("Bindung ohne Frist", "Mündlich/Telefon: solange das Gespräch dauert. Brief: etwa 1 Woche. Fax/Mail: etwa 24 Stunden. Freizeichnung: freibleibend, solange der Vorrat reicht."),
    ("Andler-Formel", "q = Wurzel(2 × Jahresbedarf × Kosten je Bestellung ÷ (Einstandspreis × Lagerkostensatz)). Lagerkostensatz als Dezimalzahl."),
    ("Optimale Bestellmenge", "Menge, bei der Bestellkosten + Lagerkosten zusammen am niedrigsten sind. Im Optimum sind beide gleich hoch."),
    ("Bestellmengen-Tabelle: Spalten", "Anzahl Bestellungen · Bestellmenge (Bedarf ÷ Anzahl) · Ø Lagerbestand (Menge ÷ 2) · Ø Lagerbestand in € · Lagerkosten (× Satz) · Bestellkosten (Anzahl × Kosten) · Gesamtkosten"),
    ("Bestellhäufigkeit", "Jahresbedarf ÷ Bestellmenge"),
    ("Annahmen der optimalen Bestellmenge", "gleichmäßiger Verbrauch, fester Einstandspreis ohne Mengenrabatt, fixe Kosten je Bestellung, gleicher Lagerkostensatz. In der Praxis schwanken Nachfrage und Preise."),
    ("Gründe, von der optimalen Bestellmenge abzuweichen", "Mengenrabatt, wenig Lagerplatz, erwartete Preiserhöhung, Lieferengpässe, Saisonware, Verderb oder Mode, Mindestabnahmemengen."),
    ("ABC-Analyse: 5 Schritte", "1. Wert = Menge × Preis. 2. Gesamtwert. 3. Absteigend sortieren. 4. Anteil in % und kumuliert. 5. Klassen A, B, C zuordnen."),
    ("A-, B-, C-Güter (Wertanteil)", "A: ca. 60 bis 80 %, wenige Artikel. B: ca. 10 bis 25 %. C: ca. 5 bis 15 %, viele Artikel."),
    ("Bezugskalkulation", "Listeneinkaufspreis − Rabatt = Zieleinkaufspreis − Skonto = Bareinkaufspreis + Bezugskosten = Bezugspreis (Einstandspreis). Alles netto."),
    ("Bezugskosten", "Versandkosten, Versandverpackung, Transportversicherung, Zoll, Einkaufsvermittlungsgebühren (Provision, Makler)."),
    ("Qualitative Kriterien", "Lieferzeit, Zahlungsbedingungen, Qualität, Produkteigenschaften, Umwelt, Image, Erfahrungen, Service, Lieferbedingungen, Marktstellung."),
    ("Nutzwertanalyse: Ablauf", "Kriterien sammeln → gewichten → k.o.-Kriterien festlegen → Angebote bewerten (0 bis 3) → Gewicht × Bewertung → addieren → entscheiden."),
    ("k.o.-Kriterium", "Muss unbedingt erfüllt sein. Ein Angebot ohne dieses Kriterium fällt raus, egal wie viele Punkte es hat."),
    ("Ø Lagerbestand (Lagerkennziffer)", "(AB + EB) ÷ 2, genauer (Jahresanfangsbestand + 12 Monatsendbestände) ÷ 13"),
    ("Umschlagshäufigkeit und Lagerdauer", "LUH = Wareneinsatz ÷ Ø Lagerbestand (oder Jahresabsatz ÷ Ø Bestand in Stück). DLD = 360 ÷ LUH."),
    ("Wareneinsatz", "AB + Einkäufe (inkl. Bezugskosten) − EB. Rückwärts: Wareneinsatz = LUH × Ø Lagerbestand."),
]

OPEN += [
    {"topic": W, "q": "Vergleiche Just in time und Vorratshaltung: je ein Vorteil und ein Nachteil.",
     "keyPoints": ["bedarf|gebraucht|kaum lager|wenig lager", "kapital|lagerkosten", "lieferant|pünktlich|abhängig|ausfall", "lieferbereit|rabatt|preissteigerung|sofort"],
     "sampleAnswer": "Just in time: Die Ware kommt erst, wenn sie gebraucht wird. Vorteil: kaum Lager, wenig gebundenes Kapital, niedrige Lagerkosten. Nachteil: Man ist von pünktlichen Lieferanten abhängig, bei Lieferausfall steht der Verkauf. Vorratshaltung: Vorteil: sofort lieferbereit, Mengenrabatte, Schutz vor Preissteigerungen. Nachteil: hohe Lagerkosten und viel gebundenes Kapital."},
    {"topic": W, "q": "Nenne Gründe, warum ein Unternehmen von der berechneten optimalen Bestellmenge abweichen kann.",
     "keyPoints": ["rabatt|mengenrabatt", "lager|platz|kapazität", "preis|preiserhöhung|preissteigerung", "lieferengpass|lieferzeit|verfügbar|saison|verderb|mode"],
     "sampleAnswer": "Mengenrabatte machen größere Bestellungen günstiger. Das Lager hat nicht genug Platz für große Mengen. Es werden Preiserhöhungen erwartet, also kauft man vorher mehr. Lieferengpässe oder lange Lieferzeiten. Saisonware, verderbliche oder modische Ware sollte nicht lange liegen. Lieferanten verlangen Mindestabnahmemengen."},
    {"topic": W, "q": "Erkläre, warum die optimale Bestellmenge laut Tabelle von der Andler-Formel abweicht.",
     "keyPoints": ["ganze|ausgewählt|bestimmte|stufen", "genau|exakt", "zwischen"],
     "sampleAnswer": "Die Tabelle rechnet nur ausgewählte, ganze Bestellhäufigkeiten durch (z. B. 4 oder 5 Bestellungen). Das echte Optimum liegt oft dazwischen. Die Andler-Formel rechnet es exakt aus, die Tabelle zeigt nur die beste der geprüften Stufen."},
    {"topic": W, "q": "Welche Annahmen stecken in der optimalen Bestellmenge, und wie sieht es in der Praxis aus?",
     "keyPoints": ["verbrauch|nachfrage|bedarf", "preis|rabatt", "bestellkosten|fix", "praxis|schwank|ändern|unsicher"],
     "sampleAnswer": "Angenommen wird: Der Bedarf ist bekannt und der Verbrauch gleichmäßig, der Einstandspreis ist fest (kein Mengenrabatt), die Kosten je Bestellung sind fix und der Lagerkostensatz bleibt gleich. In der Praxis schwankt die Nachfrage, Preise ändern sich, es gibt Rabatte und Lieferzeiten sind nicht immer gleich. Die Formel ist deshalb eine Orientierung, kein exakter Plan."},
    {"topic": W, "q": "Was passiert, wenn der Einkaufspreis eines Artikels steigt? Gehe auf Lagerkosten und optimale Bestellmenge ein.",
     "keyPoints": ["lagerkosten|gebundenes kapital", "steig", "sinkt|kleiner|weniger", "öfter|häufiger"],
     "sampleAnswer": "Ein höherer Einkaufspreis bindet mehr Kapital im Lager, also steigen die Lagerkosten. Die optimale Bestellmenge sinkt deshalb, man bestellt öfter kleinere Mengen."},
    {"topic": W, "q": "Wie geht man bei einer Nutzwertanalyse vor? Nenne die Schritte.",
     "keyPoints": ["kriterien", "gewicht", "k.o.|ko", "bewert", "addier|summe|gesamt"],
     "sampleAnswer": "1. Relevante Kriterien sammeln. 2. Kriterien nach Bedeutung gewichten. 3. k.o.-Kriterien festlegen. 4. Jedes Angebot pro Kriterium bewerten (3 voll, 2 gut, 1 weniger gut, 0 nicht erfüllt). 5. Gewichtung × Bewertung. 6. Punkte addieren. 7. Das Angebot mit den meisten Punkten wählen, sofern es alle k.o.-Kriterien erfüllt."},
]

# ---------------------------------------------------------------- Lernseiten
LEARN += [
    {"topic": "bs-tabelle", "md": "## Worum es geht\nWer selten bestellt, spart Bestellkosten, hat aber viel im Lager (hohe Lagerkosten). Wer oft bestellt, hat es umgekehrt. Die optimale Bestellmenge ist da, wo **Bestellkosten + Lagerkosten am kleinsten** sind.\n\n## Die Tabelle\n| Spalte | Rechnung |\n|---|---|\n| Bestellmenge | Jahresbedarf ÷ Anzahl Bestellungen |\n| Ø Lagerbestand | Bestellmenge ÷ 2 (+ Mindestbestand, falls gegeben) |\n| Ø Lagerbestand in € | Ø Lagerbestand × Einstandspreis |\n| Lagerkosten | Ø Lagerbestand in € × Lagerkostensatz |\n| Bestellkosten | Anzahl × Kosten je Bestellung |\n| Gesamtkosten | Lagerkosten + Bestellkosten |\n\nSind **Lagerkosten je Stück** gegeben, dann einfach Ø Lagerbestand (Stück) × Lagerkosten je Stück.\n\n## Fallen\n- Lagerkostensatz bezieht sich auf den **Ø Lagerbestand in €**, nicht auf die Bestellmenge.\n- Mit Mindestbestand: der liegt immer zusätzlich im Lager. Das Optimum ändert er nicht.\n- Steht \"auf ganze Stück aufrunden\" da, Bestellmenge und Ø Lagerbestand aufrunden."},
    {"topic": "bs-andler", "md": "## Die Formel\nq = Wurzel( 2 × Jahresbedarf × Kosten je Bestellung ÷ (Einstandspreis × Lagerkostensatz) )\n\n## So rechnest du\n1. Lagerkostensatz als Dezimalzahl (12 % = 0,12)\n2. Zähler: 2 × Jahresbedarf × Bestellkosten\n3. Nenner: Einstandspreis × Lagerkostensatz\n4. Zähler ÷ Nenner, **dann** die Wurzel\n5. Meist auf ganze Stück aufrunden\n6. Bestellhäufigkeit = Jahresbedarf ÷ q\n\n## Kontrolle\nIm Optimum sind **Lagerkosten = Bestellkosten**. Lagerkosten = q ÷ 2 × Preis × Satz, Bestellkosten = Bedarf ÷ q × Kosten je Bestellung.\n\n## Was die Menge verändert\n| Wenn ... | optimale Menge |\n|---|---|\n| Bestellkosten steigen | steigt |\n| Einstandspreis steigt | sinkt |\n| Lagerkostensatz steigt | sinkt |\n| Jahresbedarf steigt | steigt |"},
    {"topic": "bs-abc", "md": "## Die 5 Schritte\n1. Wert je Artikel = Menge × Preis\n2. Gesamtwert = Summe aller Werte\n3. Absteigend nach Wert sortieren\n4. Anteil = Wert ÷ Gesamtwert × 100, dann kumulieren\n5. Klassen zuordnen\n\n## Klassen\n| Klasse | Wertanteil |\n|---|---|\n| A | ca. 60 bis 80 % (wenige Artikel) |\n| B | ca. 10 bis 25 % |\n| C | ca. 5 bis 15 % (viele Artikel) |\n\n## Warum das Ganze\nA-Güter genau planen, Preise verhandeln, Bestände eng überwachen. C-Güter vereinfacht bestellen, größere Mengen, wenig Aufwand.\n\n## Fallen\n- Nach **Wert** sortieren, nicht nach Menge oder Stückpreis.\n- Grenzen sind Richtwerte. Bei einem Grenzfall kurz begründen."},
    {"topic": "bs-bezug", "md": "## Bezugskalkulation\n| Schritt | |\n|---|---|\n| Listeneinkaufspreis (netto) | |\n| − Lieferantenrabatt | % vom Listenpreis |\n| = Zieleinkaufspreis | |\n| − Lieferantenskonto | % vom Zieleinkaufspreis |\n| = Bareinkaufspreis | |\n| + Bezugskosten | Fracht, Verpackung, Versicherung, Zoll, Provision |\n| = Bezugspreis (Einstandspreis) | |\n\n## Quantitativer Angebotsvergleich\nFür jedes Angebot den Bezugspreis für dieselbe Menge ausrechnen, dann vergleichen.\n\n## Fallen\n- Skonto erst **nach** dem Rabatt.\n- Umsatzsteuer gehört nie dazu.\n- Bezugskosten pauschal oder je Stück? Genau lesen.\n- Der billigste Listenpreis ist nicht automatisch das beste Angebot."},
    {"topic": "bs-nutzwert", "md": "## Qualitativer Angebotsvergleich\nKriterien, die man nicht in Euro ausdrücken kann: Lieferzeit, Qualität, Service, Image, Umwelt, Zahlungsbedingungen, Erfahrungen mit dem Lieferanten.\n\n**In der Klausur sind Gewichtung und Punkte vorgegeben.** Du rechnest nur: Gewicht × Punkte, addieren, entscheiden.\n\n## Ablauf\n1. Kriterien sammeln\n2. Gewichten (in % oder Punkten 1 bis 10)\n3. k.o.-Kriterien festlegen\n4. Bewerten: 3 voll, 2 gut, 1 weniger gut, 0 nicht erfüllt\n5. Gewicht × Bewertung\n6. Addieren\n7. Entscheiden\n\n## Beispiel\n| Kriterium (Gewicht) | A |\n|---|---|\n| Anforderungen (25 %) | 3 → 0,75 |\n| Kosten (25 %) | 1 → 0,25 |\n| Produzierbarkeit (15 %) | 2 → 0,30 |\n| Termine (15 %) | 1 → 0,15 |\n| Risiko (20 %) | 3 → 0,60 |\n| **Gesamt** | **2,05** |\n\n## Falle\nWer ein k.o.-Kriterium nicht erfüllt, fällt raus, egal wie viele Punkte."},
    {"topic": "bs-kennziffern", "md": "## Die Formeln\n| Kennziffer | Formel |\n|---|---|\n| Wareneinsatz | AB + Einkäufe (inkl. Bezugskosten) − EB |\n| Ø Lagerbestand | (AB + EB) ÷ 2 oder (AB + 12 Monatsendbestände) ÷ 13 |\n| Umschlagshäufigkeit | Wareneinsatz ÷ Ø Lagerbestand (oder Absatz ÷ Ø Bestand in Stück) |\n| Ø Lagerdauer | 360 ÷ Umschlagshäufigkeit |\n\n## Fallen\n- Monatswerte: durch **13** teilen.\n- Bestandsminderung (AB > EB) zum Wareneinsatz dazu, Bestandsmehrung abziehen.\n- LUH gegeben, Wareneinsatz gesucht: Wareneinsatz = LUH × Ø Lagerbestand.\n- Hohe Umschlagshäufigkeit ist gut."},
    {"topic": W, "md": "## Klausur\n**Di 15.12.2026, 10 bis 12 Uhr.** Handschriftlich, kein Excel. Theorie zum großen Teil zum Ankreuzen.\n\n## Kommt dran (Fragestunde 14.12.)\n- **Warenwirtschaft:** Ziel, Mengenplanung, Bezugsquellen, zu viel oder zu wenig Lager, Just in time gegen Vorratshaltung\n- **Anfrage und Angebot** unterscheiden, wichtige Punkte im Angebot\n- **Optimale Bestellmenge:** Tabelle und Andler-Formel\n- **ABC-Analyse:** wozu und wie\n- **Angebotsvergleich:** quantitativ (Einstandspreis, Schwerpunkt) und qualitativ (Nutzwertanalyse, Gewichtung und Punkte vorgegeben)\n- **Lagerkennziffern:** Ø Lagerbestand, Umschlagshäufigkeit, Ø Lagerdauer\n\n## Warenwirtschaft\n- **Ziel:** die richtige Ware zur rechten Zeit zum richtigen Preis in der richtigen Menge am richtigen Ort.\n- **Zu viel oder zu früh auf Lager:** hohe Lagerkosten, viel Kapital gebunden.\n- **Zu wenig auf Lager:** Kunde will kaufen, Ware fehlt, der Gewinn geht verloren.\n- **Mengenplanung:** große Mengen selten (wenig Bestellkosten, hohe Lagerkosten) oder kleine Mengen oft (umgekehrt). Ziel ist die kleinste Summe, also die optimale Bestellmenge.\n- **Vorratshaltung:** Ware liegt auf Lager. Sofort lieferbereit, Mengenrabatt, Schutz vor Preissteigerung, aber hohe Lagerkosten.\n- **Just in time:** Ware kommt erst, wenn sie gebraucht wird. Kaum Lager, wenig gebundenes Kapital, aber abhängig von pünktlichen Lieferanten.\n- **Bezugsquellen:** Primärquellen sind selbst erhoben (Lieferantenbesuch, Anfrage, Probelieferung, Betriebsbesichtigung). Sekundärquellen gibt es schon (Kataloge, Messekataloge, Verzeichnisse, Fachpresse, IHK).\n\n## Anfrage und Angebot\n| Anfrage | Angebot |\n|---|---|\n| Käufer fragt nach Preis und Bedingungen | Verkäufer sagt, zu welchen Bedingungen er liefert |\n| unverbindlich, keine Willenserklärung | Willenserklärung, bindet den Anbieter |\n\n- **Form:** keine Vorschrift (schriftlich, mündlich, telefonisch).\n- **Bindung ohne Frist:** mündlich oder am Telefon nur während des Gesprächs, Brief etwa 1 Woche, Fax oder Mail etwa 24 Stunden.\n- **Freizeichnung** schränkt die Bindung ein: \"freibleibend\", \"solange der Vorrat reicht\", \"Preisänderung vorbehalten\".\n- **Kein Angebot, sondern Anpreisung:** Prospekt, Katalog, Schaufenster, Artikel im Online-Shop.\n- **Inhalt:** Art und Güte, Menge, Preis, Preisabzüge (Rabatt, Bonus, Skonto), Lieferbedingungen und Lieferzeit, Zahlungsbedingungen, Eigentumsvorbehalt, Erfüllungsort, Gerichtsstand.\n- **Bindung erlischt:** Ablehnung, Bestellung kommt zu spät, Bestellung weicht vom Angebot ab, rechtzeitiger Widerruf.\n\n## Tipp\nJeden Schritt mit Formel hinschreiben. Dann gibt es bei einem Rechenfehler trotzdem Folgepunkte."},
]

TOPICS = [
    ("bs-wissen", "Überblick und Theorie", "🧠", False),
    ("bs-tabelle", "Optimale Bestellmenge: Tabelle", "📊", False),
    ("bs-andler", "Optimale Bestellmenge: Andler-Formel", "🧮", False),
    ("bs-abc", "ABC-Analyse", "🔤", False),
    ("bs-bezug", "Bezugspreis und Angebotsvergleich", "💶", False),
    ("bs-nutzwert", "Nutzwertanalyse", "⚖️", False),
    ("bs-kennziffern", "Lagerkennziffern", "🔁", False),
    (S, "Sammelaufgaben mit Lösung", "📄", True),
]


def js(objs):
    return ",\n".join("  " + json.dumps(o, ensure_ascii=False) for o in objs)


# Selbstprüfung: jede Option-Antwort existiert, keine NaN, jedes Thema hat Inhalt
for c in CALCS:
    for f in c["fields"]:
        if "options" not in f:
            assert f["answer"] == f["answer"] and f["answer"] >= 0, c["situation"][:60]
for t, *_ in TOPICS:
    assert any(c["topic"] == t for c in CALCS) or any(q["topic"] == t for q in QUESTIONS), t
assert all(0 <= i < len(q["options"]) for q in QUESTIONS for i in q["correct"])
# Kontrolle Originalwerte (aus den Unterlagen bekannt)
assert up(D(str(andler(60000, 220, D("1.30"), D("0.11"))))) == 13588
assert round(andler(15000, 40, D("20"), D("0.10")), 2) == 774.60

block = "\n".join([
    START,
    "// M2.2 BESCHAFFUNG: KLAUSUR (Woche ab 14.12.). Erzeugt von tools/beschaffung_gen.py, nicht von Hand ändern.",
    f'CATEGORIES.push({{ id: "{CAT}", subject: "beschaffung", title: "Klausur Di 15.12., 10 bis 12 Uhr", icon: "📦" }});',
    "TOPICS.push(\n" + js([{"id": t, "subject": "beschaffung", "category": CAT, "title": ti, "icon": ic, **({"ordered": True} if o else {})} for t, ti, ic, o in TOPICS]) + "\n);",
    "LEARN.push(\n" + js(LEARN) + "\n);",
    "CALCS.push(\n" + js(CALCS) + "\n);",
    "QUESTIONS.push(\n" + js(QUESTIONS) + "\n);",
    "FLASHCARDS.push(\n" + js([{"topic": W, "front": a, "back": b} for a, b in CARDS]) + "\n);",
    "OPEN_QUESTIONS.push(\n" + js(OPEN) + "\n);",
    END,
])

p = ROOT / "data.js"
src = p.read_text(encoding="utf-8")
if START in src:
    src = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, src, flags=re.S)
else:
    src = src.rstrip() + "\n\n" + block + "\n"
p.write_text(src, encoding="utf-8")
print(f"{len(CALCS)} Rechenaufgaben, {len(QUESTIONS)} Quizfragen, {len(CARDS)} Karten, {len(OPEN)} offene Fragen, {len(LEARN)} Lernseiten")
