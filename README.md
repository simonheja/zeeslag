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
  - [Resultaten](#resultaten)
  - [Uitbreiding](#uitbreiding)
  - [Conclusie](#conclusie)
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

<!-- hier moet er nog wat uitbreiding -->

### Welke datasets gebruik we?
<!-- Iets over de gebruikte datasets hier -->

### Welke AI algoritmen heb we gekozen en waarom?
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
....

## Conclusie
...

## Bibliografie
| Naam | Beschrijving | Source |
| --- | --- | --- |
| Startersproject | Basis komt van [NickRaw](https://github.com/NickRaw) | [NickRaw/zeeslag](https://github.com/NickRaw/Zeeslag) |
| Spelregels | De standaardregels van het bordspel | [Zeeslag regels](https://www.spelregels.eu/wp-content/uploads/2021/01/spelregels-zeeslag.pdf) |

## Taakverdeling
| Groepslid | Taak | Datum |
| --- | --- | --- |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | Refactor van het basis startproject | 01/11/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | Voorlopige AI door claude voor werking systeem | 01/11/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | Boilerplate menu window | 21/11/2026 |
| [Simon Moyaert](https://github.com/simonheja) | Meerdere difficulties in AI | 04/12/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | Menu Compleet afgewerkt | 04/12/2026 |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | AI Vs. AI mode | 04/12/2026 |
| [Simon Moyaert](https://github.com/simonheja), [Miel-Villyn](https://github.com/Miel-VIllyn) | Afwerken en controleren van documentatie | ... |
| [Simon Moyaert](https://github.com/simonheja) | Maken van presentatie | ... |


## Major commits
| Groepslid | Commit-hash | Branch | Mededeling |
| --- | --- | --- | --- |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [809bb41d4705959d15a91e1947b5de75ef84fc56](https://github.com/simonheja/zeeslag/tree/809bb41d4705959d15a91e1947b5de75ef84fc56) | `main` | Refactor door claude + default AI |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [0cf378b03e06f8174b02847d470b4ee51f44689d](https://github.com/simonheja/zeeslag/tree/0cf378b03e06f8174b02847d470b4ee51f44689d) | `menu-window` | Menu window code |
| [Miel-Villyn](https://github.com/Miel-VIllyn) | [d59094c19c6d743152c37f94ecb23d2a81635d13](https://github.com/simonheja/zeeslag/tree/d59094c19c6d743152c37f94ecb23d2a81635d13) | `ai-vs-ai` | AI Vs. AI mode |

---
