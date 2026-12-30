# Hamster beim Bankdrücken: PR-Anzeige aus dem 3D-Drucker

Ein Hamster liegt auf der Bank und drückt deinen aktuellen Rekord. Auf die Mini-Langhantel schiebst du kleine Gewichtsscheiben in den Farben echter Wettkampfscheiben, und vorne stellst du das Gewicht an drehbaren Zahlenrädern ein. Reiner 3D-Druck, ohne Schrauben, ohne Elektronik und ohne Stützen.

> **In English:** A 3D-printed hamster on a bench press that shows your personal record. Slide scale weight plates (1.25 to 25 kg, competition colours) onto the barbell and set the weight with four turnable number wheels. No supports, no hardware, single-colour parts. Print files are in `cad/druckplatten/`, the documentation is in German.

**Stand:** Konstruiert, am Modell geprüft und probeweise geslict, **aber noch nicht gedruckt**. Druck deshalb zuerst die Probe. Rückmeldungen gern als Issue.

![70 kg](cad/bild-70kg.png)
![120 kg](cad/bild-120kg.png)
![Zählwerk](cad/bild-zaehlwerk.png)
![Alle Scheiben](cad/bild-scheiben.png)

## Gewichte

Die Stange zählt 20 kg. Für jede Seite gibt es 2× 20 und je 1× 25, 15, 10, 5, 2,5 und 1,25 kg. Damit geht jeder Schritt von 2,5 kg zwischen 20 und 217,5 kg, alle Scheiben passen zusammen auf die Stange, und das Zählwerk kann jedes dieser Gewichte anzeigen.

| Gewicht | je Seite |
| --- | --- |
| 70 kg | 25 |
| 75 kg | 25 + 2,5 |
| 80 kg | 25 + 5 |
| 100 kg | 25 + 15 (oder 20 + 20) |
| 120 kg | 25 + 20 + 5 |

Farben wie bei echten Wettkampfscheiben: 25 kg rot, 20 kg blau, 15 kg gelb, 10 kg grün, 5 kg weiß, 2,5 kg rot, 1,25 kg grau. Jede Scheibe trägt ihre Zahl und „kg“ erhaben, sonst ist sie glatt. Scheiben, die gerade nicht gebraucht werden, stecken auf den zwei Stiften.

## Zahlenräder

Vier Räder: Hunderter (leer, 1 bis 4), Zehner, Einer und `,0` oder `,5`. Das „kg“ daneben ist fest, ein weißes Schild in einer Vertiefung im Rahmen. Die kleinste Scheibe hat 1,25 kg und kommt immer paarweise auf die Stange, das Gesamtgewicht ändert sich also in Schritten von 2,5 kg. Eine Stelle hinter dem Komma reicht deshalb.

- Gedreht wird mit dem Finger oben und hinten, wo die Räder aus dem Rahmen schauen.
- Jedes Rad hat zehn flache Seiten. Dahinter steht ein Federkamm, der gegen die flache Seite drückt, dadurch rastet jede Zahl ein.
- Jedes Rad besteht aus einem schwarzen Kern und einem weißen Ring mit ausgeschnittenen Ziffern. Die Ziffern erscheinen dadurch schwarz, ganz ohne Farbwechsel oder Malen. Schmale Stege halten das Innere von 0, 4, 6, 8 und 9 (und vom g auf dem Schild), wie bei einer Schablone.

## Material

| Was | Menge ca. | Wofür |
| --- | --- | --- |
| Filament Schwarz | 125 g | Sockel, Zählwerk, Augen und Brauen |
| Filament Hellbraun | 65 g | Hamster |
| Filament Weiß | 45 g | Bauch, Gesicht, Handtuchrolle, Ziffern, Scheiben 5 kg |
| Filament Rot | 45 g | Bank, Scheiben 25 und 2,5 kg |
| Filament Blau | 25 g | Scheiben 20 kg |
| Filament Grau | 15 g | Stange, Klemmringe, Achse, Federkamm, Scheiben 1,25 kg |
| Filament Gelb, Grün, Rosa | je 10 g | Scheiben 15 kg, Scheiben 10 kg, Füße und Ohren |
| 2K-Epoxid- oder Sekundenkleber | wenig | Figur und Zählwerk |

Gerechnet ist mit PETG.

## Drucken

Die Dateien in `cad/druckplatten/` enthalten die richtig liegenden Teile, ohne Druckeinstellungen. Das Druckbett muss mindestens 250 × 250 mm groß sein. Auf kleineren Druckern lassen sich die Teile im Slicer aufteilen, der Sockel braucht 160 × 152 mm.

**Zuerst `0-probe` drucken** (Stange, ein Arm, Klemmring, kleine Scheibe, 2 Dübel, ein Zahlenrad mit Achse). Passt alles, sind das schon fertige Teile.

| Platte | Inhalt | Material | Zeit ca. |
| --- | --- | --- | --- |
| `0-probe` | Passungen | 21 g | 0:45 h |
| `1-schwarz` | Sockel, Rahmen, 4 Radkerne, Augen und Brauen (je 1 Ersatz) | 125 g | 3:50 h |
| `2-weiss` | Bauch, Gesicht, Handtuchrolle, 4 Zahlenringe, „kg“-Schild, 18 Dübel (14 nötig) | 37 g | 1:30 h |
| `3-braun` | Rücken, Kopf, Arme, Ohren | 63 g | 2:00 h |
| `4-rosa` | Füße, 2 Nasen, 3 Ohreinlagen (je 1 Ersatz) | 5 g | 0:15 h |
| `5-rot` | Bank | 27 g | 0:50 h |
| `6-grau` | Stange, 3 Klemmringe (2 nötig), Achse, Federkamm | 12 g | 0:25 h |

Die Scheiben liegen einzeln in `cad/druckplatten/scheiben/`, jede Datei enthält ein Paar. So kann man sie nach und nach drucken, wenn das Gewicht steigt.

| Datei | Farbe | Zahl | Material | Zeit ca. | Farbwechsel bei |
| --- | --- | --- | --- | --- | --- |
| `25kg` | Rot | Weiß | 12 g | 0:25 h | 6,4 mm |
| `20kg` (für den ganzen Satz 2× drucken) | Blau | Weiß | 11 g | 0:20 h | 5,4 mm |
| `15kg` | Gelb | Schwarz | 8 g | 0:15 h | 4,4 mm |
| `10kg` | Grün | Weiß | 6 g | 0:10 h | 3,8 mm |
| `5kg` | Weiß | Schwarz | 4 g | 0:10 h | 3,4 mm |
| `2,5kg` | Rot | Weiß | 3 g | 0:05 h | 2,8 mm |
| `1,25kg` | Grau | Weiß | 2 g | 0:05 h | 2,4 mm |

Zusammen ohne Probe rund 330 g und 11 Stunden. Die Werte stammen aus OrcaSlicer 2.5.4 mit einem einfachen eigenen Profil (PETG, 0,2 mm, 3 Wände, 15 % Füllung), das Profil deines Druckers weicht davon ab.

- 0,4er-Düse, 0,2-mm-Schichten, 3 Wände, 15 % Füllung, **keine Stützen**. Stange und Arme mit 5 Wänden.
- Dübel, Augen, Brauen und Zahlenringe sind klein oder dünn, dafür Brim 3 bis 5 mm einschalten.
- Den Federkamm aus PETG drucken, er muss federn.
- Farbwechsel heißt: im Slicer auf dieser Höhe einen Filamentwechsel einfügen, die letzten 0,6 mm sind nur noch Zahl und „kg“. Ohne ihn sieht man die Zahl nur als Relief.

## Zusammenbauen

Alles erst ohne Kleber zusammenstecken. Dübel: Ø 4 mm in Löchern Ø 4,25 mm.

1. Rücken und Bauch mit 2 Dübeln, Kopf und Gesicht mit 2 Dübeln verkleben.
2. Augen, Brauen und Nase einsetzen, die inneren Enden der Brauen zeigen nach unten. Ohreinlagen in die Ohren und die Ohren in die Mulden am Kopf kleben.
3. Kopf mit 2 Dübeln an den Körper, Füße mit je 1, Arme mit je 2 Dübeln. Die Klammern der Arme zeigen nach oben.
4. Bank in die Schlitze im Sockel stecken, den Hamster mit 2 Dübeln auf die Bank setzen, die Handtuchrolle unter den Kopf kleben.
5. „kg“-Schild in die Vertiefung rechts im Rahmen kleben. Zahlenringe auf die Radkerne schieben und mit wenig Kleber sichern. Der schmale Abstandsring am Kern zeigt beim fertigen Zählwerk nach rechts, die Ziffern stehen dann aufrecht.
6. Räder in den Rahmen legen: Hunderter, Zehner, Einer, Komma. Die Achse von links durchschieben und nur am linken Rahmenloch festkleben, die Räder müssen frei drehen.
7. Federkamm in den schmalen Schlitz im Sockel stecken, dann den Rahmen in seine Nut setzen. Erst festkleben, wenn alle Räder rasten.
8. Stange von oben in die Arme drücken, **nicht kleben**. Scheiben aufschieben, die schwerste zuerst, und mit den Klemmringen sichern.

## Geprüft

Mit `assembly.py ... check` am Modell:

- Alle Netze sind geschlossen und bestehen aus einem Stück, auch die Zahlenringe mit den ausgeschnittenen Ziffern.
- Nirgends stoßen Teile zusammen, weder mit allen Scheiben auf der Stange noch auf den Stiften. Einzige Überschneidung: Die Klemmringe haben absichtlich 0,1 mm Untermaß.
- **Drehen:** In vier Stellungen zwischen zwei Zahlen berühren die Räder weder Rahmen noch Sockel. Der Federkamm biegt sich dabei rechnerisch rund 0,8 mm, seine Federwirkung ist nur überschlagen.
- **Kippen:** Liegen alle Scheiben auf nur einer Seite, rückt der Schwerpunkt rund 12 mm aus der Mitte, die Kante des Sockels ist bei 76 mm.
- Alle Platten lassen sich ohne Fehlermeldung slicen.

**Nicht geprüft:** ob die Stange fest genug in den Armen sitzt, ob die Räder satt rasten und leicht genug drehen, ob die Zahlen auf den kleinen Scheiben lesbar sind und wie es gedruckt aussieht. Die Probe zeigt davon den Sitz der Stange, die kleine Scheibe und ein Zahlenrad, das Rasten erst das fertige Zählwerk.

## Ändern

Alle Maße stehen in `cad/params.py`.

- Stange klemmt oder sitzt locker: `CLIP_MOUTH` (Öffnung der Klammer, 6,9 mm)
- Dübel passen nicht: `DOWEL_HOLE`
- Zahlenring geht nicht auf den Kern: `W_GAP`
- Räder rasten zu fest oder zu schwach: `COMB_T` (Dicke des Federkamms, 0,8 mm)

Danach neu bauen, aus dem Ordner `cad`:

```
python build_parts.py <json1> hantel-bank-sockel.sc stl
solidcraft-cli run <json1>
python build_dial.py <json2> zaehlwerk.sc stl
solidcraft-cli run <json2>
blender -b --factory-startup -P build_digits.py -- stl [Schriftdatei]
blender -b --factory-startup -P build_hamster.py -- stl
blender -b --factory-startup -P assembly.py -- stl check
python make_plates.py stl druckplatten
```

Gebaut wurde mit SolidCraft, Blender 5.3 und Python 3.14. Die Ziffern nehmen ohne Angabe Arial Bold aus Windows, unter Linux und macOS den Pfad zu einer fetten TTF-Schrift angeben.

`<json1>` und `<json2>` sind beliebige Zwischendateien, Pfade am besten vollständig angeben. Stange, Scheiben, Bank und Sockel (`cad/hantel-bank-sockel.*`) sowie Rahmen, Radkern, Achse und Federkamm (`cad/zaehlwerk.*`) gibt es auch als SolidCraft-Datei und STEP. Der Hamster und die Zahlenringe existieren nur als Netz. Die einzelnen STL-Dateien in `cad/stl/` sind groß und nicht im Repo.

## Vorbilder und ähnliche Projekte

Eigene Konstruktion, aus anderen Modellen ist nichts übernommen. Die Anregung kam von „Mogu“ von [Brutes Collectibles](https://brutescollectibles.com), einer Verkaufsfigur beim Kreuzheben. Tier, Übung, Gesicht und Scheiben sind hier bewusst anders, und dieses Projekt hat mit der Firma nichts zu tun.

Ähnliche Modelle zum Drucken:

- [Mini Gym Barbell Weight Set – My PR](https://www.printables.com/model/1003638-mini-gym-barbell-weight-set-my-pr)
- [Miniature Bench Press](https://www.printables.com/model/1337441-miniature-bench-press)
- [Powerlifting Total Display](https://makerworld.com/models/1540350)

## Lizenz

[MIT](LICENSE), für die Skripte und die Modelle: nachbauen, ändern und weitergeben ist erlaubt, der Lizenztext muss dabeibleiben. Benutzung auf eigene Gefahr. Die kleinen Scheiben gehören nicht in die Hände von Kleinkindern.
