"""Baut die Recht-II-Übungen (Klausur Mo 14.12.2026) in data.js: Freitext, Quiz, Karten.

Lauf: py -I tools/recht2_gen.py   (aus dem lernapp-Ordner)
Ersetzt den Bereich zwischen den Markern in data.js, darf also mehrfach laufen.
Quellen (nur hier, nicht in der App): Moodle Recht II "Klausurvorbereitung - Klausur 1 - Übungen"
(19 Freitext, Aufgabe 18 fehlt im Blatt, 20 MC) und die Lösungshinweise dazu. Eigene Varianten
sind als solche im Kommentar markiert. Korrektur zu Aufgabe 15: Anfechten muss V nur, wenn der
Vertrag schon steht; vorher lehnt er die Bestellung einfach ab.
"""
import json
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "// ===== RECHT2-UEBUNGEN START =====", "// ===== RECHT2-UEBUNGEN END ====="
A, G, N, W = "r2-anbahnung", "r2-geschaeftsfaehigkeit", "r2-nichtig-anfechtung", "r2-widerruf"

MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
# Feiertage Sachsen, nur der Zeitraum der eigenen Varianten
FEIERTAGE = {date(2026, 11, 18), date(2026, 12, 25), date(2026, 12, 26), date(2027, 1, 1),
             date(2027, 3, 26), date(2027, 3, 29)}


def tag(x):
    """Datum als Kernbegriff, 18.12 oder 18. Dezember"""
    return f"{x.day}.{x.month}|{x.day}. {MON[x.month - 1].lower()}"


def d(x):
    return f"{WT[x.weekday()]}, {x.day}.{x.month}.{x.year}"


def fristende(erhalt):
    """14 Tage ab dem Tag nach Erhalt, § 193 BGB: Sa/So/Feiertag -> nächster Werktag."""
    ende = erhalt + timedelta(days=14)
    regulär = ende
    while ende.weekday() >= 5 or ende in FEIERTAGE:
        ende += timedelta(days=1)
    return regulär, ende


OPEN, QUESTIONS, CARDS = [], [], []


def o(topic, q, keys, sample):
    OPEN.append({"topic": topic, "q": q, "keyPoints": keys, "sampleAnswer": sample})


def mc(topic, q, options, correct, explain, multi=False):
    item = {"topic": topic, "q": q, "options": options, "correct": correct, "explain": explain}
    if multi:
        item["type"] = "multi"
    QUESTIONS.append(item)


def card(topic, front, back):
    CARDS.append({"topic": topic, "front": front, "back": back})


# ================= VERTRAGSANBAHNUNG: Freitext (Originale 1-7, 17, 19) =================
o(A, "Ein Online-Shop stellt ein Smartphone mit Preis und \"Jetzt kaufen\"-Button ein. Ist das schon ein rechtlich bindender Antrag? Begründe kurz.",
  ["nein", "invitatio|aufforderung", "bestellung|kunde"],
  "Nein. Die Warenpräsentation im Shop ist nur eine invitatio ad offerendum, also eine Aufforderung an den Kunden, selbst einen Antrag abzugeben. Der Händler will sich nicht gegenüber jedem binden, er will z. B. prüfen, ob die Ware noch da ist, und Bestellungen ablehnen können. Den Antrag macht erst der Kunde mit seiner Bestellung.")
o(A, "K bestellt online eine Jacke und bekommt sofort eine automatische Mail: \"Vielen Dank für Ihre Bestellung. Diese E-Mail bestätigt nur den Eingang Ihrer Bestellung.\" Ist der Kaufvertrag schon zustande gekommen?",
  ["nein", "antrag", "eingang|eingangsbestätigung", "keine annahme|nicht angenommen|annahme fehlt"],
  "Nein. Ein Vertrag braucht Antrag und Annahme. Der Shop ist nur eine Aufforderung, die Bestellung von K ist der Antrag. Die Mail bestätigt ausdrücklich nur den Eingang, das ist keine Annahme.")
o(A, "Zwei Tage nach der Eingangsbestätigung schreibt der Händler: \"Wir bestätigen Ihre Bestellung und versenden die Ware morgen.\" Welche rechtliche Bedeutung hat diese Mail?",
  ["annahme", "vertrag", "zugang|zugeht|geht zu"],
  "Das ist die Annahme des Antrags. Anders als die bloße Eingangsbestätigung zeigt der Händler hier, dass er die Bestellung ausführen will. Der Kaufvertrag kommt zustande, sobald die Mail dem Kunden zugeht.")
o(A, "Tom bestellt eine Kamera für 850 €. Der Händler mailt: \"Vielen Dank für Ihre Bestellung. Wir prüfen Ihre Bestellung und melden uns anschließend.\" Kann Tom schon die Lieferung verlangen?",
  ["nein", "antrag", "keine annahme|nicht angenommen|annahme fehlt|nicht an", "kein vertrag|kein kaufvertrag|anspruch"],
  "Nein. Toms Bestellung ist der Antrag. Der Händler will erst prüfen, er nimmt also noch nicht an. Ohne Annahme gibt es keinen Kaufvertrag und damit keinen Anspruch auf Lieferung.")
o(A, "Alina bestellt ein Notebook für 900 €, der Händler schickt eine Eingangsbestätigung. Bevor er annimmt, sagt Alina, dass sie es nicht mehr will. Kann sie die Bestellung einfach zurücknehmen?",
  ["grundsätzlich nein|nein", "gebunden|bindung", "vorher|gleichzeitig", "widerrufsrecht|widerrufen"],
  "Grundsätzlich nein, an ihren Antrag ist sie gebunden. Ausnahme: Geht ihr Widerruf beim Händler vorher oder gleichzeitig mit der Bestellung ein, wird die Bestellung gar nicht wirksam. Das ist hier vorbei, die Bestellung ist schon angekommen. Sobald der Vertrag steht, kann sie aber ihr Widerrufsrecht im Fernabsatz nutzen (14 Tage).")
o(A, "Ein Online-Händler schreibt auf seine Website: \"Alle Angebote sind bindend.\" Was bedeutet das für die Vertragsanbahnung?",
  ["ausnahmsweise|ausnahme", "antrag|verbindlich", "binden|bindung"],
  "Normalerweise ist die Warenpräsentation nur eine Aufforderung zur Bestellung. Erklärt der Händler klar, dass er sich schon binden will, kann sie ausnahmsweise selbst ein verbindlicher Antrag sein. Dann reicht die Bestellung des Kunden als Annahme. Ein bloßes Werbewort \"Angebot\" reicht dafür nicht.")
o(A, "K bestellt einen Laptop für 899 €. Der Händler bestätigt die Bestellung, nennt aber 949 €. Ist ein Vertrag zustande gekommen?",
  ["nein", "neuer antrag|neuen antrag|neues angebot", "ablehnung|abgelehnt", "annehmen|annahme"],
  "Nein, jedenfalls nicht über 899 €. Eine Annahme mit Änderungen gilt als Ablehnung verbunden mit einem neuen Antrag (§ 150 Abs. 2 BGB). Der Händler macht also einen neuen Antrag über 949 €. Erst wenn K den annimmt, gibt es einen Vertrag über 949 €.")
o(A, "§ 147 Abs. 2 BGB: \"Der einem Abwesenden gemachte Antrag kann nur bis zu dem Zeitpunkt angenommen werden, in welchem der Antragende den Eingang der Antwort unter regelmäßigen Umständen erwarten darf.\" K schickt am 27. Januar per E-Mail eine Bestellung an den Shop von V. Bis wann muss V annehmen?",
  ["abwesend", "angemessen|regelmäßigen umständen", "keine feste frist|kein fester|keine pauschale|einzelfall"],
  "Innerhalb einer angemessenen Frist. Eine Mail ist eine Erklärung unter Abwesenden, also gilt § 147 Abs. 2. V kann so lange annehmen, wie K unter normalen Umständen mit einer Antwort rechnen darf. Eine feste Zahl an Tagen gibt es nicht, es kommt auf den Einzelfall an (Art des Geschäfts, übliche Bearbeitungszeit). Nimmt V zu spät an, ist das ein neuer Antrag.")
o(A, "§ 312i Abs. 1 Nr. 3 BGB: \"Der Unternehmer hat dem Verbraucher den Zugang von dessen Bestellung unverzüglich auf elektronischem Wege zu bestätigen.\" Sonja bestellt Freitag um 23:12 Uhr einen Sessel, ein Mitarbeiter bestätigt den Eingang am Montag. War das rechtzeitig?",
  ["unverzüglich", "schuldhaftes zögern|ohne zögern", "automatisch"],
  "Unverzüglich heißt ohne schuldhaftes Zögern. Über das Wochenende ist vielleicht niemand im Büro, dann kann Montag gerade noch reichen. Ein Onlineshop kann den Eingang aber automatisch sofort bestätigen. Deshalb ist eine Bestätigung erst am Montag eher nicht mehr unverzüglich. Wichtig: Die Eingangsbestätigung ist noch keine Annahme.")
# eigene Varianten
o(A, "Ein Kunde bestellt einen Rucksack. Statt einer Mail kommt zwei Tage später direkt das Paket mit dem Rucksack. Ist ein Kaufvertrag zustande gekommen?",
  ["ja", "annahme|nimmt|angenommen", "versand|versend|liefer|schick|zusend", "schlüssig|konkludent|verhalten"],
  "Ja. Die Bestellung ist der Antrag. Der Händler nimmt hier ohne Worte an, indem er die Ware schickt (schlüssiges Verhalten). Damit ist der Kaufvertrag da.")
o(A, "Eine Kundin bestellt online zwei Stühle für je 80 €. Der Händler antwortet: \"Wir nehmen Ihre Bestellung an, liefern aber nur einen Stuhl.\" Wie ist die Lage?",
  ["kein vertrag|keinen vertrag|nicht zustande", "änderung|geändert|abweich|weicht", "neuer antrag|neuen antrag|neuem antrag|neues angebot"],
  "Über zwei Stühle gibt es keinen Vertrag. Die Antwort weicht von der Bestellung ab, also gilt sie als Ablehnung mit neuem Antrag über einen Stuhl. Die Kundin kann diesen neuen Antrag annehmen oder es lassen.")
o(A, "Ein Kunde bestellt per Mail bei einem Shop. Der Shop meldet sich gar nicht. Nach drei Wochen verlangt der Kunde die Lieferung. Zu Recht?",
  ["nein", "schweigen", "keine annahme|nicht angenommen|keine willenserklärung"],
  "Nein. Schweigen ist grundsätzlich keine Annahme. Ohne Annahme gibt es keinen Vertrag. Nach drei Wochen ist die Annahmefrist außerdem wahrscheinlich abgelaufen.")
o(A, "Was ist der Unterschied zwischen der Eingangsbestätigung und der Annahme einer Bestellung?",
  ["eingang", "pflicht|muss|unverzüglich", "annahme", "vertrag"],
  "Die Eingangsbestätigung sagt nur, dass die Bestellung angekommen ist. Sie ist für Onlinehändler Pflicht und muss unverzüglich kommen. Die Annahme ist die zweite Willenserklärung, mit ihr kommt der Vertrag zustande. Eine Mail kann beides enthalten, entscheidend ist der Wortlaut.")

# ================= VERTRAGSANBAHNUNG: MC (Originale 1, 2, 6) =================
mc(A, "Welche Aussage zum Vertragsschluss im Onlineshop ist richtig?",
   ["Die Darstellung der Waren im Online-Shop ist immer ein verbindlicher Antrag.",
    "Die Bestellung des Kunden ist in der Regel der Antrag.",
    "Der Vertrag kommt erst in dem Moment zustande, in dem die Ware geliefert wird.",
    "Eine automatische Eingangsbestätigung per Mail ist immer eine Annahme."],
   [1], "Die Warenpräsentation ist nur eine Aufforderung (invitatio ad offerendum). Den Antrag macht der Kunde mit der Bestellung. Eine reine Eingangsbestätigung ist keine Annahme.")
mc(A, "Welche Voraussetzung muss beim Online-Kauf zwingend erfüllt sein?",
   ["Der Kunde muss seine Widerrufsbelehrung selbst ausdrucken und aufheben.",
    "Der Bestellbutton muss eindeutig auf eine Zahlungspflicht hinweisen.",
    "Der Vertrag muss zusätzlich noch schriftlich auf Papier abgeschlossen werden.",
    "Der Verkäufer muss jede Bestellung zusätzlich telefonisch bestätigen."],
   [1], "Button-Lösung: Der Bestellbutton muss klar machen, dass man jetzt kostenpflichtig bestellt, z. B. \"zahlungspflichtig bestellen\". Sonst kommt kein Vertrag zustande.")
mc(A, "Welche Aussage zu Antrag und Annahme ist richtig?",
   ["Der Kunde kann seinen Antrag nach dem Absenden niemals mehr widerrufen.",
    "Der Verkäufer ist verpflichtet, jeden Antrag des Kunden unverzüglich anzunehmen.",
    "Eine verspätete Annahme gilt als neuer Antrag.",
    "Schweigt der Verkäufer auf eine Bestellung, gilt das immer als Annahme."],
   [2], "Eine verspätete Annahme gilt als neuer Antrag (§ 150 Abs. 1 BGB). Der Verkäufer muss nicht annehmen, Schweigen ist grundsätzlich keine Annahme. Widerrufen kann man den Antrag, wenn der Widerruf vorher oder gleichzeitig ankommt.")
# eigene Varianten
mc(A, "Ein Händler bestätigt eine Bestellung, ändert aber die Liefermenge. Was gilt?",
   ["Der Vertrag kommt mit der geänderten Menge automatisch zustande.",
    "Der Vertrag kommt mit der ursprünglich bestellten Menge zustande.",
    "Die Antwort gilt als Ablehnung verbunden mit einem neuen Antrag.",
    "Die Bestellung bleibt bindend, bis der Kunde sie schriftlich storniert."],
   [2], "Annahme unter Änderungen = Ablehnung + neuer Antrag (§ 150 Abs. 2 BGB). Der Kunde entscheidet, ob er den neuen Antrag annimmt.")
mc(A, "Welche Mail des Händlers ist eine Annahme der Bestellung?",
   ["\"Ihre Bestellung ist bei uns eingegangen, wir prüfen sie jetzt.\"",
    "\"Wir haben Ihre Bestellung erhalten und melden uns in Kürze bei Ihnen.\"",
    "\"Wir bestätigen Ihre Bestellung, die Ware geht morgen raus.\"",
    "\"Vielen Dank, diese Mail bestätigt nur den Eingang der Bestellung.\""],
   [2], "Nur wer zeigt, dass er die Bestellung ausführen will, nimmt an. Eingang bestätigen oder \"wir prüfen\" ist noch keine Annahme.")
mc(A, "Wie lange hat ein Onlineshop Zeit, eine per Mail eingegangene Bestellung anzunehmen?",
   ["Genau 24 Stunden, danach ist die Bestellung automatisch ungültig.",
    "So lange, wie der Kunde unter normalen Umständen eine Antwort erwarten darf.",
    "Unbegrenzt, solange der Kunde seine Bestellung nicht ausdrücklich zurückzieht.",
    "Immer genau 14 Tage, so wie bei der gesetzlichen Widerrufsfrist."],
   [1], "§ 147 Abs. 2 BGB: Unter Abwesenden gilt eine angemessene Frist. Eine feste Zahl an Tagen gibt es nicht.")

# ================= GESCHÄFTSFÄHIGKEIT (keine Originale im Blatt, alles eigene Varianten) =================
o(G, "Die 6-jährige Lena kauft im Kiosk mit ihrem eigenen Geld ein Eis für 2 €. Ist der Kaufvertrag wirksam?",
  ["nein", "geschäftsunfähig|unter 7", "nichtig"],
  "Nein. Lena ist unter 7 und damit geschäftsunfähig (§ 104 BGB). Ihre Willenserklärung ist nichtig (§ 105 BGB), auch wenn sie mit eigenem Geld bezahlt. In der Praxis ist sie oft nur Botin der Eltern, dann geht es doch.")
o(G, "Der 15-jährige Ben kauft ohne Wissen seiner Eltern online ein Handy für 400 € auf Rechnung. Wie ist der Vertrag einzuordnen?",
  ["beschränkt geschäftsfähig", "schwebend unwirksam", "eltern|gesetzliche vertreter", "genehmig"],
  "Ben ist mit 15 beschränkt geschäftsfähig (§ 106 BGB). Ohne Zustimmung der Eltern ist der Vertrag schwebend unwirksam (§ 108 BGB). Genehmigen die Eltern, wird er wirksam. Verweigern sie, ist er von Anfang an unwirksam. Taschengeld hilft hier nicht, weil er noch nicht bezahlt hat.")
o(G, "Die 16-jährige Mia kauft von ihrem Taschengeld bar ein Paar Kopfhörer für 60 €. Die Eltern sind dagegen. Ist der Vertrag wirksam?",
  ["wirksam|ja", "taschengeld", "eigenen mitteln|vollständig bezahlt|bewirkt"],
  "Ja. Nach dem Taschengeldparagraphen (§ 110 BGB) ist der Vertrag wirksam, wenn sie mit Mitteln bezahlt, die ihr zur freien Verfügung überlassen wurden, und die Leistung vollständig bewirkt ist. Sie hat bar und komplett bezahlt, also passt das.")
o(G, "Der 17-jährige Tim kauft einen Roller für 900 € und will ihn in Raten von seinem Taschengeld abbezahlen. Greift der Taschengeldparagraph?",
  ["nein", "raten|ratenzahlung", "vollständig|bewirkt", "schwebend unwirksam"],
  "Nein. § 110 BGB gilt nur, wenn die Leistung vollständig bewirkt, also komplett bezahlt ist. Bei Ratenzahlung ist das nicht der Fall. Der Vertrag ist schwebend unwirksam, bis die Eltern zustimmen.")
o(G, "Die Oma schenkt dem 12-jährigen Noah ein Fahrrad. Die Eltern wissen nichts davon. Ist die Schenkung wirksam?",
  ["ja|wirksam", "rechtlichen vorteil|lediglich vorteil|nur vorteil", "keine zustimmung|ohne zustimmung|nicht zustimmen"],
  "Ja. Ein beschränkt Geschäftsfähiger kann allein Geschäfte abschließen, die ihm lediglich einen rechtlichen Vorteil bringen (§ 107 BGB). Ein Geschenk ohne Pflichten ist so ein Fall, die Eltern müssen nicht zustimmen.")
o(G, "Nenne die drei Stufen der Geschäftsfähigkeit mit Alter und Folge.",
  ["geschäftsunfähig", "beschränkt", "voll", "nichtig", "schwebend unwirksam"],
  "Unter 7: geschäftsunfähig, Willenserklärung nichtig. 7 bis 17: beschränkt geschäftsfähig, ohne Zustimmung der Eltern schwebend unwirksam (Ausnahmen: lediglich rechtlicher Vorteil, Taschengeld). Ab 18: voll geschäftsfähig.")
mc(G, "Ein 14-Jähriger kauft ohne Zustimmung der Eltern ein Tablet für 300 € auf Rechnung. Der Vertrag ist …",
   ["von Anfang an nichtig, weil er noch nicht volljährig ist.",
    "schwebend unwirksam, bis die Eltern zustimmen oder ablehnen.",
    "voll wirksam, weil ein Tablet ein ganz alltäglicher Gegenstand ist.",
    "wirksam, aber er kann innerhalb von 14 Tagen anfechten."],
   [1], "7 bis 17 = beschränkt geschäftsfähig. Ohne Einwilligung ist der Vertrag schwebend unwirksam (§ 108 BGB).")
mc(G, "Wann ist ein Vertrag eines Minderjährigen nach dem Taschengeldparagraphen wirksam?",
   ["Wenn er volljährig aussieht und der Verkäufer nicht nach dem Alter fragt.",
    "Wenn er mit eigenen Mitteln vollständig bezahlt hat, die ihm zur freien Verfügung überlassen wurden.",
    "Wenn der Kaufpreis unter 100 € liegt, egal wie und wann er bezahlt wird.",
    "Wenn er den Kaufpreis in kleinen monatlichen Raten von seinem Taschengeld abbezahlt."],
   [1], "§ 110 BGB: eigene Mittel, zur freien Verfügung überlassen, Leistung vollständig bewirkt. Raten reichen nicht, eine feste Betragsgrenze gibt es nicht.")
mc(G, "Welches Geschäft kann ein 10-Jähriger ohne Zustimmung der Eltern wirksam abschließen?",
   ["Er kauft ein Videospiel für 60 € und bezahlt es per Rechnung.",
    "Er nimmt ein Geschenk an, das ihm keinerlei Pflichten auferlegt.",
    "Er schließt online einen Handyvertrag mit 24 Monaten Laufzeit ab.",
    "Er verkauft sein Fahrrad für 150 € an einen Nachbarn aus der Straße."],
   [1], "Lediglich rechtlicher Vorteil (§ 107 BGB): ein Geschenk ohne Pflichten. Alles mit Zahlungspflicht oder Rechtsverlust braucht die Zustimmung.")
mc(G, "Ein Fünfjähriger kauft mit eigenem Geld einen Lutscher. Was gilt rechtlich?",
   ["Der Vertrag ist schwebend unwirksam, bis die Eltern ihn genehmigen.",
    "Der Vertrag ist nach dem Taschengeldparagraphen voll wirksam.",
    "Seine Willenserklärung ist nichtig, weil er geschäftsunfähig ist.",
    "Der Vertrag ist wirksam, kann aber von den Eltern angefochten werden."],
   [2], "Unter 7 = geschäftsunfähig, die Erklärung ist nichtig (§§ 104, 105 BGB). Der Taschengeldparagraph gilt erst ab 7.")

# ================= NICHTIGKEIT UND ANFECHTUNG: Freitext (Originale 14, 15, 16) =================
o(N, "Marie bestellt versehentlich zehn Druckerpatronen statt einer. Der Händler nimmt die Bestellung ausdrücklich an. Kann sie sich vom Vertrag lösen?",
  ["ja", "anfechtung|anfechten", "erklärungsirrtum", "unverzüglich", "von anfang an nichtig|nichtig"],
  "Ja, durch Anfechtung wegen Erklärungsirrtums (§ 119 Abs. 1 BGB): Sie wollte eins bestellen, hat sich aber vertippt. Sie muss unverzüglich nach Entdecken des Irrtums gegenüber dem Händler anfechten (§§ 121, 143 BGB). Dann ist ihre Erklärung von Anfang an nichtig (§ 142 BGB), der Vertrag ist rückwirkend weg.")
o(N, "V vertippt sich im Online-Shop und stellt einen Fernseher für 199 € statt 1.299 € ein. K bestellt sofort. Welche Möglichkeit hat V?",
  ["ablehnen|lehnt|nicht annehmen|nicht angenommen", "anfechtung|anfechten", "erklärungsirrtum", "vertrag"],
  "Hat V noch nicht angenommen, lehnt er die Bestellung einfach ab. Die Warenpräsentation ist kein Antrag, es gibt noch keinen Vertrag. Hat V schon angenommen (z. B. automatisch), kann er wegen Erklärungsirrtums anfechten (§ 119 Abs. 1 BGB): Er wollte 1.299 € schreiben. Das muss er unverzüglich tun.")
o(N, "V verkauft über seinen Online-Shop verbotene Waren. Wie ist der Vertrag rechtlich einzuordnen?",
  ["nichtig", "gesetzliches verbot|verbot", "von anfang an|kraft gesetzes|automatisch"],
  "Der Vertrag ist nichtig, weil er gegen ein gesetzliches Verbot verstößt (§ 134 BGB). Das gilt automatisch kraft Gesetzes, niemand muss anfechten. Keiner kann aus dem Vertrag Lieferung oder Zahlung verlangen.")
# eigene Varianten
o(N, "Ein Kunde kauft eine Aktie, weil er hofft, dass der Kurs steigt. Der Kurs fällt. Kann er wegen Irrtums anfechten?",
  ["nein", "motivirrtum|motiv", "nicht anfechtbar|kein anfechtungsgrund|nicht zur anfechtung"],
  "Nein. Er hat sich nur über seine Erwartung geirrt, das ist ein Motivirrtum. Der berechtigt nicht zur Anfechtung. Er wollte genau diese Aktie zu diesem Preis kaufen, Erklärung und Wille passen zusammen.")
o(N, "Ein Händler verkauft einen Gebrauchtwagen als \"unfallfrei\", obwohl er von einem schweren Unfall weiß. Der Käufer erfährt es nach drei Monaten. Was kann er tun und bis wann?",
  ["anfechtung|anfechten", "arglistige täuschung|täuschung", "ein jahr|1 jahr", "entdeck|kenntnis"],
  "Er kann wegen arglistiger Täuschung anfechten (§ 123 BGB). Dafür hat er ein Jahr ab Entdeckung der Täuschung Zeit (§ 124 BGB), nicht nur unverzüglich. Nach der Anfechtung ist der Vertrag von Anfang an nichtig.")
o(N, "Was ist der Unterschied zwischen Nichtigkeit und Anfechtbarkeit?",
  ["von anfang an", "automatisch|kraft gesetzes", "erklär", "wirksam"],
  "Ein nichtiger Vertrag ist automatisch von Anfang an unwirksam, niemand muss etwas tun (z. B. Verbot, Sittenwidrigkeit, Scherz, Formmangel, Geschäftsunfähigkeit). Ein anfechtbarer Vertrag ist erst mal wirksam. Erst wenn jemand die Anfechtung erklärt, wird er rückwirkend von Anfang an nichtig.")
o(N, "Ein Kunde bestellt \"1 Gros\" Kugelschreiber, weil er denkt, ein Gros sind 12 Stück. Ein Gros sind 144 Stück. Kann er anfechten?",
  ["ja", "inhaltsirrtum", "bedeutung|irrt über|falsche vorstellung"],
  "Ja, wegen Inhaltsirrtums (§ 119 Abs. 1 BGB). Er hat genau das geschrieben, was er schreiben wollte, sich aber über die Bedeutung geirrt. Er muss unverzüglich anfechten.")

# ================= NICHTIGKEIT UND ANFECHTUNG: MC (Originale 7, 8, 9) =================
mc(N, "Welche Anfechtung ist möglich?",
   ["Wegen späterer Unzufriedenheit mit der gelieferten Ware",
    "Wegen eines Motivirrtums über den späteren Wiederverkaufswert",
    "Wegen eines schlechten Geschäfts mit einem zu hohen Preis",
    "Wegen eines Erklärungs- oder Inhaltsirrtums"],
   [3], "Anfechtungsgründe sind u. a. Erklärungs- und Inhaltsirrtum (§ 119), Täuschung und Drohung (§ 123). Motivirrtum, Unzufriedenheit oder ein schlechtes Geschäft reichen nicht.")
mc(N, "Welche Rechtsfolge hat eine wirksame Anfechtung?",
   ["Der Vertrag wird nur für die Zukunft aufgehoben.",
    "Der Vertrag ist von Anfang an nichtig.",
    "Der Vertrag bleibt mit allen Pflichten wirksam.",
    "Der Vertrag wandelt sich in einen anderen Vertrag um."],
   [1], "§ 142 Abs. 1 BGB: Das angefochtene Geschäft ist von Anfang an nichtig, also rückwirkend.")
mc(N, "Welche Aussage zur Nichtigkeit ist richtig?",
   ["Nichtige Verträge sind nur anfechtbar, sonst bleiben sie bestehen.",
    "Die Nichtigkeit eines Vertrags wirkt nur für die Zukunft.",
    "Nichtigkeit muss immer erst von einem Gericht festgestellt werden.",
    "Nichtigkeit tritt in bestimmten Fällen automatisch kraft Gesetzes ein."],
   [3], "Nichtigkeit tritt kraft Gesetzes ein, z. B. bei Verbot (§ 134), Sittenwidrigkeit (§ 138), Formmangel (§ 125). Niemand muss anfechten oder klagen.")
# eigene Varianten
mc(N, "Wie lange hat man Zeit, wegen arglistiger Täuschung anzufechten?",
   ["Unverzüglich, also ohne schuldhaftes Zögern nach der Entdeckung",
    "Ein Jahr ab dem Zeitpunkt, an dem man die Täuschung entdeckt",
    "Genau 14 Tage ab Vertragsschluss, so wie beim Widerrufsrecht",
    "Zwei Jahre ab Übergabe, so wie bei der Gewährleistung"],
   [1], "§ 124 BGB: ein Jahr ab Entdeckung. \"Unverzüglich\" gilt für den Irrtum (§ 121 BGB).")
mc(N, "Welcher Vertrag ist nichtig (nicht nur anfechtbar)?",
   ["Ein Kunde hat sich beim Online-Bestellen in der Stückzahl vertippt.",
    "Ein Grundstückskauf wurde nur mündlich ohne Notar vereinbart.",
    "Ein Händler hat beim Verkauf über einen Unfall gelogen.",
    "Ein Kunde hat sich über die Bedeutung einer Mengenangabe geirrt."],
   [1], "Formmangel macht nichtig (§ 125 BGB), ein Grundstückskauf braucht den Notar. Vertippen und Bedeutungsirrtum sind Irrtümer, die Lüge ist Täuschung: alles nur anfechtbar.")
mc(N, "Ein Kunde kauft ein Bild, weil er glaubt, es steigt im Wert. Später ist es weniger wert. Was gilt?",
   ["Er kann wegen Inhaltsirrtums anfechten, weil er sich geirrt hat.",
    "Er kann nicht anfechten, weil ein Motivirrtum vorliegt.",
    "Der Vertrag ist automatisch nichtig, weil der Wert gesunken ist.",
    "Er kann wegen arglistiger Täuschung durch den Verkäufer anfechten."],
   [1], "Er hat sich nur über seine Erwartung geirrt, das ist ein Motivirrtum und kein Anfechtungsgrund.")

# ================= WIDERRUF: Freitext (Originale 8-13, 20) =================
o(W, "Sarah bestellt bei einer Modefirma eine Jacke. Nach der Lieferung probiert sie sie an, sie gefällt ihr nicht. Darf sie den Vertrag widerrufen?",
  ["ja", "fernabsatz", "14 tage|vierzehn tage", "kein grund|keinen grund|ohne grund|begründ"],
  "Ja. Unternehmer und Verbraucherin haben nur über Fernkommunikationsmittel den Vertrag geschlossen, also ein Fernabsatzvertrag (§ 312c BGB). Sie hat ein Widerrufsrecht (§ 312g BGB) von 14 Tagen und muss keinen Grund nennen. Anprobieren wie im Laden ist erlaubt.")
o(W, "Mia erhält ihre bestellte Handtasche am 3. Juni und widerruft am 17. Juni per Mail. Ist das rechtzeitig?",
  ["ja", "erhalt", "nicht mitgezählt|nicht mitgerechnet|zählt nicht", "17. juni|letzte tag|letzten tag"],
  "Ja. Die Frist beträgt 14 Tage und beginnt mit Erhalt der Ware. Der Tag des Erhalts zählt nicht mit, also ist der 4. Juni der erste Tag und der 17. Juni der 14. und letzte Tag. Sie widerruft am letzten Tag, das reicht.")
o(W, "Paula bestellt online einen Laptop, wählt Abholung in der Filiale und bezahlt erst dort. Hat sie ein Widerrufsrecht?",
  ["ja|grundsätzlich ja", "online geschlossen|vertrag online|vertragsschluss", "fernabsatz", "reserv"],
  "Grundsätzlich ja, wenn der Kaufvertrag schon online geschlossen wurde. Entscheidend ist, wie der Vertrag zustande kam, nicht wo sie abholt oder zahlt. Dann ist es ein Fernabsatzvertrag. Anders, wenn sie online nur unverbindlich reserviert und erst in der Filiale kauft: dann kein Fernabsatz, kein Widerrufsrecht.")
o(W, "Laura bestellt am 10. Oktober online eine Waschmaschine, der Händler nimmt am 11. Oktober an. Die Maschine liegt ab 20. Oktober in einer Filiale, Laura holt sie am 23. Oktober ab. Kann sie am 6. November noch widerrufen?",
  ["ja", "erhalt|abholung|abholt", "23. oktober|23.10", "6. november|6.11|letzte tag|letzten tag"],
  "Ja. Die Frist beginnt erst, wenn Laura die Ware tatsächlich erhält, also mit der Abholung am 23. Oktober (nicht mit Bestellung, Annahme oder Ankunft in der Filiale). Erster Tag ist der 24. Oktober, der 14. Tag ist der 6. November. Sie widerruft am letzten Tag.")
o(W, "Anna bestellt online versiegelte Kontaktlinsen, öffnet das Hygienesiegel und will dann widerrufen. Geht das?",
  ["nein", "versiegelt|siegel", "hygiene|gesundheit", "ausnahme|ausgeschlossen"],
  "Nein. Grundsätzlich gibt es im Fernabsatz ein Widerrufsrecht, aber eine Ausnahme ist versiegelte Ware, die aus Hygiene- oder Gesundheitsgründen nicht zurückgegeben werden kann, wenn das Siegel nach der Lieferung geöffnet wurde (§ 312g Abs. 2 Nr. 3 BGB). Bei Kontaktlinsen trifft das zu.")
o(W, "Ein Onlineshop belehrt seine Kunden nicht über das Widerrufsrecht. Mia erhält ihre Ware am 1. März und will am 15. Dezember desselben Jahres widerrufen. Geht das noch?",
  ["ja", "belehrung|informiert|belehrt", "12 monate|zwölf monate", "14 tage"],
  "Ja. Ohne ordentliche Belehrung läuft die normale 14-Tage-Frist nicht. Das Widerrufsrecht erlischt dann erst 12 Monate und 14 Tage nach dem normalen Fristbeginn (§ 356 Abs. 3 BGB), hier also am 15. März des Folgejahres. Der 15. Dezember liegt davor.")
o(W, "§ 312g Abs. 2 Nr. 2 BGB: Kein Widerrufsrecht bei \"Waren, die schnell verderben können oder deren Verfallsdatum schnell überschritten würde\". Marvin bestellt im Rewe-Onlineshop 4 Packungen Aufbackbrötchen und merkt, dass er die Sorte nicht mag. Kann er widerrufen?",
  ["kommt darauf an|kommt drauf an|prüfen|hängt", "schnell verderb", "haltbar|haltbarkeit", "nicht mag|geschmack|kein grund"],
  "Es kommt darauf an, ob die Brötchen schnell verderben. Frische Brötchen mit sehr kurzer Haltbarkeit: Ausnahme greift, kein Widerruf. Verpackte Aufbackbrötchen mit längerer Haltbarkeit: Ausnahme greift nicht, nur weil es Lebensmittel sind, dann kann er widerrufen. Dass er die Sorte nicht mag, ist egal, einen Grund braucht er nicht.")


# eigene Fristvarianten, Daten werden hier gerechnet
def frist_aufgabe(erhalt, widerruf):
    regulär, ende = fristende(erhalt)
    ok = widerruf <= ende
    verschoben = ende != regulär
    sample = (f"Erhalt am {d(erhalt)} zählt nicht mit, erster Tag ist der {d(erhalt + timedelta(days=1))}. "
              f"Der 14. Tag ist {d(regulär)}.")
    if verschoben:
        sample += f" Das ist ein Samstag, Sonntag oder Feiertag, deshalb endet die Frist erst am nächsten Werktag, {d(ende)} (§ 193 BGB)."
    sample += f" Widerruf am {d(widerruf)}: " + ("rechtzeitig." if ok else "zu spät.")
    keys = ["erhalt", tag(ende), "rechtzeitig" if ok else "zu spät|verspätet|nicht rechtzeitig"]
    if verschoben:
        keys.append("werktag|samstag|sonntag|feiertag|wochenende")
    return ok, sample, keys


for erhalt, widerruf in [(date(2026, 12, 4), date(2026, 12, 18)), (date(2027, 1, 2), date(2027, 1, 18)),
                         (date(2026, 12, 11), date(2026, 12, 28)), (date(2027, 2, 10), date(2027, 2, 25))]:
    ok, sample, keys = frist_aufgabe(erhalt, widerruf)
    o(W, f"Ein Kunde erhält seine online bestellte Ware am {d(erhalt)} und widerruft am {d(widerruf)} per Mail. Ist das rechtzeitig? Rechne die Frist.", keys, sample)

# Selbsttest der Fristlogik
assert fristende(date(2027, 1, 2))[1] == date(2027, 1, 18)    # 16.1. Samstag -> Montag
assert fristende(date(2026, 12, 11))[1] == date(2026, 12, 28)  # 25.12. Feiertag, 26./27. Wochenende
assert fristende(date(2026, 6, 3))[0] == date(2026, 6, 17)      # Original Aufgabe 9

teile = [date(2026, 11, 2), date(2026, 11, 5), date(2026, 11, 9)]
_, ende_teile = fristende(teile[-1])
o(W, f"Ein Kunde bestellt ein Regal, das in drei Paketen kommt: am {d(teile[0])}, {d(teile[1])} und {d(teile[2])}. Bis wann kann er widerrufen?",
  ["letzte|letzten", tag(ende_teile), "14 tage|vierzehn tage|14. tag"],
  f"Bei mehreren Teillieferungen beginnt die Frist erst mit Erhalt des letzten Teils, hier am {d(teile[2])}. Der 14. Tag danach ist {d(ende_teile)}, bis dahin kann er widerrufen.")
o(W, "Eine Kundin widerruft am letzten Tag der Frist per Mail um 23:50 Uhr. Der Händler liest die Mail erst am nächsten Morgen. Ist der Widerruf rechtzeitig?",
  ["ja", "absend|abzusenden|abgeschickt|abgesendet|abschick", "reicht|genügt"],
  "Ja. Für die Frist reicht es, den Widerruf rechtzeitig abzusenden (§ 355 Abs. 1 BGB). Wann der Händler ihn liest, ist egal.")
o(W, "Ein Händler (Unternehmer) kauft online bei einem Großhändler 50 Kartons Druckerpapier für sein Büro. Kann er widerrufen?",
  ["nein", "unternehmer", "verbraucher", "b2b"],
  "Nein. Das Widerrufsrecht im Fernabsatz gibt es nur, wenn ein Unternehmer an einen Verbraucher verkauft (B2C). Hier kaufen zwei Unternehmer (B2B), also kein gesetzliches Widerrufsrecht.")
o(W, "Ein Kunde lässt sich online ein T-Shirt mit seinem Namen bedrucken. Nach der Lieferung will er widerrufen. Geht das?",
  ["nein", "kundenwunsch|individuell|personalisiert|maßanfertigung", "ausnahme|ausgeschlossen"],
  "Nein. Waren, die nach Kundenwunsch angefertigt oder klar auf die Person zugeschnitten sind (z. B. mit Namen bedruckt), sind vom Widerrufsrecht ausgeschlossen (§ 312g Abs. 2 Nr. 1 BGB). Der Händler kann so ein Shirt niemandem sonst verkaufen.")
o(W, "Prüfe in der richtigen Reihenfolge: Welche vier Fragen klärst du, bevor du sagst, dass ein Kunde widerrufen kann?",
  ["unternehmer", "verbraucher", "fernkommunikation|fernabsatz", "ausnahme", "frist"],
  "1. Verkauft ein Unternehmer an einen Verbraucher? 2. Wurde der Vertrag nur über Fernkommunikationsmittel geschlossen (Fernabsatz)? 3. Greift eine Ausnahme (Maßanfertigung, Siegel, verderblich)? 4. Ist die 14-Tage-Frist ab Erhalt eingehalten?")

# ================= WIDERRUF: MC (Originale 3-5, 10-20) =================
mc(W, "Wann liegt ein Fernabsatzvertrag nach § 312c BGB vor?",
   ["Wenn der Vertrag über einen Onlineshop abgeschlossen wird, egal mit wem.",
    "Wenn ein Verbraucher die bestellte Ware nach Hause geliefert bekommt.",
    "Wenn ein Vertrag über einen besonders hohen Betrag abgeschlossen wird.",
    "Wenn Unternehmer und Verbraucher nur Fernkommunikationsmittel nutzen."],
   [3], "Fernabsatz = Unternehmer und Verbraucher verwenden für Verhandlung und Vertragsschluss ausschließlich Fernkommunikationsmittel (Shop, Mail, Telefon).")
mc(W, "Wer muss an einem Fernabsatzvertrag beteiligt sein?",
   ["Ein Unternehmer als Käufer und ein Verbraucher als Verkäufer",
    "Ein Unternehmer als Verkäufer und ein Unternehmer als Käufer",
    "Ein Verbraucher als Verkäufer und ein Verbraucher als Käufer",
    "Ein Unternehmer als Verkäufer und ein Verbraucher als Käufer"],
   [3], "Nur B2C: Unternehmer verkauft an Verbraucher.")
mc(W, "Ein Kunde reserviert online einen Laptop und schließt den Kaufvertrag erst im Geschäft ab. Was gilt?",
   ["Es liegt immer ein Fernabsatzvertrag vor, weil online reserviert wurde.",
    "Es liegt kein Fernabsatzvertrag vor, weil erst im Geschäft gekauft wird.",
    "Es liegt nur dann ein Fernabsatzvertrag vor, wenn geliefert wird.",
    "Es liegt ein Fernabsatzvertrag vor, sobald der Kunde online reserviert."],
   [1], "Entscheidend ist, wo der Vertrag geschlossen wird. Unverbindlich reservieren und im Laden kaufen ist kein Fernabsatz.")
mc(W, "Wie lang ist die gesetzliche Widerrufsfrist bei Waren grundsätzlich?",
   ["7 Tage", "10 Tage", "14 Tage", "30 Tage"],
   [2], "14 Tage (§ 355 Abs. 2 BGB). 30 Tage geben manche Shops freiwillig.")
mc(W, "Ab wann läuft die Widerrufsfrist bei einem gewöhnlichen Warenkauf?",
   ["Ab Erhalt der Ware durch den Verbraucher oder einen benannten Dritten",
    "Ab dem Moment, in dem der Kunde seine Bestellung im Shop absendet",
    "Ab der Annahme der Bestellung durch den Händler per Mail",
    "Ab dem Tag, an dem der Händler die Rechnung ausstellt"],
   [0], "§ 356 Abs. 2 BGB: mit Erhalt der Ware. Der Tag des Erhalts zählt nicht mit.")
mc(W, "Muss ein Verbraucher einen Grund für seinen Widerruf angeben?",
   ["Ja, immer.", "Nur bei über 100 €.", "Nein.", "Nur bei Sale-Ware."],
   [2], "Ein Widerruf braucht keine Begründung (§ 355 Abs. 1 BGB).")
mc(W, "In welcher Form muss ein Widerruf erklärt werden?",
   ["Ausschließlich per Einschreiben an die Geschäftsadresse des Händlers",
    "Ausschließlich über das Onlineformular im Kundenkonto des Shops",
    "Ausschließlich telefonisch bei der Hotline des Kundenservice",
    "Eindeutig gegenüber dem Unternehmer, z. B. per Mail oder Brief"],
   [3], "Jede eindeutige Erklärung reicht. Das Muster-Formular kann man nutzen, muss man aber nicht. Kommentarlos zurückschicken reicht nicht.")
mc(W, "Was passiert mit dem Vertrag, wenn der Verbraucher wirksam widerruft?",
   ["Der Vertrag bleibt mit allen Rechten und Pflichten unverändert bestehen.",
    "Beide sind an ihre Erklärungen zum Vertragsschluss nicht mehr gebunden.",
    "Der Vertrag wird automatisch in einen Mietvertrag für die Ware umgewandelt.",
    "Der Händler darf die Laufzeit des Vertrags einseitig noch verlängern."],
   [1], "§ 355 Abs. 1 BGB: Beide sind nicht mehr gebunden, die Leistungen werden zurückgegeben.")
mc(W, "Welche Ware ist vom Widerrufsrecht ausgeschlossen?",
   ["Ein normaler Pullover aus dem Sortiment",
    "Ein nach Kundenmaßen angefertigtes Möbelstück",
    "Ein handelsüblicher Laptop aus dem Lager",
    "Ein Paar Schuhe in der falschen Größe"],
   [1], "Maßanfertigung und Ware nach Kundenwunsch sind ausgeschlossen (§ 312g Abs. 2 Nr. 1 BGB).")
mc(W, "Ein Kunde widerruft fristgerecht per Mail. Der Händler lehnt ab, weil kein offizielles Widerrufsformular benutzt wurde. Was gilt?",
   ["Der Händler hat recht, ohne das Formular ist der Widerruf unwirksam.",
    "Der Widerruf muss in diesem Fall noch notariell beglaubigt werden.",
    "Der Kunde muss den Widerruf persönlich im Geschäft erklären.",
    "Der Widerruf ist auch ohne Formular wirksam erklärt worden."],
   [3], "Das Formular ist freiwillig. Eine eindeutige Mail reicht.")
mc(W, "Wer trägt grundsätzlich die unmittelbaren Kosten der Rücksendung?",
   ["Immer der Händler, weil er die Ware verkauft und verschickt hat.",
    "Immer der Paketdienst, weil er für den Transport verantwortlich ist.",
    "Der Verbraucher, wenn er vorher richtig darüber informiert wurde.",
    "Immer der Hersteller, weil die Ware ursprünglich von ihm stammt."],
   [2], "Der Kunde trägt die Rücksendekosten, wenn er vorher darüber informiert wurde und der Händler sie nicht übernimmt (§ 357 Abs. 5 BGB). Die Hinsendekosten (Standard) erstattet der Händler.")
mc(W, "Ein Kunde kauft bei einem privaten Verkäufer über eine Onlineplattform ein gebrauchtes Fahrrad. Hat er ein gesetzliches Widerrufsrecht?",
   ["Ja, weil die Bestellung über eine Onlineplattform erfolgt ist.",
    "Nein, das Widerrufsrecht setzt einen Unternehmer als Verkäufer voraus.",
    "Ja, aber nur wenn der Kaufpreis für das Fahrrad über 100 € liegt.",
    "Nur dann, wenn der Verkäufer das Fahrrad gewerblich verschickt."],
   [1], "Privat an privat (C2C) ist kein Fernabsatzvertrag, also kein gesetzliches Widerrufsrecht.")
mc(W, "Ein Kunde bestellt online ein Sofa, das in mehreren Teilen geliefert wird. Ab wann läuft die Widerrufsfrist?",
   ["Ab der Bestellung des Sofas im Onlineshop",
    "Ab dem Erhalt der ersten Teillieferung",
    "Ab dem Erhalt des letzten Teils der Lieferung",
    "Ab dem Tag, an dem der Kaufpreis bezahlt ist"],
   [2], "Bei Teillieferungen beginnt die Frist mit Erhalt der letzten Ware bzw. des letzten Teils.")
mc(W, "Ein Kunde widerruft am letzten Tag der Frist per Mail, die Mail kommt erst am nächsten Tag beim Händler an. Was gilt?",
   ["Der Widerruf ist verspätet, weil er zu spät beim Händler ankommt.",
    "Der Widerruf ist rechtzeitig, wenn er vor Fristablauf abgesendet wurde.",
    "Der Widerruf ist nur wirksam, wenn eine Lesebestätigung vorliegt.",
    "Der Widerruf ist nur rechtzeitig, wenn er vor 12 Uhr abgeschickt wurde."],
   [1], "Rechtzeitiges Absenden reicht (§ 355 Abs. 1 BGB).")
# eigene Varianten
mc(W, "Die Widerrufsfrist würde an einem Samstag enden. Was gilt?",
   ["Sie endet schon am Freitag davor, weil am Samstag niemand arbeitet.",
    "Sie endet trotzdem am Samstag, Wochenenden spielen keine Rolle.",
    "Sie endet erst am nächsten Werktag, also meistens am Montag.",
    "Sie verlängert sich automatisch um eine ganze weitere Woche."],
   [2], "§ 193 BGB: Fällt das Fristende auf Samstag, Sonntag oder Feiertag, endet sie am nächsten Werktag.")
mc(W, "Ein Shop belehrt gar nicht über das Widerrufsrecht. Wann erlischt das Widerrufsrecht spätestens?",
   ["Nach 14 Tagen ab Erhalt, so wie bei einer korrekten Belehrung",
    "12 Monate und 14 Tage nach dem normalen Fristbeginn",
    "Nie, ohne Belehrung kann der Kunde für immer widerrufen",
    "Nach 30 Tagen ab dem Tag, an dem der Kunde bestellt hat"],
   [1], "§ 356 Abs. 3 BGB: spätestens 12 Monate und 14 Tage nach dem normalen Fristbeginn. Holt der Händler die Belehrung nach, laufen ab dann 14 Tage.")
mc(W, "Bei welchen Bestellungen hat der Verbraucher ein Widerrufsrecht? (2 richtig)",
   ["Ein Paar Turnschuhe aus dem Onlineshop eines Sportgeschäfts",
    "Eine Packung Kontaktlinsen, deren Hygienesiegel geöffnet ist",
    "Ein Tisch, der nach den Maßen des Kunden angefertigt wurde",
    "Eine Kaffeemaschine, die per Telefon beim Händler bestellt wurde"],
   [0, 3], "Turnschuhe und die telefonisch bestellte Kaffeemaschine sind normale Fernabsatzverträge (Telefon zählt auch). Geöffnete Hygieneware und Maßanfertigung sind ausgeschlossen.", multi=True)

# ================= KARTEN =================
card(A, "invitatio ad offerendum", "Aufforderung zur Abgabe eines Angebots. Warenpräsentation im Shop, Katalog, Schaufenster. Noch kein Antrag.")
card(A, "Wer macht im Onlineshop den Antrag?", "In der Regel der Kunde mit seiner Bestellung. Der Händler nimmt an (oder nicht).")
card(A, "Eingangsbestätigung", "Pflicht für Onlinehändler, unverzüglich und elektronisch (§ 312i BGB). Bestätigt nur den Eingang, ist keine Annahme.")
card(A, "Annahme mit Änderungen (§ 150 Abs. 2 BGB)", "Gilt als Ablehnung verbunden mit einem neuen Antrag.")
card(A, "Verspätete Annahme (§ 150 Abs. 1 BGB)", "Gilt als neuer Antrag.")
card(A, "Annahmefrist unter Abwesenden (§ 147 Abs. 2 BGB)", "So lange, wie man unter normalen Umständen eine Antwort erwarten darf. Keine feste Zahl an Tagen.")
card(A, "Button-Lösung", "Der Bestellbutton muss klar auf die Zahlungspflicht hinweisen (\"zahlungspflichtig bestellen\"), sonst kein Vertrag.")
card(G, "Taschengeldparagraph (§ 110 BGB)", "Vertrag eines Minderjährigen ist wirksam, wenn er mit eigenen, frei verfügbaren Mitteln vollständig bezahlt hat. Raten reichen nicht.")
card(G, "Lediglich rechtlicher Vorteil (§ 107 BGB)", "Geschenk ohne Pflichten: Ein beschränkt Geschäftsfähiger braucht keine Zustimmung.")
card(G, "Schwebend unwirksam", "Vertrag eines 7- bis 17-Jährigen ohne Zustimmung. Genehmigen die Eltern, wird er wirksam, sonst nicht (§ 108 BGB).")
card(N, "Erklärungsirrtum", "Man erklärt etwas anderes als gewollt: vertippt, verschrieben, versprochen, falsch geklickt. Anfechtbar (§ 119 Abs. 1 BGB).")
card(N, "Inhaltsirrtum", "Man sagt, was man sagen will, irrt aber über die Bedeutung (\"1 Gros\" = 144 Stück). Anfechtbar.")
card(N, "Motivirrtum", "Irrtum über Beweggründe oder Erwartungen (Wertsteigerung). Nicht anfechtbar.")
card(N, "Anfechtungsfristen", "Irrtum: unverzüglich (§ 121). Täuschung oder Drohung: ein Jahr ab Entdeckung bzw. Ende der Zwangslage (§ 124).")
card(N, "Folge der Anfechtung", "Das Geschäft ist von Anfang an nichtig (§ 142 Abs. 1 BGB).")
card(W, "Widerrufsfrist rechnen", "14 Tage ab Erhalt. Erhaltstag zählt nicht. Letzter Tag Sa/So/Feiertag: nächster Werktag. Teillieferungen: ab dem letzten Teil.")
card(W, "Widerrufsrecht ohne Belehrung", "Erlischt spätestens 12 Monate und 14 Tage nach dem normalen Fristbeginn.")
card(W, "Wer hat ein Widerrufsrecht?", "Nur Verbraucher gegenüber Unternehmern (B2C) bei Fernabsatz oder außerhalb von Geschäftsräumen. Nicht B2B, nicht C2C.")


# ================= schreiben =================
def block():
    js = [START,
          "OPEN_QUESTIONS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in OPEN) + "\n);",
          "QUESTIONS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in QUESTIONS) + "\n);",
          "FLASHCARDS.push(\n  " + ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in CARDS) + "\n);",
          END]
    return "\n".join(js)


for q in QUESTIONS:
    assert all(0 <= i < len(q["options"]) for i in q["correct"]), q["q"]
    assert len(q["correct"]) == 1 or q.get("type") == "multi", q["q"]
for x in OPEN:
    assert x["keyPoints"] and x["sampleAnswer"], x["q"]

p = ROOT / "data.js"
s = p.read_text(encoding="utf-8")
if START in s:
    a, b = s.index(START), s.index(END) + len(END)
    s = s[:a] + block() + s[b:]
else:
    s = s.rstrip("\n") + "\n\n" + block() + "\n"
p.write_text(s, encoding="utf-8")
from collections import Counter
print("Freitext", Counter(x["topic"] for x in OPEN))
print("Quiz", Counter(x["topic"] for x in QUESTIONS))
print("Karten", len(CARDS))
