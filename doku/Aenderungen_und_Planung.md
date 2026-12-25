# Pokémon Gangster Outbreak – Änderungen & Planung

Dec 25, 2026 · @Johannes Purk

## Überblick

Pokémon Gangster Outbreak ist ein ROM-Hack auf Basis von pokeemerald-expansion 1.17.2, gebaut als Feuerrot-Version. Kanto ist nach dem Zusammenbruch in der Hand von Banden aus allen Generationen; du startest bei Giovanni und kämpfst dich durch eine zerstörte Region. Die Spieltexte sind Englisch.

| Punkt | Stand |
| --- | --- |
| Repository | johannespurk-byte/Pokemon-Gangster-Outbreak |
| Branches | master (Standard) und feature/spielerfiguren-gen2-8, beide auf demselben Stand |
| Basis | pokeemerald-expansion 1.17.2 |
| ROM-Datei | Pokemon Gangster Outbreak.gba (aus pokefirered.gba) |
| Interner Titel | GANGSTER OUT |
| Auf dem PC | `./update_und_bauen.sh` holt den Stand und legt die ROM auf den Desktop |
| Download | Vollversion über den Google-Drive-Link auf der Seite Wargun Romhacks; Patch (.bps) erzeugt `./update_und_bauen.sh` mit der originalen FeuerRot-ROM (tools/make\_patch.py) |

Docs und Commit-Nachrichten sind Deutsch.

## Story und Start

Das Spiel beginnt nicht bei Prof. Eich, sondern bei Giovanni: Er hält die Intro-Rede mit Snobilikat und schickt dich als neuen Rekruten los.

1. Intro: Stadtszene mit einer Gang-Reihe statt Gengar gegen Nidorino, Logo „WARGUN PRODUKTION“ mit W-Wappen, eigene Titelmusik durch das ganze Intro.
2. Titelbildschirm: apokalyptische Stadt mit Gangster-Silhouetten, © 2027 WARGUN, kein Glurak-Ruf mehr.
3. Giovannis Rede: Charakter-Baukasten, danach Wahl des Schwierigkeitsgrads; danach reagiert er auf die gewählte Stufe. Bei NEW GAME+ fallen die Steuerungs- und Pikachu-Seiten weg.
4. Start in Giovannis Arena in ROCKET CITY (Vertania) statt im Zimmer in PALLET SLUMS (Alabastia).
5. Starterwahl: Giovanni bietet drei zufällige Pokémon mit Namen und Typen an; das gewählte kann immer vier Attacken.
6. Rivale Silver ersetzt Blau. Er nimmt ein eigenes Zufalls-Pokémon mit Typvorteil, das in allen Rivalenkämpfen mitwächst; nach dem ersten Kampf gibt er dir VMs und 30 Sonderbonbons. Bei NEW GAME+ kommt er schon zum ersten Kampf mit seinem Champion-Team.

## Charakter-Baukasten

In Giovannis Rede baust du deine Figur aus 33 Teilen: Kopf und Outfit sind frei kombinierbar, dazu färbst du Haare, Haut, Mütze, Oberteil und Hose um. Die Figur wird zur Laufzeit zusammengesetzt und gilt überall: Oberwelt, Rad, Surfen, Angeln, Trainerkarte und Kampf.

| Bereich | Inhalt |
| --- | --- |
| Helden | Rot, Leaf, Lucas, Lucia, Hilbert, Hilda, Nate, Rosa, Calem, Serena, Elio, Selene, Victor, Gloria |
| Schurken | Rocket-Rüpel m/w, Giovanni, Zyrus, Magma-Rüpel (ORAS, m/w), Marc, Aqua-Rüpel m/w, Adrian, Nezz, Yell-Rüpel m/w, Bromley, Skull-Rüpel, Flordelis, Archer, Galaktik-Rüpel |
| Haarfarben | Original + 11 (Schwarz bis Lila) |
| Hauttöne | Original + 5 |
| Kleidung | Original + 13 Farben für Mütze, Oberteil und Hose |

Das Trainerbild im Kampf folgt dem Outfit und färbt Kopf und Kleidung passend um. Das Rückenbild entsteht direkt aus der eigenen Laufgrafik (3-fach vergrößert), damit es zu jeder Kombination passt. Grafiken und Daten erzeugt `tools/paperdoll/generate.py`; die Spielerfiguren Gen 2 und 4–8 stammen aus Tribunal Arma.

## Schwierigkeit, Level-Cap und Scaling

Vier Schwierigkeitsgrade, gewählt nach dem Baukasten, verändern alle gegnerischen Trainer; auf Boss lässt sich zusätzlich der Nuzlocke-Modus einschalten. Wilde Pokémon bekommen keinen Bonus.

| Stufe | Gegner-Pokémon | Level-Bonus | Top Vier pro Held / Silver |
| --- | --- | --- | --- |
| Recruit | keine DVs, keine EVs, keine Items | +2 | 3 / 5 Pokémon |
| Petty Crook | beste Fähigkeit, sonst wie Recruit | +4 | 4 / 6 |
| Elite Gangster | beste Fähigkeit, perfekte DVs, volle EVs; schaltet den Pokémon-Editor frei | +6 | 5 / 6 |
| Boss | wie Elite Gangster plus passendes Trage-Item | +8 | 6 / 6 |

Der Level-Bonus gilt nicht im allerersten Kampf gegen Silver (außer bei NEW GAME+).

**Level-Cap** – die Grenze hängt von den Orden und vom Schwierigkeitsgrad ab: Recruit beginnt mit 30 vor der ersten Arena, jede höhere Stufe liegt 30 Level darüber, höchstens 100. Darüber gibt es keine Erfahrung mehr, Sonderbonbons wirken nur bis zur Grenze.

| Orden | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Champion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recruit | 30 | 36 | 41 | 47 | 53 | 58 | 63 | 67 | 75 | 100 |
| Petty Crook | 60 | 66 | 71 | 77 | 83 | 88 | 93 | 97 | 100 | 100 |
| Elite Gangster | 90 | 96 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Boss | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |

**Level-Scaling** – normale Trainer heben ihr stärkstes Pokémon auf 2 Level unter deinem stärksten, Silver auf 1 Level darüber, höchstens bis zum Cap. Wilde Pokémon liegen 3 bis 6 Level unter deinem stärksten.

**NEW GAME+** – nach der Ruhmeshalle startest du neu und behältst Team, Boxen, Pokédex, Geld und Items (Basis-Items fallen weg, damit die Story wieder auslöst). Du wählst denselben oder einen höheren Schwierigkeitsgrad. Alle behaltenen Pokémon (Team und Boxen) starten auf dem ersten Level-Cap der gewählten Stufe (Recruit 30, Petty Crook 60, Elite Gangster 90, darüber 100) mit vollen KP; Attacken, DVs, EVs und Wesen bleiben.

**Nuzlocke** – nur auf Boss wählbar (im Menü mit Links/Rechts). Pro Gebiet ist nur die erste wilde Begegnung fangbar, Shinys immer. Besiegte Pokémon sind tot: keine Beleber, und Center, PC, Poké Vial und Heil-Bots heilen sie nicht mehr, auch nicht in der Box.

## Randomizer und Beute

Jeder Spielstand bekommt einen eigenen Zufallsschlüssel: Dieselbe Route und derselbe Trainer liefern darin immer dieselben Pokémon, ein neues Spiel mischt neu.

- **Wilde Pokémon:** aus allen Generationen 1–9, passend zum Level entwickelt; Legendäre erst ab Level 50 und selten. Pokémon-Werte und Entwicklungsmethoden stammen aus Tribunal Arma.
- **Trainer:** zufällige Teams, jeder Trainer hat mindestens 3 Pokémon, jede Route mindestens 5 Trainer. Alle Trainer-Pokémon können vier Attacken (nächste Level-Attacken, dann erlernbare, eigener Typ zuerst). Arena-Bosse behalten ihre festen Teams.
- **Pokémon klauen:** Nach einem Sieg gegen einen normalen Trainer darfst du eins seiner Pokémon behalten. Alte „Bad Eggs“ aus einem früheren Fehler werden beim Laden und Heilen automatisch repariert.
- **Beutetaschen:** Alle Item-Bälle sind Sporttaschen mit Zufallsinhalt, fest pro Tasche und Spielstand. Die Qualität richtet sich nach den Orden beim Öffnen (Heilung, Bälle, Sonderbonbons, Steine, Trage-Items), 12 % enthalten eine zufällige TM. Basis-Items und VMs bleiben unverändert. Dazu liegen 80 zusätzliche Taschen auf Städten und Routen 1–25 (Flags 0x0B0–0x0FF, `tools/apocalypse/loot.py`).

## Arenen, Top Vier und Champion

Die acht Arenen gehören den Schurken-Teams der Generationen 2–8, jede in den Farben ihrer Bande, mit eigenem Rätsel und eigenem Kampfhintergrund. Statt Orden gibt es Gang-Ränge.

| # | Arena | Bande und Boss | Rätsel | Rang nach dem Sieg | Cap danach (Recruit) |
| --- | --- | --- | --- | --- | --- |
| 1 | YELL TOWN | Team Yell: Nezz, mit Rüpelin Marla | Moshpit mit Dreh-Pfeilen | PROSPECT | 36 |
| 2 | SKULL HARBOR | Team Skull: Bromley | Skatepark mit Rampen | RUNNER | 41 |
| 3 | NEO PORT | Neo-Rocket: Archer | Lager mit Kisten-Schaltern und Pfeil-Raum | SOLDIER | 47 |
| 4 | CLASH CITY | Team Aqua und Magma: Adrian und Marc im Doppelkampf, mit Kalle | Strömung und Lava | ENFORCER | 53 |
| 5 | PLASMA CITY | Neo-Team-Plasma: G-Cis | Eisburg mit Rutsch-Rätsel | HITMAN | 58 |
| 6 | FLARE CITY | Team Flare: Flordelis | Laufsteg mit Förderbändern und Teleportern | CAPO | 63 |
| 7 | GALAXY ISLE | Team Galaktik: Zyrus | Warp-Labor statt Quiz | UNDERBOSS | 67 |
| 8 | ROCKET CITY | Team Rocket: Giovanni | Rocket-Versteck als Dreh-Pfeil-Labyrinth | KINGPIN | 75 |

Die Rätsel erzeugt `tools/apocalypse/gyms.py`; ein Löser prüft, dass jede Arena lösbar ist, kein Pfeil im Kreis führt und besiegte Trainer den Weg nicht versperren. In Arenen behalten Trainer ihre geprüfte Sichtweite.

**Belohnungen** – die Arenaleiter geben neben ihrer TM die Kampf-Gimmicks in der Reihenfolge der Generationen: Orden 2 (SKULL HARBOR) den **Mega-Ring**, Orden 4 (CLASH CITY) den **Z-Kraftring** mit Normium, Feurium, Aquium, Voltium und Florium Z, Orden 6 (FLARE CITY) den **Tera-Orb**. Der Tera-Orb bleibt immer geladen. Wer den Orden schon hat, bekommt das Item beim nächsten Ansprechen des Leiters.

**Silver in PALLET SLUMS** – fordert nach jedem neuen Orden zur Revanche und gibt danach die VMs, die zu den Orden passen.

**Top Vier** – jeder Raum ist ein Doppelkampf gegen ein Heldenpaar mit Pokémon seiner Heimatregion; das Partner-Pokémon kommt zuletzt, auf Boss bringt jeder ein Legendäres mit.

| Raum | Gegner | Region | Partner-Pokémon | Legendäre auf Boss |
| --- | --- | --- | --- | --- |
| 1 | Ethan und Lyra | Johto | Tornupto, Meganie | Ho-Oh, Lugia |
| 2 | Lucas und Lucia | Sinnoh | Panferno, Impoleon | Dialga, Palkia |
| 3 | Hilbert und Hilda | Einall | Admurai, Serpiroyal | Reshiram, Zekrom |
| 4 | Victor und Gloria | Galar | Liberlo, Gortrom | Zacian, Zamazenta |
| Champion | Silver | alle Regionen | sein eigener Zufallspartner | Mewtu |

Basis-Level ist 66 (Raum 1: 62 bis Raum 4: 65, Silver 66) plus der Level-Bonus der Schwierigkeit; die Revanche nach dem Titel rechnet mit 75. Die Teams nutzen die besten Attacken pro Typ (ab Elite Gangster auch TMs), Tsitrubeeren ab Petty Crook, passende Items ab Elite Gangster und 1–4 Top-Genesungen.

Nach dem Titel empfängt dich Giovanni statt Prof. Eich im Champion-Raum und in der Ruhmeshalle.

## Apokalypse-Look

Ganz Kanto sieht verwüstet aus. Alle Werkzeuge liegen in `tools/apocalypse/` und starten immer von den Originaldateien, lassen sich also beliebig oft neu ausführen.

| Bereich | Was sich ändert | Werkzeug |
| --- | --- | --- |
| Tilesets | alle Kanto-Tilesets in staubige, ausgeblichene Farben umgefärbt | recolor.py |
| Objekte | Wracks, Busse, Barrikaden, Fass-Feuer, Müllsacke, Zelt-Lager, umgestürzte Laternen, tote Bäume, Giftpfützen, Risse, Graffiti | deco.py, place.py |
| Gebäude | vernagelte Fenster, Ruß, Graffiti, Dachlöcher, das Rocket-„R“ auf Giovannis Arena | deco.py |
| Natur | Brandzonen mit verkohlten Bäumen und Gras, Brandflecken, Unkraut auf Straßen | deco.py, place.py |
| Innenräume | Pokémon-Center und Märkte als verwüstete Gang-Räume mit neuer Aufteilung | interiors.py |
| Kampf | eigene Hintergründe und Plattformen, pro Arena in Bandenfarben; dunkle Lebensbalken, goldene Text- und Menübox | battle\_bg.py, ui\_theme.py |
| Menüs | Textboxen, Beutel, Pokédex, Team-Menü, Info-Bildschirm und Trainerkarte im Gang-Look | ui\_theme.py, menu\_theme.py |
| Musik | eigene Titelmusik (G-Funk in d-Moll, 88 BPM), läuft vom Intro bis zum Titelbildschirm | tools/music/gang\_title.py |
| Musik II | 15 neue Stücke: Kampfmusik (wild, Trainer, Arena, Champion), Routen und Städte | tools/music/gang\_music.py |
| Arena-Musik | eigenes Stück pro Arena: Yell Punkrock, Skull Boom-Bap, Neo-Rocket Marsch, Aqua/Magma Tribal, Plasma Kathedrale, Flare Electro-Disco, Galaktik Weltraum-Synth, Giovanni Mafia-Noir | tools/music/gang\_gym\_music.py |
| Häuser | eigene Grundrisse und Banden-Deko für alle Stadthäuser, PALLET SLUMS als Verstecke von Silvers Crew, Museum in YELL TOWN mit Fossil-Schwarzmarkt (alle elf Fossilien aus Gen 1–6, 5.000–8.000 ¥) | town\_rooms.py |
| Sevii-Inseln | Fässer, Feuerfässer, Reifen, Müll, Schutt, Sandsäcke, Wracks, Lager, tote Bäume, Brandflecken und Giftpfützen auf Erde und Sand von 24 Insel-Karten (Legenden-Inseln ausgenommen); 19 zusätzliche Beutetaschen (Flags 0x103–0x115) | sevii\_deco.py |
| Strände | Fässer, Reifen, Müll, Schutt, Sandsäcke, Wracks und Giftpfützen auf dem Sand von Route 19, 20 und 21; drei Beutetaschen auf Route 19 und 20 | beach\_deco.py |
| Enge Städte | Bus, umgekippte Autos, Lager, Schrotthaufen und Masten in GRAVE TOWN, FLARE CITY, CLASH CITY und am Indigo Plateau; Platz durch Tiles ungenutzter Metatiles | tight\_deco.py |
| Texte | fast alle NPC-, Trainer-, Arena- und Liga-Texte im Banden-Stil, inklusive Sevii-Inseln; Hinweise wie Passwörter bleiben | route\_texts.py, route\_texts\_rest.py |

Doppelte Grafik-Tiles der Original-Tilesets werden zusammengelegt; so passen bis zu 6 Bodenarten und rund 60 Deko-Teile in jede Stadt. Feste Objekte werden nur gesetzt, wenn alle Wege verbunden bleiben.

## Ortsnamen

Städte und Höhlen tragen die Namen der Bande, die dort herrscht. Ortsschilder, Karte und alle Texte nutzen die neuen Namen. Der Vertania-Wald bleibt VIRIDIAN FOREST, Hoenns Siegesstraße in Smaragd bleibt unverändert.

| Original | Neuer Name | Bande |
| --- | --- | --- |
| Alabastia | PALLET SLUMS | Silvers Crew |
| Vertania City | ROCKET CITY | Team Rocket |
| Marmoria City | YELL TOWN | Team Yell |
| Azuria City | SKULL HARBOR | Team Skull |
| Orania City | NEO PORT | Neo-Rocket |
| Lavandia | GRAVE TOWN | – |
| Prismania City | CLASH CITY | Team Aqua und Magma |
| Fuchsania City | PLASMA CITY | Neo-Team-Plasma |
| Saffronia City | FLARE CITY | Team Flare |
| Zinnoberinsel | GALAXY ISLE | Team Galaktik |
| Mondberg (Mt. Moon) | YELL MINE | Team Yell |
| Felstunnel | SKULL TUNNEL | Team Skull |
| Azuria-Höhle | SKULL DEN | Team Skull |
| Digdas Höhle | SMUGGLER TUNNEL | Team Rocket |
| Siegesstraße | ROCKET ROAD | Team Rocket |
| Seeschauminseln | PLASMA ISLES | Team Plasma |
| Tunnelpfad | FLARE PASSAGE | Team Flare |
| Glutberg (Mt. Ember) | EMBER DIG | Rocket-Reste |
| Punktloch | SAPPHIRE PIT | Rocket-Reste |
| Eisfallhöhle | POACHER CAVE | Rocket-Reste |

## Höhlen als Banden-Verstecke

Jede Höhle gehört einer Bande und zeigt das mit eigenen Teilen: Kisten mit Bandenzeichen, Zelte und Fässer in Bandenfarben, Boden-Logo, dazu Feuerfässer, Lampen, Loren, Schienen und Stützbalken. Die YELL MINE ist von Hand gestaltet, alle anderen Höhlen bestückt ein Werkzeug automatisch und prüft nach jedem Teil, dass Leitern, Wege, Personen und Items erreichbar bleiben.

| Höhle | Bande | Gestaltung |
| --- | --- | --- |
| YELL MINE 1F (Mt. Moon) | Team Yell | neuer Grundriss aus 15 Säulen/Felsrücken, Vorposten mit Barrikade, Zeltlager, Graffiti |
| YELL MINE B1F | Team Yell | vier neu geformte Gänge als Mondstein-Mine mit Schienen, Loren, Stützbalken |
| YELL MINE B2F | Team Yell | Untergrund-Clubhaus: Bühne mit Boxen und Mikro, Moshpit-Logo, Merch-Stand, Fossil-Lager mit zwei zufälligen Fossilien pro Spielstand (aus elf Arten von Helix bis Segel-Fossil); das Labor auf GALAXY ISLE belebt alle elf |
| SKULL TUNNEL (Felstunnel), SKULL DEN (Azuria-Höhle) | Team Skull | Lager, Totenkopf-Graffiti, Kistenstapel |
| SMUGGLER TUNNEL (Digdas Höhle), ROCKET ROAD (Siegesstraße) | Team Rocket | Schmuggel-Lager mit Rocket-Kisten und R-Logo |
| PLASMA ISLES (Seeschauminseln) | Team Plasma | Lager mit blauem Schild-Logo |
| FLARE PASSAGE (Tunnelpfad) | Team Flare | Lager mit Flammen-Logo |
| EMBER DIG (Mt. Ember), SAPPHIRE PIT (Punktloch), POACHER CAVE (Eisfallhöhle), Wechselhöhle, Verlorene Höhle (Eingang) | Rocket-Reste | Lager und Kistenstapel |

Werkzeuge: `tools/apocalypse/mtmoon.py`, `cave_deco.py` (Teile und Paletten), `cave_gangs.py` (Platzierung). EMBER DIG und SAPPHIRE PIT haben keine freie Palette und nutzen die passendste vorhandene, dort gibt es keine Logos. Leer bleiben Karten ohne passende Bodenfläche, etwa die Räume der Verlorenen Höhle.

## Komfort und Tempo

- **Laufen und Rennen:** Gehen ist so schnell wie früher Rennen, Rennen so schnell wie das Eilrad.
- **Trainer:** sehen in alle vier Richtungen, normale Trainer 7 Felder weit.
- **Kämpfe:** Kampftexte erscheinen sofort, Animationen laufen schneller (beides wie in Tribunal Arma).
- **Poké Vial und Auto-Schutz:** heilen bzw. halten wilde Pokémon fern, mit 1 Ladung plus einer pro Orden; die Heilungsbots laden sie wieder auf.
- **Heilungsbots und Automaten:** ersetzen Schwester Joy und die Verkäufer. Nach einem Blackout stehst du direkt vor dem Heilungsbot.
- **Märkte:** eigenes Sortiment pro Gang-Rang, bessere Ware ersetzt alte (ab ENFORCER Spezialbälle, ab HITMAN Trage-Items, ab UNDERBOSS Vitamine und Wahl-Items, KINGPIN Sonderbonbons, AP-Max, Fähigkeitskapsel, Kronkorken). Entwicklungs-Items kommen mit jedem Rang dazu: PROSPECT die fünf Kanto-Steine, RUNNER Sonnen- und Ovaler Stein, Linkkabel, King-Stein, Metallmantel, SOLDIER Funkel-, Finster-, Leucht- und Eisstein, Up-Grade, Drachenhaut, Abysszahn und -platte, ENFORCER Dubiosdisc, Schützer, Stromisierer, Magmaisierer, Düsterumhang, Scharfklaue, Scharfzahn, Schönschuppe, HITMAN Duftbeutel, Sahnehäubchen, Äpfel, Kannen und alle sieben Sahne-Deko, CAPO Galarnuss-Reif und -Kranz, Schwarzaugit, Torfblock, Glücks- und Fluchrüstung, UNDERBOSS Sirupapfel, Metalllegierung, beide Teeschalen, KINGPIN die beiden Schriftrollen. Spätestens als KINGPIN gibt es also jedes Entwicklungs-Item im Laden. Ab RUNNER (mit dem Mega-Ring) kommen pro Rang 5–7 Mega-Steine dazu, je 10.000 ¥: RUNNER Bisaflor, Glurak X/Y, Turtok, Tauboss; SOLDIER Bibor, Simsala, Gengar, Garados, Aerodactyl; ENFORCER Kangama, Pinsir, Lahmus, Ampharos, Scherox; HITMAN Skaraborn, Despotar, Stahlos, Hundemon, Gewaldro, Lohgock, Sumpex; CAPO Guardevoir, Flunkifer, Stolloss, Voltenso, Brutalanda, Metagross; UNDERBOSS Knakrack, Lucario, Schlapor, Rexblisar, Galagladi; KINGPIN Pixi, Dragoran, Quajutsu, Stalobor, Raichu X/Y. Die Mega-Steine der Legendären gibt es weiter nur im Casino. Ab ENFORCER (mit dem Z-Ring und den fünf Start-Kristallen) kommen die übrigen Z-Kristalle dazu, je 8.000 ¥: ENFORCER Eis, Kampf, Flug, Käfer; HITMAN Gift, Boden, Gestein, Psycho, Pikachu, Evoli; CAPO Geist, Unlicht, Stahl, Fee, Relaxo, Alola-Raichu; UNDERBOSS Drache, Silvarro, Fuegro, Primarene, Wolwerock, Mimigma, Grandiras, Pikachu mit Kappe; KINGPIN Mew, Kapu, Solgaleo, Lunala, Marshadow, Ultra-Necrozma.
- **Beutel mit 8 Taschen:** ITEMS, EVO ITEMS (Entwicklungssteine und Tausch-/Trage-Entwicklungs-Items), MEGA STONES, Z-CRYSTALS, POKé BALLS, TMs & HMs, BERRIES, KEY ITEMS. Alte Spielstände sortieren die Items beim Laden automatisch um.
- **VMs ohne Erlernen:** Orden plus VM im Beutel reichen, dann setzt das erste Pokémon die Feldattacke ein; Fliegen und Blitz stehen bei jedem Pokémon im Team-Menü.
- **BOX im Team-Menü:** öffnet den PC direkt aus dem Pokémon-Menü. Die 14 Boxen sind nach Regionen sortiert (KANTO 1/2, JOHTO, HOENN 1/2, SINNOH, UNOVA 1/2, KALOS, ALOLA, GALAR, PALDEA 1/2, MIXED): Gefangene, beim Fang getauschte, geschenkte und geklaute Pokémon sowie STORE/Ablegen landen automatisch in der Box ihrer Region, bei voller Box in MIXED. Regionalformen kommen in die Box ihrer Form-Region (Alola-Knogga nach ALOLA, Galar-Pantimos nach GALAR, Hisui-Formen nach GALAR, Paldea-Formen nach PALDEA). Beim Öffnen und Schließen des PCs werden die Boxen nachsortiert: auch Pokémon, die von Hand in eine falsche Box gelegt oder getauscht wurden, und alte Spielstände landen so in ihrer Regionsbox.
- **Seeschauminseln ohne Felsen-Rätsel:** die Stärke-Felsen liegen von Anfang an an ihrem Ziel, beide Strömungen (B3F und B4F) sind gestoppt; man kommt mit Surfer direkt zu Arktos.
- **Eisfallhöhle (POACHER CAVE) ohne Lorelei-Szene:** Lorelei und die Wilderer sind nicht mehr in der Höhle; ihr Ergebnis gilt sofort (Lorelei zu Hause auf Eiland Vier, Forscher im Ruinental weg).
- **Top Vier immer offen:** nach der Ruhmeshalle sperrt die Wache den Eingang nicht mehr („Lorelei ist nicht da“); Revanche sofort möglich.
- **Ende des Spiels:** Absturz der Ruhmeshalle behoben; Abspann mit eigenen Credits (WARGUN, RHH, pret, Sprite-Künstler, danach gekürzt die wichtigsten Game-Freak-Mitarbeiter), eigener Spielerfigur und Silver statt Red/Blau, ohne Glurak/Bisaflor/Turtok/Pikachu-Szenen; danach direkt das Hauptmenü mit NEW GAME+ ausgewählt.
- **NEW GAME+: Silver mit Champion-Team:** im ersten Kampf in Giovannis Arena tritt Silver mit seinem Champion-Team an, sein Partner ein Level über deinem stärksten Pokémon (plus Schwierigkeits-Bonus).
- **Giovannis Rede passt sich an:** nach der Wahl reagiert er auf die Stufe (und auf Nuzlocke), warnt passend vor Silver und verabschiedet dich je nach Stufe anders; bei NEW GAME+ begrüßt er dich als Rückkehrer, und die Steuerungs- und Pikachu-Infoseiten entfallen.
- **Gehorsam:** alle Pokémon gehorchen immer, auch geklaute; die Level-Caps halten das Spiel fair.
- **Zwei Spielstände:** SAVE A und SAVE B, im Hauptmenü mit Links/Rechts umschalten. Beim Speichern wählst du jedes Mal, in welches Fach; liegt im anderen schon ein Spiel, fragt das Spiel vor dem Überschreiben nach.
- **Bots auf den Routen:** Heil-Bot und Shop-Bot auf 46 Routen, Wäldern und Inseln; der Shop-Bot hat je einen Ball, ein Heil-, ein Entwicklungs- und ein Kampf-Item im Angebot.
- **Preise:** realistische Item-Preise für alle Märkte und Bots.

## Casino CLASH CITY

Im Preisraum gibt es nur noch Legendäre auf Lv. 35, jeweils mit ihrem Mega-Stein. Münzen kosten am Automaten 5 ¥ pro Stück (100 für 500 ¥, 1.000 für 5.000 ¥).

| Theke | Preis | Münzen |
| --- | --- | --- |
| Pokémon | Latias mit Latiasit | 3.500 |
| Pokémon | Latios mit Latiosit | 3.500 |
| Pokémon | Diancie mit Diancit | 5.000 |
| Pokémon | Rayquaza mit Zenitstürmer | 7.500 |
| Pokémon | Mewtu mit Mewtunit Y, dazu Mewtunit X | 9.999 |
| Pokémon (Seite 2) | Heatran mit Heatranit | 5.000 |
| Pokémon (Seite 2) | Zeraora mit Zeraorit | 5.500 |
| Pokémon (Seite 2) | Darkrai mit Darkrait | 7.000 |
| Pokémon (Seite 2) | Magearna mit Magearnit | 7.500 |
| Pokémon (Seite 2) | Zygarde (Optimum-Form) mit Zygardit | 9.000 |
| Pokémon (Seite 3) | Groudon mit Rotem Edelstein | 8.500 |
| Pokémon (Seite 3) | Kyogre mit Blauem Edelstein | 8.500 |
| Pokémon (Seite 3) | AZs Floette (Ewige Blume) mit Floettit | 6.000 |
| Items | Fokusgurt / Überreste / Leben-Orb / Offensivweste / Wahlschal | 2.000 / 2.500 / 3.000 / 3.000 / 3.500 |
| TMs | Eisstrahl, Donnerblitz, Flammenwurf / Psychokinese / Erdbeben | 3.000 / 3.500 / 4.000 |

## Behobene Fehler

| Datum | Fehler | Lösung |
| --- | --- | --- |
| 25.12.2026 | Absturz „Out of sprite slots“ in der Ruhmeshalle, Abspann stürzte bei den Pokémon-Szenen und „THE END“ ab | Ball-Animation bricht bei leerem Team ab; Abspann neu ohne die abstürzenden Szenen, danach Hauptmenü statt Neustart |
| 24.12.2026 | Zelt und Brennfass versperrten in der Siegesstraße 1F den Gang unter der Treppe | Höhlen-Deko darf keinen Bereich mehr abschneiden und keinen Weg um mehr als 2 Schritte verlängern; 8 Höhlen neu dekoriert |
| 04.12.2026 | Absturz „Out of sprite slots“ im Doppelkampf gegen Adrian und Marc (Arena CLASH CITY) | Funken der sich öffnenden Pokébälle belegten fast alle 64 Sprite-Plätze; Partikel lassen jetzt 16 Plätze für Bälle, Lebensbalken und Schatten frei |
| 01.12.2026 | Dach des Kaufhauses in CLASH CITY löste einen Neustart aus | Puffer für den Ortsnamen im Popup war zu klein für „CLASH CITY DEPT. ROOFTOP“; Puffer vergrößert, Name auf „CLASH DEPT.“ gekürzt |
| 24.11.2026 | Oberwelt ruckelte (rund 10 statt 60 Bilder pro Sekunde) | Spielerfigur wird nur noch bei geändertem Aussehen neu gebaut |
| 23.11.2026 | Geklaute Trainer-Pokémon wurden zu Bad Eggs, Heilen stürzte ab | Klauen korrigiert, alte Bad Eggs werden beim Laden und Heilen repariert |
| 23.11.2026 | Nach Blackout falsche Position im Center | Spieler steht wieder vor dem Heilungsbot |
| 22.11.2026 | Trainerkarte stürzte beim Umdrehen ab | Werte der Rückseite bereinigt |
| 22.11.2026 | Pfeile in Giovannis Arena führten im Kreis | Rätsel neu, Generator prüft auf Schleifen |
| 22.11.2026 | CI scheiterte zufällig | Race beim Erzeugen der Kartendaten behoben |

## Offene Planung

- [ ] Patch erstellen und auf der Seite Wargun Romhacks hochladen – Werkzeug fertig: tools/make\_patch.py erzeugt die .bps-Datei aus der eigenen FeuerRot-ROM (USA 1.0), update\_und\_bauen.sh legt sie mit auf den Desktop; fehlt nur noch das Hochladen
- [x] In engen Tilesets (GRAVE TOWN, FLARE CITY, CLASH CITY, Indigo Plateau) fehlen Bus, Lager, umgekippte Autos und Schrotthaufen – erledigt mit tight\_deco.py: Bus, Autos, Lager, Schrott und Masten in GRAVE TOWN, FLARE CITY, CLASH CITY und am Indigo Plateau (ungenutzte Tiles freigemacht). Krater und zweiter Schrotthaufen passen nicht mehr hinein, in FLARE CITY ist kein Platz für den Bus
- [x] Strände von Route 19, 20 und 21 mit Wrack-Teilen, Route 19 und 20 mit zusätzlichen Beutetaschen (beach\_deco.py). Route 17 bleibt mit Absicht ohne Deko und Bots: Auf dem Gefälle des Radwegs würden Bodenteile das Rollen stoppen, und die Tore auf Route 16 und 18 haben Bots.
- [x] Im Intro prüfen, ob noch ein Pokémon-Ruf zu hören ist – erledigt: der letzte Ruf kam vom Porygon im RHH-Intro („Powered by“) und ist entfernt; GF-Logo, Gang-Stadt und Titelbildschirm haben keinen Ruf
- [x] Künstler mehrerer Schurken-Sprites in CREDITS\_GANGSTER\_OUTBREAK.md nachtragen – erledigt: die Künstler sind unbekannt, in den Credits steht „unbekannt (vom User geliefert)“ mit der Bitte, sich zu melden
