"""Baut den Kommunikation-Testblock (Test 2, Mo 21.12.2026) in data.js.

Lauf: py -I tools/kommunikation2_gen.py   (aus dem lernapp-Ordner)
Ersetzt den Bereich zwischen den Markern in data.js, darf also mehrfach laufen.
Quellen (nur hier, nicht in der App): Skript 07 Positive Sprache, Skript 08 Einwände,
Skript 09 Einwandbehandlung (Übung + PPTX), Skript 10 Kundenbindung, Preisnennungsmethoden.pptx,
Was kostet das_Übung, Kaffeevollautomat_Anwendungsbeispiel, Unterricht 01.12. bis 17.12.
Richtige Antwort steht im Quelltext immer an erster Stelle, die Reihenfolge wird pro Frage fest gemischt.
"""
import json
import random
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "// ===== KOMMUNIKATION-TEST2 START =====", "// ===== KOMMUNIKATION-TEST2 END ====="
CAT = "kom-test2"
UE, EIN, VER, MET, SCH, POS, PRE, BIN = ("kom2-ueberblick", "kom2-einwaende", "kom2-verhalten", "kom2-methoden",
                                         "kom2-schriftlich", "kom2-positiv", "kom2-preis", "kom2-bindung")
TOPICS = [
    (UE, "Was drankommt", "📌"),
    (EIN, "Einwände erkennen: Bezug und Art", "🧐"),
    (VER, "Verhalten bei Einwänden", "🤝"),
    (MET, "Einwandbehandlung: die vier Methoden", "🪃"),
    (SCH, "Schriftlich antworten: Rezension und Beschwerde", "✉️"),
    (POS, "Positive Sprache", "☀️"),
    (PRE, "Preisnennung", "💶"),
    (BIN, "Kundenbindung", "🔁"),
]

LEARN, QUESTIONS, CARDS, OPEN, STRUCT = {}, [], [], [], []


def mc(topic, q, right, wrong, explain, multi=False):
    """right: Liste (multi) oder String; wrong: Liste. Mischt fest pro Frage."""
    rights = right if isinstance(right, list) else [right]
    opts = [(o, True) for o in rights] + [(o, False) for o in wrong]
    random.Random(q).shuffle(opts)
    item = {"topic": topic, "q": q, "options": [o for o, _ in opts],
            "correct": [i for i, (_, ok) in enumerate(opts) if ok], "explain": explain}
    if multi:
        item["type"] = "multi"
    QUESTIONS.append(item)


def card(topic, front, back):
    CARDS.append({"topic": topic, "front": front, "back": back})


def o(topic, q, keys, sample):
    OPEN.append({"topic": topic, "q": q, "keyPoints": keys, "sampleAnswer": sample})


def de(x, dec=2):
    s = f"{float(x):,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def r(x, q="0.01"):
    return D(x).quantize(D(q), ROUND_HALF_UP)


# ================= Überblick =================
LEARN[UE] = """## Test
**Mo 21.12.2026**, im Kommunikationsblock (7:45 bis 11 Uhr). Soll nicht schwer werden.

## Was drankommt
1. **Einwände:** worauf sie sich beziehen und welche Art es ist
2. **Einwandbehandlung:** Ja-und, Bumerang, Frage, Vergleich
3. **Verhalten bei Einwänden** (der Kasten aus Skript 08)
4. **Preisnennung:** Verkleinerung, Zerlegung, Verharmlosung, Vergleich
5. **Kundenbindung**, wahrscheinlich
6. **Kundenorientiert antworten**, mündlich und schriftlich, mit positiver Sprache

## So holst du die Punkte
- **Der Verhaltenskasten zählt immer:** zuhören und ausreden lassen, nicht widersprechen, ruhig und sachlich bleiben, kurz antworten, positiv reagieren. Passt bei Einwänden, in der Kontaktphase und in der Argumentation.
- **In wörtlicher Rede ausformulieren.** Nicht "positiv reagieren" hinschreiben, sondern den Satz, den du wirklich sagst.
- **Konkret statt allgemein.** Wer es weiß, aber zu knapp aufschreibt, verschenkt Punkte.
- **Nur bewerten, was in der Aussage steht.** Nicht drei Schritte weiterdenken, ob eigentlich der Preis dahintersteckt.
- **Signalwörter in der Aufgabe beachten**, z. B. "preisbewusst" heißt: Preisvorteil zählt, also Vergleich.
- **Antworten an Kunden:** positiv, wertschätzend, lösungsorientiert. Dafür gibt es fast immer Punkte.
"""

# ================= Einwände =================
LEARN[EIN] = """## Was ein Einwand ist
Ein Einwand zeigt, dass der Kunde **noch Klärungsbedarf** hat. Er ist kein Angriff, sondern ein Hinweis, was ihn noch zögern lässt.

Eine reine Bedarfsangabe ("Ich brauche bequeme, zuverlässige Schuhe") oder eine Frage ("Kann man die Jeans bei 60 Grad waschen?") ist **kein Einwand**.

## Schritt 1: Worauf bezieht er sich?
| Bezug | Typisch | Beispiel |
|---|---|---|
| **Geschäft** | Personal, Service, Sauberkeit, Ordnung, Übersicht, im Shop Menü und Produkttexte | "Bedient hier auch jemand?" |
| **Verkäufer** | Person, Auftreten, Alter, Qualifikation, Beratung | "Sie sind doch nur Praktikant." |
| **Ware** | Qualität, Funktion, Material, Optik, Verwendung | "Schwitze ich in den Schuhen nicht?" |
| **Preis** | zu hoch, aber auch zu niedrig, Preis-Leistung | "249 € sind ein stolzer Preis." |

Ein Satz kann **zwei Einwände** enthalten: "So billig? Wo ist der Haken?" geht gegen Preis und Ware.

## Schritt 2: Welche Art?
| Art | Woran erkennst du sie? | Beispiel | So reagierst du |
|---|---|---|---|
| **berechtigt** | objektiv richtig oder aus Kundensicht nachvollziehbar | "Beschichtete Pfannen zerkratzen leicht." | ernst nehmen, mit einer Methode der Einwandbehandlung antworten |
| **Vorurteil** | pauschal, ohne eigene Erfahrung, oft von anderen übernommen | "Ich habe gehört, die Fernbedienung macht immer Probleme." | nicht mit Argumenten dagegen, höchstens kurz drauf eingehen oder übergehen |
| **unsachlich** | hat nichts mit der Sache zu tun, Beleidigung, Totschlagargument | "Ist das ein Saftladen hier?" | ignorieren oder klar feststellen, nicht streiten, freundlich eine Frage zum Bedarf stellen |
| **Vorwand** | Ausrede, der echte Grund bleibt verdeckt | "Da muss ich erst meine Frau fragen." | nicht darauf eingehen; im Zweifel fragen, welchen Punkt der Kunde noch überdenken will |

- Aus Kundensicht ist **jeder Einwand berechtigt**. Fachlich recht hat er damit nicht automatisch.
- **Der Ton macht viel aus:** "Müssen Sie immer umräumen?" kann sachlich oder angreifend sein.
- "Ich will es mir überlegen" ist der typische **Vorwand**.
- "Wie bitte? Was kostet das?" ist erst mal **berechtigt**, Preisgrenzen sind individuell.
"""

mc(EIN, "„Hallo, bedient hier auch jemand?“ Worauf bezieht sich dieser Einwand?",
   "Auf das Geschäft", ["Auf den Verkäufer", "Auf die Ware", "Auf den Preis"],
   "Es geht um Personaleinsatz und Service, also das Geschäft.")
mc(EIN, "„Sie sehen so jung aus, sind Sie nur Praktikant?“ Worauf bezieht sich dieser Einwand?",
   "Auf den Verkäufer", ["Auf das Geschäft", "Auf die Ware", "Auf den Preis"],
   "Alter, Auftreten und Qualifikation gehören zum Bezugspunkt Verkäufer.")
mc(EIN, "„Schwitze ich in diesen Lederschuhen nicht?“ Worauf bezieht sich dieser Einwand?",
   "Auf die Ware", ["Auf den Verkäufer", "Auf das Geschäft", "Auf den Preis"],
   "Material und Funktion, also Ware.")
mc(EIN, "„So günstig? Da ist doch bestimmt ein Haken dran.“ Worauf bezieht sich der Einwand?",
   ["Auf den Preis", "Auf die Ware"], ["Auf den Verkäufer", "Auf das Geschäft"],
   "Der Preis ist dem Kunden zu niedrig, und daraus folgt ein Zweifel an der Qualität. Ein Satz, zwei Einwände.", multi=True)
mc(EIN, "„Beschichtete Pfannen zerkratzen doch leicht.“ Welche Art von Einwand ist das?",
   "berechtigt", ["Vorurteil", "unsachlich", "Vorwand"],
   "Objektiv richtig, also berechtigt. Darauf antwortest du mit einer Methode der Einwandbehandlung.")
mc(EIN, "„Ich habe gehört, dass die Fernbedienung immer wieder Probleme macht.“ Welche Art?",
   "Vorurteil", ["berechtigt", "unsachlich", "Vorwand"],
   "Pauschal und nur vom Hörensagen, ohne eigene Erfahrung: Vorurteil.")
mc(EIN, "„Da muss ich erst noch meine Frau fragen.“ Welche Art?",
   "Vorwand", ["Vorurteil", "unsachlich", "berechtigt"],
   "Typische Ausrede, der eigentliche Grund bleibt verdeckt.")
mc(EIN, "„Ist das ein Saftladen hier?“ Welche Art?",
   "unsachlich", ["Vorurteil", "Vorwand", "berechtigt"],
   "Keine Sache, nur ein Angriff. Freundlich bleiben und nachfragen, was genau stört.")
mc(EIN, "„Kann man die Jeans bei 60 Grad waschen?“ Was ist das?",
   "Kein Einwand, nur eine Frage", ["Ein berechtigter Einwand zur Ware", "Ein Vorurteil gegen das Material", "Ein Vorwand, um zu gehen"],
   "Der Kunde fragt nur nach der Pflege, er richtet sich gegen nichts.")
mc(EIN, "„Bei Markenprodukten zahlt man doch nur den Namen mit.“ Welche Art?",
   "Vorurteil", ["Vorwand", "unsachlich", "kein Einwand"],
   "Pauschales Urteil über alle Markenprodukte, ohne Prüfung.")
mc(EIN, "Wie reagierst du auf ein Vorurteil?",
   "Höchstens kurz darauf eingehen oder es übergehen",
   ["Mit vielen Fakten ausführlich widerlegen", "Den Kunden freundlich, aber klar korrigieren", "Das Gespräch höflich, aber zügig beenden"],
   "Vorurteile sind schwer zu entkräften. Danach geht es meist sachlich weiter.")
mc(EIN, "Wie reagierst du auf einen unsachlichen Einwand?",
   "Freundlich bleiben und eine Frage zum Bedarf stellen",
   ["Den Kunden ruhig, aber deutlich auf seinen Ton hinweisen", "Ihm mit der Ja-und-Methode Recht geben", "Erklären, warum seine Aussage falsch ist"],
   "Ignorieren oder klar feststellen, nicht korrigieren, nicht streiten, dann positiv weitermachen.")
mc(EIN, "Was ist ein Vorwand?",
   "Eine Ausrede, die den echten Grund verdeckt",
   ["Ein pauschales Urteil, von anderen übernommen", "Ein Angriff, der nichts mit der Sache zu tun hat", "Ein objektiv richtiger Hinweis zur Ware"],
   "Vorwände sind unechte Einwände.")
mc(EIN, "Du bist unsicher, ob „Ich will es mir noch überlegen“ ein Vorwand ist. Was tust du?",
   "Nachfragen, welchen Punkt der Kunde überdenken will",
   ["Sofort einen Rabatt anbieten, um ihn zu halten", "Alle Vorteile des Produkts noch mal aufzählen", "Einfach weiterreden, als wäre nichts gewesen"],
   "Kann oder will er keinen Punkt nennen, hat er vermutlich kein Interesse.")
mc(EIN, "Warum gehst du auf einen Vorwand nicht weiter ein?",
   "Sonst glaubt der Kunde, er muss ihn verteidigen",
   ["Weil Vorwände rechtlich keine Bedeutung haben", "Weil der Kunde sonst sofort den Laden verlässt", "Weil man Vorwände immer schriftlich klärt"],
   "Wer seinen Vorwand verteidigen muss, hält erst recht daran fest.")

card(EIN, "Die vier Bezugspunkte von Einwänden", "Geschäft, Verkäufer, Ware, Preis")
card(EIN, "Die vier Arten von Einwänden", "berechtigt, Vorurteil, unsachlich, Vorwand (dazu: kein Einwand, z. B. eine Frage)")
card(EIN, "Vorurteil: erkennen und reagieren", "Pauschal, ohne eigene Erfahrung, oft von Dritten. Nicht mit Argumenten dagegen, höchstens kurz eingehen oder übergehen.")
card(EIN, "Unsachlich: erkennen und reagieren", "Kein Bezug zur Sache, Beleidigung. Ignorieren oder feststellen, nicht streiten, freundlich eine Bedarfsfrage stellen.")
card(EIN, "Vorwand: erkennen und reagieren", "Ausrede, echter Grund verdeckt. Nicht darauf eingehen, im Zweifel nach dem konkreten Punkt fragen.")
card(EIN, "Berechtigt: erkennen und reagieren", "Objektiv oder aus Kundensicht nachvollziehbar. Ernst nehmen und mit einer Methode der Einwandbehandlung antworten.")

o(EIN, "Nenne die vier Bezugspunkte von Einwänden und gib zu jedem ein kurzes Beispiel.",
  ["geschäft|geschaeft|laden|shop", "verkäufer|verkaufer|berater", "ware|produkt", "preis"],
  "Geschäft: \"Bedient hier auch jemand?\" Verkäufer: \"Sie sind doch nur Praktikant.\" Ware: \"Schwitze ich in den Schuhen nicht?\" Preis: \"249 € sind ein stolzer Preis.\"")
o(EIN, "Nenne die vier Arten von Einwänden und wie du jeweils reagierst.",
  ["berechtigt", "vorurteil", "unsachlich", "vorwand"],
  "Berechtigt: ernst nehmen, mit einer Methode antworten. Vorurteil: höchstens kurz eingehen oder übergehen. Unsachlich: ignorieren oder feststellen, nicht streiten, Bedarfsfrage stellen. Vorwand: nicht darauf eingehen, im Zweifel nach dem konkreten Punkt fragen.")
o(EIN, "„Kann Ihr Chef nicht mehr Personal einstellen? Ich warte seit 20 Minuten!“ Worauf bezieht sich der Einwand, welche Art ist es, und was antwortest du?",
  ["geschäft|geschaeft", "berechtigt", "danke|entschuldig|verstehe|verständlich", "jetzt|sofort|gleich|gerne"],
  "Geschäft, berechtigt (die Wartezeit stimmt), nur der Ton ist unsachlich. \"Danke für Ihre Geduld. Jetzt bin ich ganz für Sie da. Wobei darf ich Ihnen helfen?\"")

# ================= Verhalten =================
LEARN[VER] = """## Die fünf Regeln (prüfungssicher)
1. **Aufmerksam und interessiert zuhören:** ausreden lassen, Blickkontakt halten, zeigen, dass du den Einwand ernst nimmst (z. B. nachfragen). Aus Kundensicht ist jeder Einwand berechtigt.
2. **Nicht direkt widersprechen:** Einwände beruhen auf persönlicher Sicht. Kein Streit über die Wahrheit, Widerspruch kommt schnell als persönlicher Angriff an.
3. **Ruhig bleiben und sachlich reagieren:** weder mit Worten noch mit Körpersprache zeigen, dass du den Einwand für falsch hältst. So wirkst du vertrauenswürdig.
4. **Kurz und knapp antworten:** sonst wirkt es, als würdest du den Einwand zerreden oder den Kunden mit Gewalt überzeugen wollen.
5. **Positiv auf jeden Einwand reagieren:** zur eigenen Ware stehen, nicht über Kunden, Lieferanten oder Mitbewerber schimpfen, Einwände nicht einfach wegschieben.

## So wählst du die passende Reaktion
1. Genau hinhören und klären, worum es dem Kunden geht
2. Einwand einordnen: berechtigt, Vorurteil, unsachlich oder Vorwand
3. Passende Methode wählen und konkret antworten

## Merken
Diese Regeln bringen in der Prüfung fast immer Punkte, egal ob nach Einwänden, der Kontaktphase oder der Argumentation gefragt wird. Auch bei schwierigen Gesprächspartnern: Ruhe bewahren, nicht auf das Verhalten einsteigen, ausreden lassen, Anliegen ernst nehmen.
"""

mc(VER, "Welche Regeln gelten für dein Verhalten bei Einwänden?",
   ["Aufmerksam zuhören und ausreden lassen", "Ruhig bleiben und sachlich reagieren", "Kurz und knapp antworten"],
   ["Direkt widersprechen, wenn er falsch liegt", "Ausführlich argumentieren, bis er überzeugt ist"],
   "Dazu kommen: nicht widersprechen und positiv reagieren.", multi=True)
mc(VER, "Warum solltest du einem Kunden nicht direkt widersprechen?",
   "Er könnte es als persönlichen Angriff verstehen",
   ["Weil der Kunde rechtlich gesehen immer Recht hat", "Weil Widerspruch das Gespräch nur verlängert", "Weil man sonst den Preis senken muss"],
   "Einwände beruhen auf persönlicher Sicht, ein Streit über die Wahrheit bringt nichts.")
mc(VER, "Warum antwortest du auf einen Einwand kurz und knapp?",
   "Sonst wirkt es, als wolltest du ihn überreden",
   ["Weil Kunden lange Antworten meist nicht verstehen", "Damit du schneller zum Kassieren kommst", "Weil die Zeit pro Kunde fest vorgegeben ist"],
   "Lange Antworten zerreden den Einwand.")
mc(VER, "Aus Sicht des Kunden ist jeder Einwand …",
   "berechtigt", ["unsachlich", "ein Vorwand", "ein Vorurteil"],
   "Deshalb nimmst du jeden Einwand erst mal ernst.")
mc(VER, "Ein Einwand zeigt vor allem, dass …",
   "der Kunde noch Klärungsbedarf hat",
   ["der Kunde auf keinen Fall kaufen will", "der Verkäufer einen Fehler gemacht hat", "der Preis eindeutig zu hoch angesetzt ist"],
   "Einwände sind eine Chance, offene Fragen zu klären.")
mc(VER, "Was heißt „positiv auf jeden Einwand reagieren“?",
   "Zur eigenen Ware stehen und nichts schlechtreden",
   ["Dem Kunden bei allem sofort zustimmen", "Jeden Einwand mit einem Rabatt beantworten", "Einwände möglichst schnell und elegant überspielen"],
   "Auch Mitbewerber und Lieferanten nicht vor dem Kunden kritisieren.")
mc(VER, "Der Kunde runzelt die Stirn, sagt aber nichts. Was machst du?",
   "Mit einer offenen Frage seine Bedenken erfragen",
   ["Einfach weiter die Vorteile aufzählen", "Ihn fragen, ob er überhaupt kaufen will", "Abwarten, bis er ganz von selbst etwas dazu sagt"],
   "Nonverbale Signale können Einwände sein. Die Fragemethode holt sie raus.")

card(VER, "Fünf Regeln bei Einwänden", "1. zuhören, ausreden lassen 2. nicht widersprechen 3. ruhig und sachlich bleiben 4. kurz und knapp antworten 5. positiv reagieren")
card(VER, "Drei Schritte zur passenden Reaktion", "Hinhören und klären, worum es geht. Einwand einordnen. Methode wählen und konkret antworten.")
o(VER, "Wie solltest du dich bei Kundeneinwänden verhalten? Nenne fünf Regeln.",
  ["zuhören|zuhoren|ausreden", "widersprech|widerspruch", "ruhig|sachlich", "kurz|knapp", "positiv"],
  "Aufmerksam zuhören und ausreden lassen. Nicht direkt widersprechen. Ruhig bleiben und sachlich reagieren. Kurz und knapp antworten. Positiv auf jeden Einwand reagieren und zur Ware stehen.")
STRUCT.append({"topic": VER, "title": "Reaktion auf einen Einwand", "items": [
    "Genau hinhören und klären, worum es geht", "Einwand einordnen (Bezug und Art)", "Passende Methode wählen", "Konkret und kurz antworten"]})

# ================= Methoden =================
LEARN[MET] = """## Die vier Methoden
| Methode | So geht's | Beispiel |
|---|---|---|
| **Ja-und** | Einwand erst anerkennen, dann mit "und", "deshalb", "dafür", "außerdem" einen neuen Aspekt bringen | "Die Platte ist aber teuer!" "Sie haben Recht, auf den ersten Blick ist das viel Geld. Dafür bekommen Sie eine Platte, die schlagfest und wetterbeständig ist." |
| **Bumerang** | Der Einwand wird selbst zum Argument: Nachteil wird Vorteil | "Die Platte ist ja aus Leichtmetall!" "Gerade deshalb ist sie leichter als Holz und verzieht sich nicht, auch nicht bei Regen." |
| **Frage** | Mit einer offenen Frage den Einwand konkret machen | "Ich glaube, das ist nicht das Richtige für mich." "Sie haben offensichtlich noch Bedenken. In welcher Hinsicht entspricht es noch nicht Ihren Erwartungen?" |
| **Vergleich** | Andere Produkte, Modelle oder Anbieter danebenstellen, Unterschiede an wichtigen Eigenschaften nennen | "Vielleicht reicht auch eine Holzplatte." "Im Vergleich zu Holz verzieht sich die Aluplatte nicht und darf draußen im Regen stehen." |

## Wann welche Methode?
- **Ja-und:** bei berechtigten Einwänden, vor allem beim **Preis**. "Zu teuer" wird immer erst als berechtigt behandelt.
- **Bumerang:** wenn der Nachteil von der anderen Seite ein Vorteil ist. Bleibt beim **selben Produkt**.
- **Frage:** wenn der Einwand unklar ist oder der Kunde nur nonverbal zögert. Vorteile: zeigt Interesse, bringt Informationen, der Kunde denkt genauer nach, du gewinnst Zeit.
- **Vergleich:** sobald ein **anderes Produkt, Modell oder ein anderer Preis** ins Spiel kommt.
- **Ignorieren oder feststellen:** bei unsachlichen Einwänden.

## Abgrenzung
- **Bumerang oder Vergleich?** Bumerang bleibt beim selben Produkt, Vergleich zieht etwas anderes heran.
- Methoden lassen sich kombinieren, die Grenzen verschwimmen. Wichtig ist, dass du begründen kannst, warum du welche nimmst.
- Keine negativen Wörter in der Antwort ("aber", "billig", "nicht schlecht").

## Beispiele
- **Kopfhörer sehen billig aus:** Frage ("Was genau wirkt auf Sie billig?"), Vergleich mit anderen Modellen, Bumerang über Bewertungen zum Tragekomfort.
- **Kabellose Kopfhörer gehen schnell verloren:** Frage, ob kabelgebundene gewünscht sind, oder Vergleich mit kabelgebundenen.
- **Limitierter Sneaker, Farbe gefällt nicht:** Bumerang: "Gerade das macht ihn zum Unikat, er kann sogar im Wert steigen."
- **Board zu schwer:** Frage ("Was schätzen Sie, wie viel es wiegt?") oder Ja-und mit dem Rollkoffer.
- **Der Anzug ist sehr teuer:** Ja-und. **Dieser Computer ist etwas laut:** Ja-und oder Bumerang über die Kühlung.
"""

mc(MET, "„Sie haben Recht, auf den ersten Blick ist das viel Geld. Dafür bekommen Sie eine wetterfeste Platte.“ Welche Methode?",
   "Ja-und-Methode", ["Bumerang-Methode", "Fragemethode", "Vergleichsmethode"],
   "Erst Recht geben, dann mit „dafür“ einen neuen Aspekt bringen.")
mc(MET, "„Gerade weil sie aus Leichtmetall ist, verzieht sie sich nicht, auch nicht bei Regen.“ Welche Methode?",
   "Bumerang-Methode", ["Ja-und-Methode", "Fragemethode", "Vergleichsmethode"],
   "Der Einwand (Leichtmetall) wird selbst zum Argument.")
mc(MET, "„Sie haben noch Bedenken. In welcher Hinsicht entspricht das Gerät nicht Ihren Erwartungen?“ Welche Methode?",
   "Fragemethode", ["Ja-und-Methode", "Bumerang-Methode", "Vergleichsmethode"],
   "Eine offene Frage macht den Einwand konkret.")
mc(MET, "„Im Vergleich zur Holzplatte verzieht sich die Aluplatte nicht und darf im Regen stehen.“ Welche Methode?",
   "Vergleichsmethode", ["Ja-und-Methode", "Bumerang-Methode", "Fragemethode"],
   "Zwei Produkte werden gegenübergestellt.")
mc(MET, "Ein Kunde sagt: „Das ist mir zu teuer.“ Welche Methode passt am besten?",
   "Ja-und-Methode", ["Bumerang-Methode", "Ignorieren oder feststellen", "Fragemethode"],
   "Der Preiseinwand wird erst als berechtigt anerkannt, dann kommt die Leistung dazu.")
mc(MET, "Woran unterscheidest du die Bumerang- von der Vergleichsmethode?",
   "Bumerang bleibt beim Produkt, Vergleich holt ein anderes dazu",
   ["Bumerang nur beim Preis, Vergleich nur bei der Ware", "Bumerang ist schriftlich, Vergleich ist mündlich", "Bumerang stellt Fragen, Vergleich gibt Antworten"],
   "Sobald ein anderes Produkt oder ein anderer Preis vorkommt, ist es ein Vergleich.")
mc(MET, "Welche Wörter leiten bei der Ja-und-Methode das neue Argument ein?",
   "und, deshalb, dafür, außerdem",
   ["aber, jedoch, trotzdem, allerdings", "leider, eventuell, vielleicht, eher", "nur, lediglich, gerade mal, bloß"],
   "„Aber“ öffnet die Kehrseite und macht die Zustimmung wieder kaputt.")
mc(MET, "Welche Vorteile hat die Fragemethode?",
   ["Der Berater bekommt Informationen", "Der Berater gewinnt Zeit", "Der Kunde denkt genauer über den Einwand nach"],
   ["Der Kunde muss seinen Einwand verteidigen", "Der Preis wirkt dadurch kleiner"],
   "Dazu zeigt sie Interesse am Einwand.", multi=True)
mc(MET, "„Die Kopfhörer sehen billig aus.“ Welche Antwort ist eine Bumerang-Antwort?",
   "Das schlichte Design ist gewollt, dadurch sind sie besonders leicht.",
   ["Verglichen mit Modell X ist das Material deutlich hochwertiger.", "Was genau wirkt für Sie an den Kopfhörern billig?", "Stimmt, die Optik ist schlicht, und der Klang ist dafür top."],
   "Der vermeintliche Nachteil (schlicht) wird zum Vorteil (leicht). Die anderen sind Vergleich, Frage und Ja-und.")
mc(MET, "„Das Board ist mir zu schwer.“ Welche Antwort nutzt die Fragemethode?",
   "Was schätzen Sie, wie viel das Board wiegt?",
   ["Gerade das Gewicht macht es auf dem Wasser stabil.", "Unser leichteres Modell wiegt zwei Kilo weniger.", "Ja, und dafür gibt es einen Koffer mit Rollen."],
   "Die Frage holt den Kunden ab und klärt, ob das Gewicht wirklich ein Problem ist.")
mc(MET, "Der Kunde zögert nur nonverbal, sagt aber nichts. Welche Methode eignet sich?",
   "Fragemethode", ["Bumerang-Methode", "Vergleichsmethode", "Ignorieren oder feststellen"],
   "Mit Fragen forderst du ihn auf, seine Bedenken offen zu sagen.")
mc(MET, "„Vielleicht reicht mir auch das günstigere Vorjahresmodell.“ Welche Methode liegt nahe?",
   "Vergleichsmethode", ["Bumerang-Methode", "Ja-und-Methode", "Ignorieren oder feststellen"],
   "Der Kunde bringt selbst ein anderes Modell ins Spiel, also vergleichen.")

card(MET, "Ja-und-Methode", "Einwand anerkennen, dann mit und/deshalb/dafür/außerdem neuen Aspekt bringen. Vor allem bei berechtigten Einwänden und beim Preis.")
card(MET, "Bumerang-Methode", "Der Einwand wird selbst zum Argument, Nachteil wird Vorteil. Bleibt beim selben Produkt.")
card(MET, "Fragemethode", "Offene Frage macht den Einwand konkret. Vorteile: Interesse zeigen, Infos bekommen, Kunde denkt nach, Zeit gewinnen.")
card(MET, "Vergleichsmethode", "Andere Produkte oder Anbieter gegenüberstellen, Unterschiede an wichtigen Eigenschaften nennen, Vorteile erklären.")
card(MET, "Bumerang oder Vergleich?", "Bumerang: selbes Produkt. Vergleich: ein anderes Produkt, Modell oder ein anderer Preis kommt dazu.")

o(MET, "Kunde: „Der Anzug ist aber schon sehr teuer!“ Antworte in wörtlicher Rede mit der Ja-und-Methode.",
  ["recht|stimmt|verstehe|verstandlich|nachvollziehbar", "und|dafur|deshalb|außerdem|ausserdem", "qualität|qualitat|stoff|material|verarbeitung|lange|jahre"],
  "\"Sie haben Recht, das ist eine Menge Geld. Dafür bekommen Sie einen Anzug aus reiner Schurwolle, der sauber verarbeitet ist und Sie viele Jahre begleitet.\"")
o(MET, "Kunde: „Dieser Computer ist etwas laut!“ Antworte in wörtlicher Rede mit der Bumerang-Methode.",
  ["gerade|deshalb|dadurch", "lufter|lüfter|kuhl|kühl|kühlung|kuhlung", "leistung|lange|hält|halt|schnell"],
  "\"Gerade weil der Lüfter kräftig arbeitet, bleibt der Rechner auch bei voller Leistung kühl. Das schont die Bauteile und er hält länger.\"")
o(MET, "Kunde: „Ich glaube, das Gerät ist nicht sehr langlebig.“ Antworte in wörtlicher Rede mit der Fragemethode.",
  ["?", "wie kommen sie|woran|was genau|wodurch|welche erfahrung"],
  "\"Wie kommen Sie darauf? Haben Sie mit einem ähnlichen Gerät schlechte Erfahrungen gemacht?\"")
o(MET, "Kunde: „Vielleicht würde mir eine Tischtennisplatte aus Holz genügen.“ Antworte in wörtlicher Rede mit der Vergleichsmethode.",
  ["vergleich|gegenuber|gegenüber|im unterschied|anders als", "holz", "verzieht|regen|wetter|draußen|draussen|schlagfest"],
  "\"Wenn Sie Holz und Aluminium vergleichen, hat die Aluplatte den Vorteil, dass sie sich nicht verzieht, draußen im Regen stehen kann und schlagfest ist.\"")
o(MET, "Kunde: „Was wird meine Frau dazu sagen!“ Welche Art von Einwand ist das, und wie reagierst du? Antworte in wörtlicher Rede.",
  ["vorwand", "?", "welche|was genau|bedenken|punkt"],
  "Wahrscheinlich ein Vorwand. Nicht darauf eingehen, sondern freundlich nachfragen: \"Gibt es einen Punkt, bei dem Sie noch unsicher sind? Den klären wir gern jetzt.\"")

# ================= Schriftlich =================
LEARN[SCH] = """## Erst analysieren (Vier-Ohren-Modell)
Fall: Lieferung drei Tage zu spät, Verpackung beschädigt, Kaffeevollautomat läuft, erfüllt aber nicht ganz die Erwartungen. Der Kunde schreibt: "Das war insgesamt keine gute Erfahrung. Ich werde wohl künftig woanders bestellen."

| Ebene | Was drinsteckt |
|---|---|
| **Kritik (Sache)** | Im Wortlaut nur "keine gute Erfahrung", also nichts Konkretes. Aus dem Fall: zu spät, Verpackung beschädigt, Erwartungen nicht erfüllt |
| **Gefühle** | Enttäuschung, Sorge um die Qualität |
| **Erwartung** | Befürchtet, dass Service und Lieferung wieder schlecht sind |
| **Zuerst klären** | Versanddienstleister, warum zu spät, wo der Schaden entstand, ob die Produktbeschreibung falsche Erwartungen weckt |
| **Ziel** | Ernst nehmen, Vertrauen zurückgewinnen, zeigen, dass Abläufe geprüft wurden |

## Aufbau der Antwort
1. **Einstieg positiv:** "Vielen Dank für Ihr Feedback." Nicht "Schade, dass ..."
2. **Inhalt:** Fehler anerkennen, ohne Ausrede: "Es gehört zu unserem Standard, pünktlich und unbeschädigt zu liefern. In Ihrem Fall ist uns das leider nicht gelungen." Dann die Lösung.
3. **Schluss positiv:** "Wir freuen uns, Sie als Kunden zu behalten und Sie beim nächsten Mal von unserem Service zu überzeugen."

## Worauf achten
- **Wir-Perspektive:** "dass **wir** Ihre Erwartungen nicht erfüllt haben", nicht "dass Sie andere Erwartungen hatten". Das klingt, als wären die Erwartungen falsch.
- **Keine Rechtfertigung:** "Wegen Black Friday war viel los" hilft dem Kunden nicht.
- **Nichts versprechen, was du nicht halten kannst:** nicht "Beschädigungen sind ab sofort ausgeschlossen".
- **Kein Gutschein in der öffentlichen Antwort.** Andere lernen sonst: Meckern bringt Rabatt. Den Gutschein persönlich schicken.
- **Rückfrage geht auch:** "Inwiefern hat die Maschine Ihre Erwartungen nicht erfüllt? Schreiben Sie uns gern."

## Beispielantwort
"Vielen Dank für Ihr Feedback. Es gehört zu unserem Standard, pünktlich und unbeschädigt zu liefern. In Ihrem Fall ist uns das leider nicht gelungen. Wir haben unsere Versandprozesse geprüft und dank Ihres Hinweises verbessert, auch die Verpackung des Kaffeevollautomaten haben wir angepasst. Wir freuen uns, Sie als Kunden zu behalten und Sie beim nächsten Mal von unserem Service zu überzeugen."
"""

mc(SCH, "Wie beginnst du die Antwort auf eine schlechte Rezension?",
   "Vielen Dank für Ihr Feedback.",
   ["Schade, dass Sie unzufrieden sind.", "Leider ist uns da etwas passiert.", "Bezugnehmend auf Ihre Bewertung:"],
   "Positiv einsteigen. „Schade“ und „leider“ setzen gleich den Fokus aufs Problem.")
mc(SCH, "Welche Formulierung passt am besten?",
   "Es tut uns leid, dass wir Ihre Erwartungen nicht erfüllt haben.",
   ["Es tut uns leid, dass Sie andere Erwartungen hatten.", "Schade, dass Ihnen unser Service diesmal leider nicht gefallen hat.", "Wir bedauern, dass Sie sich beschweren mussten."],
   "Wir-Perspektive: Das Unternehmen übernimmt Verantwortung. Die zweite Variante schiebt den Fehler auf den Kunden.")
mc(SCH, "Warum lässt du „Wegen Black Friday war bei uns sehr viel los“ weg?",
   "Rechtfertigungen helfen dem Kunden nicht weiter",
   ["Weil Black Friday rechtlich nicht erwähnt werden darf", "Weil der Kunde das sowieso schon weiß", "Weil der Satz zu lang für eine Rezension ist"],
   "Besser den Fehler anerkennen und zeigen, was du jetzt anders machst.")
mc(SCH, "Welcher Satz verspricht zu viel?",
   "Beschädigungen beim Versand sind ab sofort ausgeschlossen.",
   ["Wir haben die Verpackung für dieses Gerät deutlich verstärkt.", "Wir haben unsere Versandabläufe gründlich geprüft.", "Ihr Hinweis hilft uns, besser zu werden."],
   "Ausschließen kannst du Transportschäden nie. Versprich nur, was du halten kannst.")
mc(SCH, "Warum gehört kein Gutschein in die öffentliche Antwort?",
   "Andere lernen sonst: Meckern bringt Rabatt",
   ["Weil Gutscheine in Rezensionen verboten sind", "Weil der Kunde ihn sonst nicht einlösen kann", "Weil das Unternehmen dann Steuern zahlen muss"],
   "Den Gutschein lieber persönlich schicken.")
mc(SCH, "In der Rezension steht wörtlich nur: „Das war insgesamt keine gute Erfahrung.“ Welche konkrete Kritik steht im Wortlaut?",
   "Keine, die Punkte kommen erst aus dem Fall",
   ["Die Lieferung kam drei Tage zu spät an", "Die Verpackung war stark beschädigt", "Die Maschine funktioniert überhaupt nicht"],
   "Nur bewerten, was wirklich dasteht. Die konkreten Punkte kennt man aus der Fallbeschreibung.")
mc(SCH, "Welches Gesprächsziel passt bei der Antwort auf die Rezension?",
   "Vertrauen zurückgewinnen und den Kunden halten",
   ["Den Kunden von seinem Irrtum überzeugen", "Die Schuld beim Paketdienst klarstellen", "Die Rezension bei der Plattform schnell löschen lassen"],
   "Ernst nehmen, Vertrauen zurückgewinnen, zeigen, dass Abläufe geprüft wurden.")
mc(SCH, "Welcher Schluss passt zur Antwort?",
   "Wir freuen uns, Sie beim nächsten Mal zu überzeugen.",
   ["Wir hoffen, dass so etwas nicht wieder passiert.", "Bei weiteren Problemen melden Sie sich bitte.", "Wir bitten nochmals vielmals um Entschuldigung."],
   "Positiv rausgehen. Die anderen erinnern wieder ans Problem.")
mc(SCH, "Was bleibt einem Kunden vermutlich länger in Erinnerung?",
   "Ein Shop, der bei Problemen zuverlässig hilft",
   ["Ein besonders niedriger Preis beim Kauf", "Ein schnell eingelöster Rabattcode", "Eine besonders schöne und hochwertige Verpackung"],
   "Wie ein Problem gelöst wurde, bindet stärker als ein günstiger Preis.")

card(SCH, "Aufbau einer Antwort auf eine Rezension", "Einstieg positiv (Danke für Ihr Feedback), Inhalt (Fehler anerkennen, keine Rechtfertigung, Lösung), Schluss positiv (wir freuen uns ...)")
card(SCH, "Vier Fallen bei der Antwort", "Schuld beim Kunden (\"Sie hatten andere Erwartungen\"), Rechtfertigung, unhaltbare Versprechen, öffentlicher Gutschein")
card(SCH, "Rezension analysieren", "Kritik (Sache), Gefühle, Erwartung, was zuerst klären, Gesprächsziel")
STRUCT.append({"topic": SCH, "title": "Antwort auf eine schlechte Rezension", "items": [
    "Für das Feedback danken", "Fehler anerkennen, ohne Rechtfertigung", "Lösung oder geprüfte Abläufe nennen", "Positiv abschließen"]})

o(SCH, "Ein Kunde schreibt: „Lieferung drei Tage zu spät, Verpackung beschädigt, das war keine gute Erfahrung. Ich bestelle wohl künftig woanders.“ Analysiere die Aussage: Kritik, Gefühle, Erwartung, Ziel deiner Antwort.",
  ["spat|spät|verspat|verspät|lieferung", "verpackung|beschadigt|beschädigt", "enttausch|enttäusch|unzufrieden|ärger|arger", "vertrauen|halten|zuruckgewinnen|zurückgewinnen"],
  "Kritik: Lieferung zu spät, Verpackung beschädigt. Gefühle: Enttäuschung, Sorge um die Qualität. Erwartung: Er befürchtet, dass es beim nächsten Mal wieder so läuft. Ziel: ihn ernst nehmen, Vertrauen zurückgewinnen und ihn als Kunden halten.")
o(SCH, "Schreibe zu dieser Rezension eine Antwort mit Einstieg, Inhalt und Schluss: „Lieferung drei Tage zu spät, Verpackung beschädigt, das war keine gute Erfahrung.“",
  ["danke|dank", "feedback|ruckmeldung|rückmeldung|hinweis", "nicht gelungen|nicht erfullt|nicht erfüllt|standard", "gepruft|geprüft|verbessert|angepasst|optimiert", "freuen"],
  "\"Vielen Dank für Ihr Feedback. Es gehört zu unserem Standard, pünktlich und unbeschädigt zu liefern. In Ihrem Fall ist uns das leider nicht gelungen. Wir haben unsere Versandabläufe geprüft und die Verpackung angepasst. Wir freuen uns, Sie als Kunden zu behalten und beim nächsten Mal zu überzeugen.\"")

# ================= Positive Sprache =================
LEARN[POS] = """## Worum es geht
Kein Schönreden: Die Sache bleibt gleich, nur der Blick geht auf das, **was geht**, statt auf das, was nicht geht. In der Prüfung gibt es Punkte für Antworten, die **positiv, wertschätzend und lösungsorientiert** sind.

## Die Kniffe
- **"aber" durch "und" ersetzen:** "aber" öffnet die Kehrseite.
- **Verneinungen vermeiden** (nicht, kein, un-): Bei "kein Problem" kommt zuerst "Problem" an.
- **Kein Konjunktiv** (hätte, könnte, würde): "Die Technik hat den Vorteil" statt "hätte".
- **Gegenwart statt Futur, mit Zeitangabe:** "Herr Meier meldet sich bis 14 Uhr" statt "wird sich melden".
- **"müssen" vermeiden:** klingt nach Pflicht. Besser "ich kümmere mich", "Bitte senden Sie ...".
- **Ich-Botschaft statt Vorwurf:** "Da habe ich mich missverständlich ausgedrückt" statt "Da haben Sie mich falsch verstanden".
- **"wir" und "gemeinsam"** schaffen Augenhöhe.
- **"Situation" oder "Sachverhalt"** statt "Problem".

## Vorher und besser
| Vorher | Besser |
|---|---|
| Wir haben samstags ab 16 Uhr geschlossen. | Wir sind samstags bis 16 Uhr für Sie da. |
| Dafür bin ich nicht zuständig. | Frau X aus der Buchhaltung hilft Ihnen direkt weiter. |
| Da müssen Sie warten. | Bitte warten Sie einen Moment. / Danke für Ihre Geduld. |
| Heute geht nichts mehr. | Morgen ab 8 Uhr helfe ich Ihnen gerne. |
| Das ist kompliziert zu bedienen. | Das Gerät hat viele Funktionen. Ich zeige Ihnen gern, wie es geht. |
| Das Gerät ist nicht schlecht. | Das Gerät ist gut und passt zu Ihren Bedürfnissen. |
| teuer / billig | exklusiv / preiswert |
| Leider fehlen noch diverse Unterlagen. | Bitte senden Sie uns noch X und Y, dann bearbeiten wir Ihren Auftrag schnell. |
| Zögern Sie nicht, uns zu kontaktieren. | Bei Fragen sind wir gerne für Sie da. |
"""

mc(POS, "Welche Formulierung ist positiv?",
   "Wir sind samstags bis 16 Uhr für Sie da.",
   ["Samstags haben wir ab 16 Uhr geschlossen.", "Nach 16 Uhr ist samstags leider zu.", "Samstags geht ab 16 Uhr nichts mehr."],
   "Sag, was geht, nicht was nicht geht.")
mc(POS, "Welches Wort ersetzt „aber“ oft?",
   "und", ["jedoch", "trotzdem", "allerdings"],
   "„Aber“ öffnet die Kehrseite, „und“ fügt etwas hinzu.")
mc(POS, "Warum vermeidest du den Konjunktiv (hätte, könnte, würde)?",
   "Er klingt unsicher und unverbindlich",
   ["Er ist grammatisch nicht ganz korrekt", "Er klingt zu förmlich und zu steif", "Er macht die Sätze unnötig kurz"],
   "„Die Technik hat den Vorteil“ klingt überzeugter als „hätte“.")
mc(POS, "Welcher Satz ist eine Ich-Botschaft statt eines Vorwurfs?",
   "Da habe ich mich missverständlich ausgedrückt.",
   ["Da haben Sie mich falsch verstanden.", "Das habe ich Ihnen doch schon gesagt.", "Das steht doch so auch ganz genau in der Anleitung."],
   "Vorwürfe lösen eine Rechtfertigungsspirale aus.")
mc(POS, "Warum ist „Kein Problem!“ ungünstig?",
   "Beim Hörer kommt zuerst das Wort Problem an",
   ["Weil es zu locker für Kunden klingt", "Weil es grammatisch falsch gebildet ist", "Weil es dem Kunden Schuld zuweist"],
   "Das Gehirn denkt in Bildern, nicht in Verneinungen. Besser: „Gerne!“")
mc(POS, "Welche Formulierung ist am verbindlichsten?",
   "Herr Meier meldet sich bis 14 Uhr bei Ihnen.",
   ["Herr Meier wird sich bei Ihnen melden.", "Herr Meier würde sich dann melden.", "Herr Meier müsste sich bald bei Ihnen melden."],
   "Gegenwart und eine Zeitangabe statt Futur oder Konjunktiv.")
mc(POS, "Wie formulierst du „teuer“ positiv?",
   "exklusiv", ["kostspielig", "überteuert", "nicht billig"],
   "„nicht billig“ ist eine Verneinung, „kostspielig“ bleibt negativ.")
mc(POS, "Im Brief fehlen Unterlagen. Was schreibst du?",
   "Bitte senden Sie uns X und Y, dann geht es schnell.",
   ["Leider fehlen in Ihrem Antrag diverse Unterlagen.", "Ohne X und Y können wir nichts bearbeiten.", "Sie haben vergessen, uns X und Y zu senden."],
   "Den Appell offen aussprechen, die Unterlagen konkret nennen und den Vorteil dazu.")

card(POS, "Positive Sprache: fünf Kniffe", "aber → und, Verneinungen vermeiden, kein Konjunktiv, Gegenwart mit Zeitangabe, Ich-Botschaft statt Vorwurf")
o(POS, "Formuliere positiv um: „Dafür bin ich nicht zuständig.“",
  ["hilft|weiter|kummert|kümmert", "kollege|kollegin|abteilung|frau|herr|team"],
  "\"Meine Kollegin aus dem Kundenservice hilft Ihnen direkt weiter, ich verbinde Sie gerne.\"")
o(POS, "Formuliere positiv um: „Wir werden Sie noch darüber informieren.“",
  ["bekommen|erhalten|informieren", "bis|morgen|freitag|heute|uhr"],
  "\"Sie bekommen bis Freitag Bescheid.\"")
o(POS, "Formuliere positiv um: „Heute geht nichts mehr, da müssen Sie morgen wiederkommen.“",
  ["morgen", "ab|um|uhr", "gerne|gern|helfe|kummere|kümmere"],
  "\"Morgen ab 8 Uhr helfe ich Ihnen gerne weiter.\"")

# ================= Preisnennung =================
LEARN[PRE] = """## Die vier Methoden
| Methode | So geht's | Beispiel (Laptop 1.200 €) |
|---|---|---|
| **Verkleinerung** | Preis auf einen Zeitraum oder eine Einheit runterrechnen | "Bei drei Jahren Nutzung sind das etwa 33 € im Monat." |
| **Zerlegung** | Preisbestandteile einzeln nennen, transparent | "Gerät 950 €, erweiterte Garantie 150 €, Software 100 €, zusammen 1.200 €." |
| **Verharmlosung** | Preis sprachlich klein machen ("nur", "lediglich", "schon für", "gerade mal") | "Für nur 1.200 € bekommen Sie einen leistungsstarken Laptop." |
| **Vergleich** | Preis einem früheren oder anderen Angebot gegenüberstellen | "Das Vorgängermodell kostete 1.400 €, dieses bekommen Sie für 1.200 €." |

## Worauf achten
- **Ziel:** einen anderen Blickwinkel geben, nicht verschleiern. Ethisch bleiben, niemandem etwas andrehen.
- **Verkleinerung:** Der Zeitraum muss zur Lebensdauer passen. Vorher richtig rechnen.
- **Verharmlosung:** riskant bei teuren Produkten, "nur 1.500 €" wirkt unglaubwürdig. Und: Du bewertest nicht für den Kunden, was "viel" ist.
- **Zerlegung:** nur Bestandteile, die selbst einen Preis haben (Tasche, Montage, Garantie). Vorinstallierte Apps sind eher ein Nutzenargument.
- **Vergleich:** geht auch nach oben ("Für 50 € mehr bekommen Sie doppelt so viel Speicher").
- **Passend zum Kunden:** Preisbewusst heißt Vergleich (Preisvorteil). Wem der Preis egal ist: Preis einfach nennen und auf die Leistung konzentrieren.
- **Kommt "zu teuer":** Dieselben Vorteile noch mal aufzählen bringt wenig. Ja-und-Methode, und beim Preis nach einer Lösung suchen.

## Rechnen
- Pro Monat: Preis ÷ (Jahre × 12)
- Pro Tag: Preis ÷ (Jahre × 365)
"""

mc(PRE, "„Bei vier Jahren Nutzung sind das nur 25 € im Monat.“ Welche Methode?",
   "Verkleinerung", ["Verharmlosung", "Zerlegung", "Vergleich"],
   "Der Preis wird auf den Monat runtergerechnet. Das „nur“ ist Beiwerk.")
mc(PRE, "„Im Preis sind neben dem Laptop auch Tasche und kabellose Maus enthalten.“ Welche Methode?",
   "Zerlegung", ["Verkleinerung", "Verharmlosung", "Vergleich"],
   "Die Bestandteile werden einzeln genannt, auch ohne Einzelpreise.")
mc(PRE, "„Schon für 1.200 € können Sie diesen Laptop erwerben.“ Welche Methode?",
   "Verharmlosung", ["Verkleinerung", "Zerlegung", "Vergleich"],
   "„Schon für“ lässt den Preis kleiner wirken.")
mc(PRE, "„Das Vorgängermodell kostete 199 €, das neue bekommen Sie für 179 €.“ Welche Methode?",
   "Vergleich", ["Verkleinerung", "Zerlegung", "Verharmlosung"],
   "Zwei Preise werden gegenübergestellt.")
mc(PRE, "Ein preisbewusster Kunde will einen Bürostuhl für 329 €. Welche Aussage überzeugt ihn am ehesten?",
   "Beim Mitbewerber kostet er 399 €, bei uns nur 329 €.",
   ["Bei fünf Jahren Nutzung sind das 18 Cent am Tag.", "Im Preis sind Rückenlehne und Lordosenstütze drin.", "Für lediglich 329 € wird Ihr Platz viel bequemer."],
   "Preisbewusst heißt: Er will sparen. Der Vergleich zeigt den Preisvorteil.")
mc(PRE, "Wann ist die Verharmlosung riskant?",
   "Bei teuren Produkten, wo „nur“ unglaubwürdig wirkt",
   ["Bei günstigen Produkten unter zwanzig Euro", "Wenn der Kunde schon ein Angebot vorliegen hat", "Wenn das Produkt viele Einzelteile enthält"],
   "„Nur 1.500 €“ nimmt dir kein Kunde ab.")
mc(PRE, "Was muss bei der Verkleinerung passen?",
   "Der Zeitraum muss zur Lebensdauer passen",
   ["Der Betrag muss immer unter einem Euro liegen", "Es muss immer auf den Tag gerechnet werden", "Der Kunde muss vorher selbst rechnen"],
   "Fünf Jahre bei einem Handy wirken unglaubwürdig.")
mc(PRE, "Einem Kunden ist der Preis egal, ihm zählt nur die Leistung. Wie nennst du den Preis?",
   "Einfach nennen und auf die Leistung schauen",
   ["Mit „nur“ und „lediglich“ kleinreden", "In möglichst viele Einzelteile zerlegen", "Auf den Tag genau herunterrechnen"],
   "Er entscheidet nach Leistung, nicht nach Preis.")
mc(PRE, "Was ist das Ziel der Preisnennung?",
   "Einen anderen Blickwinkel auf den Preis geben",
   ["Den echten Preis geschickt verschleiern", "Den Kunden zu einem schnellen Kauf drängen", "Teure Zusatzleistungen unterschieben"],
   "Ethisch bleiben, niemandem etwas andrehen, was er sich nicht leisten kann.")
mc(PRE, "Welche Aussage ist eine echte Zerlegung?",
   "Gerät 549 €, Wasserfilter 35 €, Pflegepaket 65 €",
   ["Mit vorinstallierten Apps für alle Streamingdienste", "Bei fünf Jahren rund 36 Cent am Tag", "Das Vorgängermodell kostete noch 699 €"],
   "Zerlegung heißt Bestandteile, die einen eigenen Preis haben.")
mc(PRE, "Der Kunde sagt nach der Preisnennung: „Das ist mir zu teuer.“ Was bringt am wenigsten?",
   "Dieselben Vorteile noch mal aufzählen",
   ["Den Einwand mit Ja-und aufnehmen", "Nachfragen, welcher Rahmen passt", "Ein passendes günstigeres Modell zeigen"],
   "Den Nutzen fand er ja gut, sein Problem ist der Preis.")
mc(PRE, "„Die Schuhe kosten zwar 139 €, aber das ist doch wirklich nicht viel.“ Was ist das Problem?",
   "Der Verkäufer bewertet für den Kunden, was viel ist",
   ["Der Preis wird gar nicht richtig genannt", "Es wird kein einziges Produktmerkmal genannt", "Der Verkäufer rechnet den Preis falsch herunter"],
   "Das wirkt übergriffig. Für den Kunden können 139 € viel sein. Dazu kommt das negative „aber“.")

# Rechenaufgaben, Werte hier gerechnet
for name, preis, jahre, einheit in [("Saugroboter", 399, 5, "Tag"), ("Bürostuhl", 329, 10, "Tag"),
                                     ("Laptop", 1200, 3, "Monat"), ("Smart-TV", 799, 3, "Monat"),
                                     ("Smartwatch", 179, 3, "Monat")]:
    teiler = jahre * (365 if einheit == "Tag" else 12)
    wert = D(preis) / teiler
    if wert < 1:
        cent = int(r(wert * 100, "1"))
        right = f"rund {cent} Cent"
        wrong = [f"rund {c} Cent" for c in (cent * 3 + 4, max(1, cent // 3), cent + 40)]
    else:
        e = int(r(wert, "1"))
        right = f"rund {e} €"
        wrong = [f"rund {w} €" for w in (e * 2 + 3, max(1, e // 3), e + 15)]
    assert right not in wrong and len(set(wrong)) == 3, (name, right, wrong)
    mc(PRE, f"{name} für {de(preis, 0)} €, {jahre} Jahre genutzt. Wie viel ist das pro {einheit}?",
       right, wrong, f"{de(preis, 0)} € ÷ {teiler} = {de(wert, 4 if wert < 1 else 2)} €, also {right}.")

card(PRE, "Die vier Methoden der Preisnennung", "Verkleinerung (runterrechnen), Zerlegung (Bestandteile), Verharmlosung (nur, lediglich), Vergleich (anderes Angebot)")
card(PRE, "Preisbewusster Kunde", "Vergleich, weil er den Preisvorteil sehen will")
card(PRE, "Grenzen der Methoden", "Verharmlosung: unglaubwürdig bei teuren Produkten. Verkleinerung: Zeitraum muss zur Lebensdauer passen. Zerlegung: nur Teile mit eigenem Preis.")
o(PRE, "Nenne die vier Methoden der Preisnennung und erkläre jede in einem Satz.",
  ["verkleinerung", "zerlegung", "verharmlosung", "vergleich"],
  "Verkleinerung: Preis auf einen Zeitraum runterrechnen. Zerlegung: Bestandteile einzeln nennen. Verharmlosung: Preis sprachlich klein machen (nur, lediglich). Vergleich: Preis einem anderen oder früheren Angebot gegenüberstellen.")
o(PRE, "Ein Verkäufer sagt: „Die Schuhe kosten zwar 139 €, aber das ist doch wirklich nicht viel. Andere Modelle kosten schließlich auch deutlich mehr.“ a) Welche zwei Methoden nutzt er? b) Was ist daran aus Kundensicht problematisch? c) Formuliere eine bessere Antwort.",
  ["verharmlos", "vergleich", "bewertet|ubergriffig|übergriffig|suggestiv|von oben|bevormund", "jahre|monat|nutzung|wasserdicht|atmungsaktiv|rutschfest"],
  "a) Verharmlosung und Vergleich. b) Er bewertet für den Kunden, was viel ist. Das wirkt übergriffig, \"schließlich auch\" klingt nach \"stell dich nicht so an\", und \"aber\" macht es negativ. c) \"Die Schuhe sind wasserdicht, atmungsaktiv und rutschfest. Bei drei Jahren Nutzung sind das knapp 4 € im Monat.\"")

# ================= Kundenbindung =================
LEARN[BIN] = """## Was Kundenbindung ist
Alle Maßnahmen und Erfahrungen, durch die Kunden einem Unternehmen **verbunden bleiben, wieder kaufen und es weiterempfehlen**.

| Aspekt | Für einen Online-Shop |
|---|---|
| **Wiederkauf** | Der Kunde bestellt erneut |
| **Vertrauen** | Er verlässt sich auf Lieferung, Qualität, Service |
| **Weiterempfehlung** | Er erzählt anderen davon. Erkennen: "Wie sind Sie auf uns aufmerksam geworden?" |
| **Langfristige Beziehung** | Er bleibt, auch wenn mal etwas schiefgeht |

**Zufrieden ist nicht gleich treu.** Zufrieden heißt nur, diesmal hat alles gepasst. Beim nächsten günstigeren Angebot kann er trotzdem wechseln.

## Die vier Bereiche
| Bereich | Beispiele |
|---|---|
| **Servicequalität** | erreichbarer Kundenservice, schnelle und hilfreiche Lösung bei Problemen, Anleitung nach dem Kauf |
| **Kundenerlebnis** | übersichtlicher Shop, einfacher Bestellprozess, verlässliche Lieferung, Shop merkt sich die Lieferadresse |
| **Kundenprogramme** | Treuepunkte, Vorteile für Stammkunden, exklusive Angebote, VIP-Stufen |
| **Kommunikation & Personalisierung** | relevante Newsletter nach Interessen, passende Produktempfehlungen, persönlicher Geburtstagsvorteil, Infos nach dem Kauf |

Die Zuordnung ist nicht immer eindeutig. Naheliegende Antwort nehmen und kurz begründen.

## Maßnahmen nach einer Beschwerde
- Sehr guter Kundenservice, das stärkste Mittel
- Gutschein mit gutem Timing, nicht mehrere Rabatte auf einmal, und nicht öffentlich
- Express-Versand beim nächsten Mal, Probemitgliedschaft oder VIP-Status
- Personalisierte Mails (Geburtstag, Kundenjubiläum), Treuepunkte, Kunden-Events, Zufriedenheitsumfragen

## Realitätscheck
- Umsetzbar für den Shop? Hilfreich und nicht aufdringlich? Echter Kundennutzen?
- **Datenschutz:** Newsletter und personalisierte Werbung nur mit **Einwilligung**
- **Wirkt es?** An der **Wiederkaufrate** und am Feedback messen
"""

mc(BIN, "Ein Kunde bekommt nach einer Reklamation schnell eine verständliche Lösung. Welcher Bereich?",
   "Servicequalität", ["Kundenerlebnis", "Kundenprogramme", "Kommunikation & Personalisierung"],
   "Schnelle, hilfreiche Problemlösung ist Service.")
mc(BIN, "Der Shop merkt sich die bevorzugte Lieferadresse. Welcher Bereich?",
   "Kundenerlebnis", ["Servicequalität", "Kundenprogramme", "Kommunikation & Personalisierung"],
   "Einkaufen wird bequemer. Ein Hauch Personalisierung ist auch dabei.")
mc(BIN, "Stammkunden sammeln Punkte und bekommen exklusive Angebote. Welcher Bereich?",
   "Kundenprogramme", ["Servicequalität", "Kundenerlebnis", "Kommunikation & Personalisierung"],
   "Punkte und Stammkundenvorteile sind Kundenprogramme.")
mc(BIN, "Welche Maßnahmen gehören zu Kommunikation & Personalisierung?",
   ["Newsletter nach den Interessen des Kunden", "Persönlicher Vorteil zum Geburtstag"],
   ["Schnelle Lösung nach einer Reklamation", "Treuepunkte für jede Bestellung", "Shop merkt sich die Lieferadresse"],
   "Zugeschnitten auf die Person. Die anderen sind Servicequalität, Kundenprogramme und Kundenerlebnis.", multi=True)
mc(BIN, "Übersichtlicher Shop, einfacher Bestellprozess, verlässliche Lieferung. Welcher Bereich?",
   "Kundenerlebnis", ["Servicequalität", "Kundenprogramme", "Kommunikation & Personalisierung"],
   "Alles, was den Einkauf selbst angenehm macht.")
mc(BIN, "Was gehört zur Kundenbindung?",
   ["Wiederkauf", "Vertrauen", "Weiterempfehlung", "langfristige Beziehung"],
   ["einmaliger Kauf zum Tiefstpreis", "möglichst viele Werbe-Mails"],
   "Die vier Aspekte aus dem Merksatz.", multi=True)
mc(BIN, "„Ein zufriedener Kunde ist noch lange kein treuer Kunde.“ Was ist gemeint?",
   "Zufrieden heißt nur: Diesmal hat alles gepasst",
   ["Zufriedene Kunden beschweren sich am häufigsten", "Treue Kunden sind meistens eher unzufrieden", "Zufriedenheit lässt sich gar nicht messen"],
   "Treue braucht Vertrauen und eine Beziehung, sonst wechselt er beim nächsten Angebot.")
mc(BIN, "Woran misst ein Shop, ob seine Kundenbindung wirkt?",
   "An der Wiederkaufrate",
   ["An der Zahl der Erstbestellungen", "An der Zahl verschickter Werbe-Mails", "An der Anzahl der Produkte im Shop"],
   "Dazu Feedback und Weiterempfehlungen.")
mc(BIN, "Was musst du bei Newslettern und personalisierter Werbung beachten?",
   "Die Einwilligung des Kunden (Datenschutz)",
   ["Sie dürfen höchstens einmal im Monat kommen", "Sie müssen immer einen Rabatt enthalten", "Sie gehen nur an Kunden mit Kundenkonto"],
   "Werbliche Kommunikation braucht eine Einwilligung.")
mc(BIN, "Wie findest du heraus, ob ein Neukunde durch Weiterempfehlung kam?",
   "Fragen: „Wie sind Sie auf uns aufmerksam geworden?“",
   ["In der Bestellhistorie nach Rabattcodes suchen", "Seine Bewertungen auf anderen Seiten lesen", "Ihm einen Fragebogen zur Zufriedenheit schicken"],
   "Die einfache Frage reicht.")
mc(BIN, "Worauf achtest du bei einem Gutschein zur Kundenbindung?",
   "Gutes Timing, nicht mehrere Rabatte auf einmal",
   ["Möglichst hoher Wert, damit er auffällt", "Immer öffentlich, damit andere es sehen", "Nur für Kunden, die sich beschwert haben"],
   "Zu viele Rabatte gleichzeitig wirken beliebig.")
mc(BIN, "Was gilt als stärkstes Mittel der Kundenbindung?",
   "Sehr guter Kundenservice",
   ["Ein dauerhafter Rabatt", "Eine große Produktauswahl", "Häufige Werbe-Newsletter"],
   "Wie ein Shop bei Problemen hilft, bleibt am längsten hängen.")

card(BIN, "Kundenbindung (Merksatz)", "Alle Maßnahmen und Erfahrungen, durch die Kunden verbunden bleiben, erneut kaufen und weiterempfehlen.")
card(BIN, "Die vier Bereiche der Kundenbindung", "Servicequalität, Kundenerlebnis, Kundenprogramme, Kommunikation & Personalisierung")
card(BIN, "Zufrieden ≠ treu", "Zufrieden: diesmal hat alles gepasst. Treu: kommt wieder, vertraut, empfiehlt weiter, bleibt auch bei Problemen.")
card(BIN, "Realitätscheck Kundenbindung", "Umsetzbar, nicht aufdringlich, echter Nutzen, Datenschutz/Einwilligung, Wirkung messen (Wiederkaufrate, Feedback)")

o(BIN, "Nenne die vier Bereiche der Kundenbindung mit je einer Maßnahme.",
  ["service", "erlebnis", "programm", "personalisier|kommunikation"],
  "Servicequalität: schnelle Lösung bei Reklamationen. Kundenerlebnis: einfacher Bestellprozess. Kundenprogramme: Treuepunkte. Kommunikation & Personalisierung: Newsletter nach Interessen.")
o(BIN, "Erkläre die Aussage: „Ein zufriedener Kunde ist noch lange kein treuer Kunde.“",
  ["diesmal|dieses mal|einmal|einen kauf", "wieder|wiederkauf", "vertrauen|beziehung|bindung", "angebot|gunstiger|günstiger|wechsel|anderen anbieter|konkurrenz"],
  "Zufrieden heißt nur, dass bei diesem Kauf alles gepasst hat. Treu ist ein Kunde erst, wenn er wiederkommt, dem Shop vertraut und ihn weiterempfiehlt. Ohne diese Bindung wechselt auch ein zufriedener Kunde beim nächsten günstigeren Angebot zur Konkurrenz.")
o(BIN, "Ein Naturkosmetik-Shop hat viele Erstbestellungen, aber kaum Wiederkäufe. Kunden fragen oft nach Anwendung und Inhaltsstoffen, nach dem Kauf gibt es kaum Kontakt. Schlage drei Maßnahmen zur Kundenbindung vor und nenne, worauf du achten musst.",
  ["anleitung|anwendung|tipps|inhaltsstoff", "newsletter|mail|personalis|empfehlung", "treue|punkte|stammkund|probe", "einwilligung|datenschutz"],
  "1. Nach dem Kauf eine Mail mit Anwendungstipps und Infos zu den Inhaltsstoffen (Servicequalität). 2. Newsletter nur zu den Produkten, die der Kunde gekauft hat, mit passenden Empfehlungen (Personalisierung). 3. Treuepunkte oder eine Gratisprobe bei der zweiten Bestellung (Kundenprogramm). Achten auf: Einwilligung für Werbemails, nicht aufdringlich sein, Erfolg an der Wiederkaufrate messen.")
o(BIN, "Nach einer verspäteten und beschädigten Lieferung willst du den Kunden halten. Nenne drei Maßnahmen und wie sie angemessen bleiben.",
  ["service|kundenservice|personlich|persönlich|anruf", "gutschein|rabatt|versand|express", "nicht aufdringlich|angemessen|einmal|nicht öffentlich|nicht offentlich|timing"],
  "1. Persönlicher Kontakt vom Kundenservice, der das Problem löst. 2. Ein Gutschein oder kostenloser Express-Versand für die nächste Bestellung, persönlich und nicht in der öffentlichen Antwort. 3. Ein kurzes Nachfragen nach ein paar Wochen, ob alles passt. Angemessen bleibt es, wenn es einmalig und passend getimt ist und nicht in Werbung ausartet.")


# ================= schreiben =================
def block():
    cats = {"id": CAT, "subject": "kommunikation", "title": "Test Mo 21.12.: Einwände, Preis, Kundenbindung", "icon": "📌"}
    topics = [{"id": i, "subject": "kommunikation", "category": CAT, "title": t, "icon": ic} for i, t, ic in TOPICS]
    js = [START,
          "CATEGORIES.push(" + json.dumps(cats, ensure_ascii=False) + ");",
          "TOPICS.push(\n  " + ",\n  ".join(json.dumps(t, ensure_ascii=False) for t in topics) + "\n);",
          "LEARN.push(\n  " + ",\n  ".join(json.dumps({"topic": k, "md": v}, ensure_ascii=False) for k, v in LEARN.items()) + "\n);",
          "STRUCTURES.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in STRUCT) + "\n);",
          "OPEN_QUESTIONS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in OPEN) + "\n);",
          "QUESTIONS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in QUESTIONS) + "\n);",
          "FLASHCARDS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in CARDS) + "\n);",
          END]
    return "\n".join(js)


ids = {t[0] for t in TOPICS}
for q in QUESTIONS:
    assert q["topic"] in ids and q["correct"], q["q"]
    assert len(q["correct"]) == 1 or q.get("type") == "multi", q["q"]
    assert len(set(q["options"])) == len(q["options"]), q["q"]
for x in OPEN + CARDS + STRUCT:
    assert x["topic"] in ids, x
assert set(LEARN) == ids
for x in OPEN:
    assert x["keyPoints"] and x["sampleAnswer"], x["q"]
for x in QUESTIONS + OPEN + CARDS:
    assert "–" not in json.dumps(x, ensure_ascii=False), x  # keine Gedankenstriche

p = ROOT / "data.js"
s = p.read_text(encoding="utf-8")
if START in s:
    a, b = s.index(START), s.index(END) + len(END)
    s = s[:a] + block() + s[b:]
else:
    s = s.rstrip("\n") + "\n\n" + block() + "\n"
p.write_text(s, encoding="utf-8")
from collections import Counter
print("Quiz", Counter(x["topic"] for x in QUESTIONS))
print("Freitext", Counter(x["topic"] for x in OPEN))
print("Karten", len(CARDS), "Strukturen", len(STRUCT))
