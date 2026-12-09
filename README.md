<p align="center">
  <img src="images/Vives_logo.png">
  <img src="images/zeeslag.avif">
</p>

# zeeslag

Project AI Programming: zeeslag

## Groepsleden

- ***[Simon Moyaert](https://github.com/simonheja)***
- ***[Miel Villyn](https://github.com/Miel-VIllyn)***

# Inhoud

- [zeeslag](#zeeslag)
  - [Groepsleden](#groepsleden)
- [Inhoud](#inhoud)
  - [Doelstellingen](#doelstellingen)

    - [Spelregels](#spelregels)
      - [EEN SCHIP TOT ZINKEN BRENGEN](#een-schip-tot-zinken-brengen)
      - [DE HELE VLOOT NAAR DE HAAIEN…](#de-hele-vloot-naar-de-haaien)
      - [HET SPEL](#het-spel)

  - [Probleemstelling](#probleemstelling)

  - [Analyse](#analyse)

    - [Wat zijn vergelijkbare projecten?](#wat-zijn-vergelijkbare-projecten)
    - [Welke datasets gebruik we?](#welke-datasets-gebruik-we)
    - [Welke AI algoritmen hebben we gekozen en waarom?](#welke-ai-algoritmen-hebben-we-gekozen-en-waarom)
    - [Wat zijn relevante tools die we hebben gebruikt?](#wat-zijn-relevante-tools-die-we-hebben-gebruikt)
    - [Op welke target gebeurt de inferentie?](#op-welke-target-gebeurt-de-inferentie)
    - [Beschrijf de hardware die je nodig hebt om te trainen/te inferen.](#beschrijf-de-hardware-die-je-nodig-hebt-om-te-trainente-inferen)
    - [Welke software heb je nodig? Wat is het OS?](#welke-software-heb-je-nodig-wat-is-het-os)
    - [Welke libraries heb we gebruikt?](#welke-libraries-heb-we-gebruikt)
    - [Hoe willen we de software deployen? .exe? Docker? pip python package?](#hoe-willen-we-de-software-deployen-exe-docker-pip-python-package)
    - 

  - [Resultaten](#resultaten)

  - [Uitbreiding](#uitbreiding)

  - [Conclusie](#conclusie)

    - [Miel Villyn](#miel-villyn)

  - [Bibliografie](#bibliografie)

  - [Taakverdeling](#taakverdeling)

  - [Major commits](#major-commits)

## Doelstellingen

In deze opdracht maken wij het bekende spel zeeslag.

De algemene doelstelling van deze opdracht vallen grotendeels samen met de standaardregels van zeeslag.
Maar wij hebben ervoor gekozen om de speler de keuze te geven hoe ze het spel spelen, hiermee bedoelen we dat de speler enkele items van het spel kan veranderen zoals:

- Aantal schepen
- Grote van schepen
- AI-model

De standaardregels zijn dan nog altijd van toepassing.
Deze houden in:

### Spelregels

#### EEN SCHIP TOT ZINKEN BRENGEN

Als alle schepen een donker rode kleur hebben en doorkruist
zijn, dan zinkt het en het niet meer van toepassing.

#### DE HELE VLOOT NAAR DE HAAIEN…

De eerste speler die alle vijandelijke schepen tot
zinken brengt, wint het spel!

#### HET SPEL

1. De spelers mogen nu om de beurt de coördinaten
   noemen van een doelwit - deze coördinaten bestaan
   altijd uit een letter en een getal, b.v. “H10”.
2. De speler die het schot afvuurde, markeert het op zijn
   doelraster; daarbij worden rode pinnetjes gebruikt voor
   Oceaanraster voltreffers en witte pinnetjes voor schoten die misten.

Dit zijn de algemene regels van het klassieke bordspel, meer kan je **[hier](https://www.spelregels.eu/wp-content/uploads/2021/01/spelregels-zeeslag.pdf)** vinden.

## Probleemstelling

- De oorspronkelijke broncode die we hebben gebruik als start is nogal slordig, door gebruik te maken van 1 enkel bestand en een mix van engelse en nederlandse benamingen. Voor dit op te lossen hebben we gebruik gemaakt van [©Claude](https://claude.com) om het volledige starterproject te gaan herschrijven met een duidelijke folderstructuur en leesbare code.
- De originele game heeft geen mogelijkheid om instellingen aan te passen van de game, daarom heeft [Miel-VIllyn](https://github.com/Miel-VIllyn) een start menu aan de applicatie toegevoegd. De spelers kunnen de moeilijkheidsgraad kiezen en het aantal boten die ze gaan gebruiken.
- Er zullen ook meerdere AI-modellen als tegenstander mogelijk zijn om te zien hoe elk model presteert bij deze spelomgeving.
- Er is namelijk een probleem waardoor pygame nog geen support heeft voor nieuwere versies van python dus de benodigede versie van python is `python3.12`.
- Het spel is vooral gericht naar jongvolwassenen, door de nood aan strategiën om de verschillende AI-modellen te verslaan.

## Analyse

### Wat zijn vergelijkbare projecten?

Op github zijn enkele vergelijkbare projecten beschikbaar over vele verschillende programeertalen, eentje hiervan was ons startproject van [NickRaw](https://github.com/NickRaw).

Ons startproject was een zeer algemene versie, het laat de gebruiker toe om met `1v1` te spelen of `1vAI`, maar het staat niet toe om `AI vs AI` te kiezen. dus wij vonden dit een beetje te limiterend. Ook de 1v1 mode was niet de bedoeling van deze opdracht dus hebben we dit volledig weggelaten.
<!-- hier moet er nog wat uitbreiding -->

### Welke datasets gebruik we?
<!-- Iets over de gebruikte datasets hier -->
Voor de models worden geen externe datasets gebruikt. Iedere dataset dat de models gebruiken zijn datasets die de ai zelf opbouwt.

### Welke AI algoritmen hebben we gekozen en waarom?

Voor dit spell hebben we gekozen voor 2 verschillende modellen:

- Een combinatie van BFS en DFS
- Probability density model

Deze 2 ai modellen gebruiken we voor 3 verschillende moelijkheidsgraden:

- Easy (BFS en DFS)
- Normal (Dumb Probability density)
- Hard (Probability density)

Het grootste probleem als we gebruik maakten van 1 soort model, was dat de moelijkheidsgraad vast stond. Van het begin was het al de bedoeling om deze moelijkheidgraad hoger of lager te nemen.
Door 1 model te nemen was het spel te makkelijk of te moeilijk, dus daarom hebben we ervoor gekozen om 3 verschillende modes met een verschillende combo van AI-modellen te gaan gebruiken.

### Wat zijn relevante tools die we hebben gebruikt?

De meest relevante tool dat we hebben gebruikt bij dit project is VSCode voor handmatig de code te gaan aanpassen.

Maar als we praten over AI tools dan is dit zeker en vast [Claude](https://claude.com), we hebben doorheen het project zeer veel ai gebruik vooral om het generen van UI features zoals de window layout van de game.
We hebben ook de volledige code doen herschrijven door claude om het zo orderlijk mogelijk te maken.

We hebben er vooral voor gezorgt dat de code vooral makkelijk te verstaan is zelf zonder het gebruik van AI.

### Op welke target gebeurt de inferentie?
<!-- WHAT??? -->

### Beschrijf de hardware die je nodig hebt om te trainen/te inferen.

Over het algemeen is er geen training van het model nodig doordat het model live de beslissinge neemt, zonder enige training vooraf.

De hardware die we hebben gebruikt is een normale laptop met geen hoge systeemvereisten.
bv.

- CPU: Intel core 5 Ultra
- RAM: 16Gb
- GPU: Intel Core Ultra 200V Series Processors Arc Graphics 130V/140V GPU

### Welke software heb je nodig? Wat is het OS?

De game draait op volgende systemen:

- Windows 11 (Getest)
- Linux (Getest)
- MacOS (Niet Getest)
- POSIX (Niet Getest)

De software die nodig zijn:

- `python3.12`
- `python3.12-venv`
- `python3.12-pip`

### Welke libraries heb we gebruikt?

De gebruikte Libraries zijn:

- pygame
- numpy

### Hoe willen we de software deployen? .exe? Docker? pip python package?

<!-- Goeie vraag -->
Het is de bedoeling dat de code als 1 enkele file kan worden uitgevoerd voor iedere soort os. Hiervoor wordt gebruik gemaakt van `pyinstaller`.

> Voor volgende commando's uit te kunnen voeren moet pyinstaller via `pip` geinstalleerd zijn. Maar omdat er verwacht wordt dat eersta alle packages worden geïnstalleerd met `pip install -r requirements.txt`.

Linux / MacOs
```sh
pyinstaller --clean --noconfirm --onefile --windowed --add-data "assets:assets" main.py
```

Windows
```powershell
pyinstaller --clean --noconfirm --onefile --windowed --add-data "assets;assets" main.py
```

Het is ook mogelijk om het programma uit te voeren met gewoon python:
```sh
python main.py
```
Enkel als je het uivoert met python zelf zijn er nog enkele debug opties. Standaard komt de debug window van de ai enabled.

```text
--no-debug=True # schakel het debug scherm uit
--seed=[int] # je kan een bepaalde gamestate van de ai gaan nabootsen
--turn-delay=[int] # de tijd tussen het overschakelen naar de andere spelen in ms (plaats zeer laag voor snelle demo van AI-Vs-AI)
```

## Resultaten

Zoals we verwacht hadden in het originele idee van hoe de ai models werken, was het de bedoeling dat de models 2 modes hebben: Target en Hunt.

Hiervoor was het dus de bedoeling dat de ai een confidence matrix bijhoud om aan te kunnen tonen welke velden vervolgens de hoogste kans hebben om een schip te bevatten.

<p align="center">
  <img src="images/confidence_matrix.png">
</p>

Bij het afspelen van het programma kunnen we in de debug window het resultaat hiervan zien:

<p align="center">
  <img src="images/AI_Vs_AI_run_results.png">
</p>

Bij een effectieve hit is dan mooi te zien wanneer de ai veranderd van `Target` naar `hunt`:

<p align="center">
  <img src="images/AI_Vs_AI_run_results_hit.png">
</p>

Wanneer we de AI model van de moeilijkheidsgraad `Normal`(tuned down Probability density) tegen de AI van moelijkheidsgraad `Hard`(Probability Density) plaatsen wint de probability density altijd.
maar wanneer we gelijkaardige modellen tegen elkaar zetten is het 50/50.

We zijn dus blij om te zeggen dat we hebben bereikt wat we gepland hadden.

## Uitbreiding

Alle uitbreidingen die we wilden bereiken hebben we kunnen implementeren, deze zijn:
- Verschillende moeilijkheidsgraden
- AI tegen AI
- Custom Ship layout

## Conclusie

De doelstellingen die we hebben gemaakt in het begin hebben we allemaal bereikt. De spelregels zijn zoals het bordspel, de mogelijkheid is er om verschillende schepen toe te voegen.

Voor het grootste deel van het project verliep alles vlot, op het vlak van de code dan.

### Miel Villyn
In het begin van het project zijn we vooral gestart zonder het gebruik van AI voor de code te gaan schrijven, wat ervoor zorgde dat we redelijk wat tijd verloren waren. maar naar het einde to zijn we meer op AI coding agenst beginnen leunen waardoor we het project dantoch nog volledig hebben kunnen afwerken.

Voor het menu scherm was het vooral moeilijk om een duidelijke layout te gaan maken en die layout correct te laten reageren op de muis-events.

### Simon Moyaert
Het originele idee van Zeeslag na te bootsen met AI tegenstanders was een goed idee, maar ik ben toch wel blij dat we ook gekozen hebben om een AI vs. AI modus te maken voor ons project. Het zorgt ervoor dat het project niet te simplistisch is. Het laat ons ook toe om de verschillen aan te tonen van onze gebruikte AI algoritmen, wat volgens mij wel handig is om te kunnen visualiseren.

Het werken aan het project zelf verliep zonder grote problemen, wat voor een fijne samenwerking heeft gezorgd. Het gebruik van AI agents helpt inderdaad met de snelheid van ontwerp en implementatie. Ik kan me voorstellen met een voordeel het zou kunnen zijn binnen een bedrijf in plaats van elke regel code zelf te hoeven schrijven.

## Bibliografie

| Naam            | Beschrijving                                         | Source                                                                                        |
| --------------- | ---------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Startersproject | Basis komt van [NickRaw](https://github.com/NickRaw) | [NickRaw/zeeslag](https://github.com/NickRaw/Zeeslag)                                         |
| Spelregels      | De standaardregels van het bordspel                  | [Zeeslag regels](https://www.spelregels.eu/wp-content/uploads/2021/01/spelregels-zeeslag.pdf) |

## Taakverdeling

| Groepslid                                                                                    | Taak                                           | Datum      |
| -------------------------------------------------------------------------------------------- | ---------------------------------------------- | ---------- |
| [Miel-Villyn](https://github.com/Miel-VIllyn)                                                | Refactor van het basis startproject            | 01/11/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn)                                                | Voorlopige AI door claude voor werking systeem | 01/11/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn)                                                | Boilerplate menu window                        | 21/11/2026 |
| [Simon Moyaert](https://github.com/simonheja)                                                | Meerdere difficulties in AI                    | 04/12/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn)                                                | Menu Compleet afgewerkt                        | 04/12/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn)                                                | AI Vs. AI mode                                 | 04/12/2026 |
| [Simon Moyaert](https://github.com/simonheja)                                                | Maken van presentatie                          | 07/12/2026 |
| [Simon Moyaert](https://github.com/simonheja), [Miel-Villyn](https://github.com/Miel-VIllyn) | Afwerken en controleren van documentatie       | 08/12/2026 |

## Major commits

| Groepslid                                     | Commit-hash                                                                                                                    | Branch        | Mededeling                        |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | ------------- | --------------------------------- |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [809bb41d4705959d15a91e1947b5de75ef84fc56](https://github.com/simonheja/zeeslag/tree/809bb41d4705959d15a91e1947b5de75ef84fc56) | `main`        | Refactor door claude + default AI |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [0cf378b03e06f8174b02847d470b4ee51f44689d](https://github.com/simonheja/zeeslag/tree/0cf378b03e06f8174b02847d470b4ee51f44689d) | `menu-window` | Menu window code                  |
| [Simon Moyaert](https://github.com/simonheja) | ... | `uninformed-search` | Ontwerp van uninformed search algoritmes  |
| [Simon Moyaert](https://github.com/simonheja) | ... | `uninformed-search` | Implementatie van moeilijkheidsgraden  |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [d59094c19c6d743152c37f94ecb23d2a81635d13](https://github.com/simonheja/zeeslag/tree/d59094c19c6d743152c37f94ecb23d2a81635d13) | `ai-vs-ai`    | AI Vs. AI mode                    |

---
