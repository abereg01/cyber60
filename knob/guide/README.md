# Bygg ratten och dockan

Ratten är en trådlös vridratt med en rund pekskärm i mitten och en stor
utskriven ring runt den. Den har eget batteri och laddas i **dockan**, en liten
kloss med en 45°-ficka. Dockan är också **hubben**: XIAO-kortet från Prospectorn
sitter i den, med sin USB-C mot datorn. Tangentbordet, ratten och ljuslisten
pratar alla med dockan, och datorn ser bara ett vanligt USB-tangentbord.

**Läget (2026-12-03): version 2.** Allt du hittade i första provutskriften är åtgärdat
(kapitel 13), tryckmekaniken är ny (kapitel 7), och skärmkortets mått kommer nu från
Waveshares ritning. Modellen är kontrollerad: inga delar krockar. Köp en
stoppskruv M3 × 5 och 5-minutersepoxi innan du monterar (kapitel 2). Monteringen steg
för steg finns i kapitel 15.

![Ratten i dockan](img/hero-dock.png)

---

## Innehåll

0. [Så ser den ut](#0-så-ser-den-ut)
1. [Så hänger det ihop](#1-så-hänger-det-ihop)
2. [Delar](#2-delar)
3. [Verktyg och säkerhet](#3-verktyg-och-säkerhet)
4. [Kontrollera skärmkortet](#4-kontrollera-skärmkortet)
5. [Bänktest: sensorn och en magnet](#5-bänktest-sensorn-och-en-magnet)
6. [Haptiken: DRV2605L och LRA](#6-haptiken-drv2605l-och-lra)
7. [Tryckbrytaren](#7-tryckbrytaren)
8. [Laddningen: pogo och diod](#8-laddningen-pogo-och-diod)
9. [Batteriet](#9-batteriet)
10. [Den 8-poliga kontakten](#10-den-8-poliga-kontakten)
11. [Dockan](#11-dockan)
12. [Det som återstår](#12-det-som-återstår)
13. [Skriv ut](#13-skriv-ut)
14. [Elektroniken på plats](#14-elektroniken-på-plats)
15. [Montera ratten, steg för steg](#15-montera-ratten-steg-för-steg)

---

## 0. Så ser den ut

Bilderna är ritade från modellen, så måtten stämmer med det som ska skrivas ut.

| Ratten på bordet | I dockan, på skrivbordet |
|---|---|
| ![Ratten](img/hero.png) | ![Ratten i dockan bredvid styrplattan](../../tools/scene/img/skrivbordet-hoger.png) |

**Isärtagen, uppifrån och ner.** Så här byggs den: varje del ligger ovanför den den
sitter på. Det gula i mitten är den 8-poliga kontakten med trådarna, som går ner genom
den ihåliga stolpen till basen.

![Ratten isärtagen, med namn på delarna](img/exploded-sv.png)

**Genomskärning:** skärmen överst, ringen på lagret, magneterna i ringens undersida
precis över sensorn, pressplattan på fjädrar med brytaren i mitten, och batteriet
i botten.

![Ratten i genomskärning](img/cutaway.png)

**Undersidan:** de två magneterna (10 × 1,6) och pogo-honan sitter jäms med botten,
nära framkanten. Fötterna i hörnen.

![Rattens undersida: två magneter, pogo-honan och fyra fötter](img/bottom.png)

**Dockan** är hubben: XIAO:n ligger i ett fack som är öppet nedåt, med USB-C:n genom
bakväggen. Pogo-hanen sitter i den sneda ytan där ratten vilar, två magneter strax
under ytan, och polyswitchen i spåret mellan XIAO:n och stiften.

![Dockan isärtagen, med namn på delarna](img/dock-exploded-sv.png)

| Dockan bakifrån: USB-C till datorn | Dockan tom, sedd som ovan |
|---|---|
| ![Dockan bakifrån](img/dock-back.png) | ![Den tomma dockan](img/dock-empty.png) |

**I dockan, i genomskärning:** rattens botten vilar på dockans sneda yta. Stiften
trycker mot pogo-honan, magneterna ligger mitt för varandra, och XIAO:n (blå) och
säkringen (gul) ligger i botten av dockan.

![Ratten i dockan, genomskärning](img/docked-cutaway.png)

---

## 1. Så hänger det ihop

![Rattens koppling](img/koppling-ratten.svg)

- **Waveshare ESP32-S3-Touch-AMOLED-1.75** är rattens hjärna och skärm: ESP32-S3
  med Bluetooth, 466 × 466 AMOLED med touch, batteriladdning (AXP2101) och en
  rörelsesensor (QMI8658). På baksidan sitter en **8-polig hylslist**: allt
  annat kopplas dit.
- **TMAG5273** är en 3D-magnetsensor. Den läser vinkeln på de 24 små magneterna i
  ringens undersida: så vet ratten hur mycket du vrider. Inga delar nöts.
- **DRV2605L + LRA** ger klickkänslan: en liten linjär vibrator som "knäpper"
  för varje steg.
- **En mikrobrytare** i mitten, under pressplattan: tryck ner ratten var som helst
  för att klicka. Fjädrarna bär vikten (kapitel 7).
- **Magnetiska pogo-kontakter** i botten laddar ratten när den står i dockan.
  En **diod** ser till att USB-kabelns 5 V aldrig hamnar på de öppna
  kontakterna.
- **LiPo 3000 mAh** i den fyrkantiga basen.

Sensorn och haptikkortet delar en egen I2C-buss på stift 6/7 (GPIO17/18), skild
från kortets egen buss. Det behövs: pekskärmens chip och DRV2605L har samma fasta
adress (0x5A).

**Hylslistens stift** (kontrollerade mot Waveshares egen dokumentation):

| Stift | Namn | Används till |
|---|---|---|
| 1 | VBUS | Laddning in från dockan (via dioden) |
| 2 | GND | Jord: Qwiic, brytaren, pogo − |
| 3 | 3V3 | Matar sensorn och haptikkortet |
| 4 | GPIO44 | Tryckbrytaren |
| 5 | GPIO43 | Används inte |
| 6 | GPIO17 | SDA (Qwiic blå) |
| 7 | GPIO18 | SCL (Qwiic gul) |
| 8 | GPIO16 | Sensorns INT (väcker kortet) |

---

## 2. Delar

**Ratten**

| Del | Antal | Var | Art.nr / sök | ca kr | Läge |
|---|---|---|---|---|---|
| Waveshare ESP32-S3-Touch-AMOLED-1.75, **utan GPS och utan skal** | 1 | Amazon.se (478 kr) eller Electrokit | `B0F7XTJ1ZL` / 41036508 (499 kr, i lager 11-28) | 478–499 | |
| TMAG5273 **A2**, Adafruit, Qwiic | 1 | Electrokit | 41036412 | 92 | |
| Qwiic → 4 st Dupont **hane**, 150 mm | 1 | Electrokit | 41015942 | 15–25 | Till bänktestet, klipps senare |
| Qwiic-kabel 100 mm | 1 | Electrokit | 41032085 | 18 | Sensor → haptikkortet |
| DRV2605L, Adafruit 2305 (Qwiic) | 1 | DigiKey | 1528-1346-ND | — | **Beställd 2026-11-21** |
| LRA Vybronics VG1040003D | 1 | DigiKey | 1670-VG1040003D-ND | — | **Beställd 2026-11-21** |
| Magneter Ø5 × 2 mm N52, axiellt magnetiserade | 24 (+ reserver) | | | | **Beställda: 100 st** (2026-11-28) |
| Kullager 6810-ZZ | 1 | Amazon.se | | 85–169 | ZZ, inte 2RS |
| LiPo ~3000 mAh, högst 8,5 × 60 × 86 mm, **MX1.25-kontakt**, med skyddskrets | 1 | AliExpress | `805080 lipo 3000mAh` | 100–150 | Electrokits 3000 mAh har JST-PH och passar inte direkt |
| Magnet-pogo 2-pol **hona** | 1 | Electrokit | 41035992 | 17 | I rattens botten |
| Diod 1N5819 (Schottky 1 A) | 1 (köp 3) | Electrokit | 41013389 | 0,75 | |
| Stiftlist 2,54 mm 1 × 40 | 1 | Electrokit | 41016411 | 7 | Blir den 8-poliga kontakten |
| Stålkulor 3 mm | 220 | | | | **Beställda**. Ligger nu i en låda i basen (tyngd), inte i ringen |
| Mikrobrytare Omron D2FC-F-7N | **1** | | | 0 | **Har du** (v1 hade 3) |
| Tangentbordsfjädrar (MX) | 6–16 | | | 0 | **Har du**. Se kapitel 7 (sedan 12-10; 7 × 12,5-fjädrarna var för hårda) |
| Stoppskruv M3 × 5 (insex, plan ände) | 1 | Biltema / järnhandel | | 10 | Ställer in klicket |
| 2-komponents epoxi, 5 minuter | 1 | Biltema / Clas Ohlson | | 40 | Lagret i ringen och på stolpen, ramen |
| Silikonfötter Ø12 mm | 4 | Clas Ohlson/Biltema | | 20 | |
| Gänginsatser M3 (för värme), ca Ø4,6 × 5,7 | 4 + 2 | | | 0 | **Har du**: 4 i toppringens klackar, 2 i dockan |
| Skruv M3 × 16, kullrigt huvud | 4 | | | 0 | **Har du**: underifrån, fötterna täcker dem |
| Skruv M3 × 6, kullrigt huvud | 2 | | | 0 | **Har du**: dockans lock, under bakre fötterna |

**Dockan**

| Del | Antal | Var | Art.nr | ca kr | Läge |
|---|---|---|---|---|---|
| XIAO nRF52840 | 1 | från Prospectorn | — | 0 | **Har du** |
| Magnet-pogo 2-pol **hane** (fjädrande) | 1 | Electrokit | 41035991 | 25 | |
| Polyswitch 0,75 A | 1 | Electrokit | 41012197 | 6 | Skyddar datorns USB-port |
| Magneter Ø10 × 1,6 mm | 2 + 2 (dockan + ratten) | | | 0 | **Har du** (10 st). 1,6 mm ryms i rattens 2 mm golv |
| Silikonfötter Ø10 mm | 4 | | | 20 | |

Plus tunn tråd (28–30 AWG) i flera färger och krympslang, som du har.

---

## 3. Verktyg och säkerhet

Samma verktyg som för ljuslisten ([lista](../../lightbar/guide/README.md#3-verktyg)):
lödpenna, tenn, avbitare, multimeter med summer, krympslang, varmlim, CA-lim.

**LiPo-batteriet** är den enda farliga delen:

- **Kortslut aldrig** batteriets trådar. Klipp aldrig båda trådarna samtidigt
  med samma avbitare: klipp en i taget.
- Stick aldrig hål på det, böj det inte och klämm det inte i skalet.
- Ladda det **bara genom kortet** (AXP2101 sköter laddningen).
- Ett batteri som sväller ska tas ur och lämnas på återvinningen.
- Köp ett med **skyddskrets** (PCM): ett litet kort under tejpen vid trådarna.

---

## 4. Kontrollera skärmkortet

Innan något kopplas in:

1. [ ] Sätt USB-C i kortet (från datorn eller en laddare). Skärmen ska visa
   Waveshares demo.
2. [ ] Mät med multimetern i hylslisten (stick in mätspetsarna eller två
   Dupont-trådar):
   - **stift 1 till 2: cirka 5 V** (VBUS)
   - **stift 3 till 2: cirka 3,3 V**
3. [ ] Notera **vilken ände som är stift 1**. Rita en prick med tusch på kortet
   vid stift 1. Resten av guiden utgår från den.
4. [ ] Dra ur USB-C.

---

## 5. Bänktest: sensorn och en magnet

Ingen lödning. Syftet är att se att sensorn svarar och att en magnet ger en
vinkel.

1. [ ] Koppla Qwiic → Dupont hane-kabeln: Qwiic-änden i en av TMAG-kortets
   kontakter, Dupont-stiften i hylslisten:
   - **svart → stift 2** (GND)
   - **röd → stift 3** (3,3 V, **inte** stift 1, som är 5 V)
   - **blå → stift 6** (SDA, GPIO17)
   - **gul → stift 7** (SCL, GPIO18)
2. [ ] En lös Dupont-tråd från TMAG-kortets **INT** till **stift 8** (GPIO16).
   På Adafruit-kortet är INT en platta längs kanten: en kort tråd lödd där
   räcker.
3. [ ] Testprogrammet (läser vinkeln och visar den på skärmen) **är inte skrivet
   än**: det blir första biten firmware när delarna har kommit. Säg till.
4. [ ] När det finns: håll en magnet 1–2 mm över sensorn och vrid den. Vinkeln
   ska gå runt ett varv per magnetpar.

---

## 6. Haptiken: DRV2605L och LRA

> Kapitel 6–11 som film (var varje tråd går, hur den löds, och att allt får plats):
> `video/knob-kablar/` — A *Tråd för tråd*, B *Följ strömmen*, C *Röntgen*. Längderna nedan är
> klipplängder från modellen (`wiring.py`): vägen i ratten plus 10–25 mm slack.

LRA:n har två små **kontaktytor**, inga trådar. De är känsliga för värme.

1. [ ] Klipp två tunna trådar (28–30 AWG), **65 mm** (vägen är 49 mm). Tvinna dem. Förtenna ändarna.
2. [ ] Förtenna LRA:ns två ytor snabbt (1 sekund, lite tenn).
3. [ ] Lägg tråden mot ytan och värm 1 sekund. Låt svalna innan nästa.
4. [ ] Den andra änden ner genom hålet (Ø 3,2 mm) i plattan till DRV2605L-kortets **motorplattor** (märkta `-` och
   `+`). Polariteten spelar ingen roll för en LRA.
5. [ ] Qwiic-kabeln (100 mm) från TMAG-kortets andra kontakt till DRV2605L-kortet.
   Nu sitter de i kedja: hylslisten → sensorn → haptikkortet. Vägen är 80 mm, i en loop bakom
   brytaren: fäst loopen med en droppe varmlim så att den inte ligger mot fjädrarna. 50 mm-kabeln är för kort.
6. [ ] Svarar inte DRV2605L senare i testet: löd en tråd från kortets `EN` till
   3,3 V.

---

## 7. Tryckbrytaren

**Varför bara en nu (v2):** i v1 vilade hela den rörliga delen (ring, lager, skärm, platta,
cirka 140 g) på tre brytare som bara tål 0,4–0,7 N. De var nästan nedtryckta redan i vila,
och när ringen gungade klickade de om varandra: 4–5 klick per tryck. Nu bärs vikten av
**fjädrar** som trycker pressplattans fläns **upp mot toppringen**. Plattan ligger alltså stilla
tills du trycker. **En** Omron D2FC sitter nedsänkt i en ficka mitt i mellanramen, och en
**stoppskruv** i plattan trycker på dess knapp.

Trycker du vid kanten tippar plattan kring flänsens bortre kant, så mitten går ner ändå: ett
tryck var som helst ger **ett** klick. Inga stopp (sedan 12-10): plattan går ner tills brytarens
knapp bottnar, 0,65 mm efter viloläget.

**Kraften ställs med antalet fjädrar** (sedan 12-10). Tangentbordsfjädrar (MX) står i en ring av
16 koppar i mellanramen och trycker mot plattans plana undersida. Kopparna hör ihop **två och två**
(8 par, se bilden): sätt alltid **båda fjädrarna i ett par**. Ringens magneter drar lite i stålet,
och i ett par tar dragen ut varandra, så ringen går jämnt när du snurrar. Sprid paren runt
ratten, till exempel par 1, 2, 5 och 8. **Båda fjädrarna i ett par ska ha samma vikt**; mellan paren
kan du blanda vikter för att finjustera.

Fjädrarna är 14,4 mm långa och 3,85 breda. I ratten står de 10,3 mm långa och trycker ungefär
halva sin vikt (uppskattning). Kraften för ett klick mitt på skärmen:

| Fjädrar | 45 g | 62 g | 80 g |
|---|---|---|---|
| 6 (3 par) | för få | 1,0 N | 1,6 N |
| **8 (4 par, börja här)** | 1,0 N | **1,6 N** | 2,4 N |
| 12 | 1,9 N | 2,9 N | 4,0 N |
| 16 | 2,8 N | 4,1 N | 5,6 N |

Färre än 7 (45 g), 5 (62 g) eller 4 (80 g) bär inte plattan: den glappar. Vid fingergropen krävs
ungefär 55 % av kraften mitt på, vid ringens kant 50 %. Förra versionen gav 4,3 N mitt på.

![Fjäderparen](../img/spring-pairs.png)

1. [ ] Löd en **svart** tråd på brytarens **COM** och en **grå** på **NO** (NC lämnas). **30 AWG**: de går i
   spåret under ramen (1 mm) och upp genom hålet framför brytaren. Klipp COM **65 mm**, NO **60 mm**.
2. [ ] Svart → **stift 2** (GND), grå → **stift 4** (GPIO44). Firmware slår på
   den interna pull-up-resistorn, så inga fler delar behövs.

Varför GPIO44 och inte 43? GPIO43 skickar startmeddelanden när kortet bootar.
En nedtryckt brytare på det stiftet skulle kortsluta en utgång.

---

## 8. Laddningen: pogo och diod

![Rattens undersida](img/bottom.png)

![Dockan](img/dockan.svg)

**I ratten** sitter pogo-**honan** (de platta ytorna), jäms med botten. **I
dockan** sitter **hanen** (fjädrande stift).

1. [ ] **Dioden** 1N5819 har en **ljus rand** i ena änden (katoden). Randen ska
   peka **mot kortet**.
2. [ ] Pogo-honans **+** → diodens ände *utan* rand. Diodens **randände →
   stift 1** (VBUS).
3. [ ] Pogo-honans **−** → **stift 2** (GND).
4. [ ] Krympslang över dioden och skarvarna.
5. [ ] Längder: pogo + → dioden **35 mm**, dioden → stift 1 **80 mm**, pogo − → stift 2 **80 mm**. Trådarna
   går mellan fjäderpar 7 och 8 vid mellanramens främre urtag.

Så fungerar det: dockan ger 5 V, dioden släpper igenom (cirka 4,7 V kommer
fram), och kortets AXP2101 laddar batteriet. Sitter USB-kabeln i ratten
samtidigt spärrar dioden åt andra hållet, så kabelns 5 V hamnar aldrig på de
öppna kontakterna i botten.

**Polariteten:** magneterna i pogo-paret drar bara åt ett håll. Testa paret
innan du limmar: anslut, mät att + i dockan når + i ratten.

---

## 9. Batteriet

1. [ ] **Kontrollera polariteten** innan du kopplar in: säljare koppar
   MX1.25-kontakten åt båda hållen. Mät batteriets kontakt (röd mätsond på den
   tråd som ska vara +) och jämför med **märkningen vid kortets
   batterikontakt** (`+` / `−` eller `BAT+`).
2. [ ] Är den omvänd: flytta stiften i kontakten (lyft den lilla plastfliken med
   en nål och dra ut stiftet), **ett i taget**, eller köp ett annat batteri.
   Löd aldrig om ett batteri som inte har skyddskrets.
3. [ ] Koppla in. Kortet ska starta på batteri utan USB.
4. [ ] **Ledningen behöver vara minst 115 mm** (vägen är 86 mm + 25 mm slack): ut i batteriets vänstra
   ände (antaget: kolla var ditt batteris ledning kommer ut), upp i spalten mellan ramens kant och skalets vägg (0,45 mm kvar till väggen), under plattan och
   upp till kortet. Är den kortare: en MX1.25-förlängning.

---

## 10. Den 8-poliga kontakten

När bänktesterna fungerar byts lösa Dupont-trådar mot en egen kontakt: 8 stift
från en stiftlist, med alla trådar lödda på. Den sticks i kortets hylslist och
går att dra ut om kortet behöver bytas.

![Den 8-poliga kontakten](img/kontakt-8-pol.svg)

1. [ ] Bryt av **8 stift** från stiftlisten (bryt vid stift 9 med en tång).
2. [ ] Klipp Qwiic-kabeln till **80 mm** från TMAG-kontakten (Dupont-ändarna bort) och avisolera 3 mm.
   INT-tråden från TMAG-kortet: **50 mm**. Trådarna till kortet har 20 mm slack: kortet sticks i
   kontakten 15 mm ovanför stolpen och sänks sedan ner.
3. [ ] Löd varje tråd på den **korta** änden av stiften (den långa änden sticks
   i hylslisten), krympslang över varje lödning:

   | Stift | Trådar |
   |---|---|
   | 1 VBUS | från dioden (randänden) |
   | 2 GND | Qwiic svart + brytarens COM + pogo − (tvinna ihop alla tre) |
   | 3 3V3 | Qwiic röd |
   | 4 GPIO44 | brytarens NO |
   | 5 GPIO43 | tomt |
   | 6 GPIO17 | Qwiic blå |
   | 7 GPIO18 | Qwiic gul |
   | 8 GPIO16 | TMAG INT |

4. [ ] **Innan du sticker in den:** mät med USB-C i kortet att stift 1 och 2 på
   kortet ger 5 V. Vänd kontakten så att dess stift 1 hamnar där.
5. [ ] Hylslisten sticker cirka 8 mm upp från kortet. Modellen räknar med 6 mm:
   det kollas när skalet ritas.

---

## 11. Dockan

![Dockan isärtagen](img/dock-exploded-sv.png)

Dockan blir hubben: XIAO:n från Prospectorn kör tangentbordets dongel-firmware
(ZMK), med USB-C mot datorn. Ratten och ljuslisten kopplar upp sig mot den som
"extra halvor" av tangentbordet.

1. [ ] **Ta loss XIAO:n** från Prospector-skärmen (avlöd trådarna, eller dra ur
   den om den sitter i en sockel). Skärmen behövs inte längre.
2. [ ] Sätt USB-C i XIAO:n och **mät 5V till GND: cirka 5 V**. Dra ur.
3. [ ] Löd en röd tråd från **5V** till ena benet på **polyswitchen 0,75 A**,
   och en röd från andra benet till pogo-hanens **+**.
4. [ ] Svart tråd från **GND** till pogo-hanens **−**.
5. [ ] Krympslang över säkringen och skarvarna. Längder: 5V → säkringen **45 mm**, säkringen → pogo + **35 mm**,
   GND → pogo − **55 mm**.
6. [ ] Mät med USB-C i: pogo + till − ska ge 5 V. Kortslut **inte** för att
   testa säkringen.
7. [ ] **I dockan:** pogo-hanen trycks in i fickan i den sneda ytan, stiften utåt
   (en droppe CA-lim). Trådarna går ner genom hålet bakom den till spåret i botten.
   Säkringen ligger i spåret, XIAO:n i facket med USB-C:n mot hålet i bakväggen.
   Fäst XIAO:n med varmlim i kanterna. Magneterna (10 × 1,6) trycks in i sina fickor
   under ytan innan det; testa först att de **drar till sig** rattens magneter (vänd
   annars på dem). Sist fötterna.

Varför säkringen? Pogo-stiften är magnetiska och sitter öppet. Fastnar ett gem
eller en skruv på dem kortsluts datorns USB-port. Säkringen löser ut och
återställer sig själv när det är borta.

**Firmware:** XIAO:n behöver ett nytt bygge av dongeln utan Prospector-skärmen,
och med plats för tre halvor (tangentbordet, ratten, ljuslisten). Det görs i
firmware-steget.

---

## 12. Det som återstår

- [x] Dockan omritad som hubb (XIAO, pogo-hane, magneter 10 × 1,6).
- [x] Utskriftsfiler för ratten och dockan (kapitel 13) och montering steg för steg (kapitel 15).
- [x] Skärmkortets mått från Waveshares ritning (2026-12-03): glas Ø48,96, kort Ø46, hylslisten
      18,68 under mitten, USB-C på baksidan.
- [ ] Mät när kortet kommer: hur höga delarna på baksidan är (`PARTS_H`, antaget 2 mm) och
      USB-C-uttagets höjd (`USB_H`, antaget 3,2).
- [ ] Provutskrift 2: magneter och lager i ringen, plattans glapp, klicket (kraft och ett klick
      per tryck), att ringen går att lyfta i.
- [ ] Firmware: testprogram för sensorn (steg 5), sedan rattens riktiga program
      och dongeln utan skärm.

*Kopplingsbilderna ritas av `tools/diagrams.py`; ändra där och kör om.*

---

## 13. Skriv ut

Filerna ligger i `knob/print/` (de finns på GitHub). Alla skrivs ut **utan stöd**, i det läge
filen redan har.

**Version 2 (2026-12-03).** Allt från den första provutskriften är åtgärdat: tjockare golv, ny
tryckmekanik (kapitel 7), djupa fickor med stift för korten, styrribbor för pressplattan, större hål
för magneterna och lagret, stålkulorna i basen och en ring som limmas ihop till en enhet.

**Krympningen är redan inräknad** i filerna. Din skrivare gör allt cirka 0,6 % för litet i sidled
och hål ytterligare 0,15 mm för små (det mätte du: 5,2 blev för trångt för 5,03-magneterna, 65,1
blev 64,5, och plattans glapp blev större än ritat). Filerna är därför uppskalade 0,6 % i sidled,
och hålen är 0,15 mm större. Skala alltså **inte** filerna, och slå inte på slicerns egen
krymp- eller hålkompensering ("shrinkage compensation", "hole horizontal expansion").

| Fil | Del | Tips |
|---|---|---|
| `knob-tray.stl` | Basen (tråget) | Golv nedåt. 3 mm golv nu |
| `knob-top-ring.stl` | Toppringen, **inga hål ovanpå** | Ovansidan mot plattan, klackarna uppåt |
| `knob-mid-frame.stl` | Mellanramen | Platt. 16 fjäderkoppar, brytarens ficka (tryckpassning) |
| `knob-press-plate.stl` | Pressplattan + stolpen | Flänsen nedåt. 3 små tappar på stolpens topp. **Samma färg som basen** (den syns i springan under ringen) |
| `knob-ring.stl` | Ringens kropp | **Upp och ner** (filen ligger så): skarvytan mot plattan, lagersätet uppåt. Vit |
| `knob-ring-cap.stl` | Ringens topp med fingergropen | **Gropen uppåt**. Variabel lagerhöjd (0,08 mm) för de översta 2,4 mm, annars syns gropen som trappsteg, och **strykning (ironing)** av toppen. Vit |
| `knob-ring-keys.stl` | 4 nycklar till ringens skarv (3 + 1 reserv) | Platt |
| `knob-bezel.stl` | Ramen runt skärmen | Undersidan nedåt. Svart |
| `dock.stl` | Dockan | **Upp och ner** (filen ligger så): den sneda fickan blir 45°, som skrivs ut utan stöd |
| `dock-lid.stl` | Dockans lock | Platt |

**Elefantfot:** ringens kropp och topp limmas mot varandra med ytorna som låg mot plattan. Har din
skrivare elefantfot (första lagret bredare), slå på "elephant foot compensation" (0,2) för de två,
annars syns skarven. Nycklarnas fickor ligger också mot plattan: går en nyckel trögt, skrapa fickans kant med en kniv.

### Så sitter allt fast

Inga skruvar syns: ratten skruvas ihop underifrån och fötterna sitter över skruvskallarna. Allt
ovanför basen limmas till **en enhet**: du ska kunna lyfta hela ratten i ringen.

| Del | Hur den sitter |
|---|---|
| Toppringen | 4 skruvar M3 × 16 **underifrån**, genom basens hörn och mellanramen, in i gänginsatser i toppringens klackar. Fötterna sätts över skallarna |
| Mellanramen | Klämd i hörnen mellan basens och toppringens klackar, 3,5 mm tjock så den inte sviktar under fjädrarna. Den är också lock över stålkulornas låda |
| Pressplattan | Fjädrarna trycker dess fläns **upp mot toppringens undersida**. 6 ribbor i toppringen styr den (0,25 mm spel), så den varken glappar i sidled eller gungar |
| Fjädrarna | Står i 3 mm djupa koppar i mellanramen och trycker mot plattans plana undersida (par 2 och 7 står under plattans gamla koppar; deras koppar i ramen är 1 mm grundare, så alla står lika långa) |
| Mikrobrytaren | I sin 2 mm djupa ficka i mellanramen (tryckpassning), stiften ner genom slitsen och lödda under. **Limmad** (en droppe CA-lim under): inget annat håller den |
| Stoppskruven M3 × 5 | Gängar sig själv i plattans brygga, rakt ovanför brytarens knapp. Gänga upp hålet i steg 5, ställ in i steg 13 |
| DRV2605L | Komponenterna uppåt, helt nedsänkt i mellanramen, på 4 utskrivna stift genom kortets hål. Stiften sticker upp 1,5 mm: smält dem platta med lödpennan (som en nit) |
| TMAG5273 | Helt nedsänkt i en 2 mm djup ficka under pressplattan, på 4 stift. Stiften sticker bara ut 0,4 mm, för lite att smälta: **en droppe CA-lim** på varje stift |
| LRA:n | I sin kopp i stolpens botten (4,5 mm djup), fliken i slitsen. Dess egen tejp, eller en droppe CA-lim i kanten (inte på flikens lödytor) |
| Batteriet | Dubbelhäftande tejp (eller skumtejp) mot golvet, mellan två låga ribbor som hindrar det från att glida i sidled; mellanramen ligger strax ovanför |
| Stålkulorna | I lådan baktill i basen. **Häll epoxi över dem** så den rinner ner mellan kulorna: 220 kulor fyller bara 70 % av lådan, och lösa kulor skramlar när ratten lutar i dockan |
| Pogo-honan + 2 magneter | Pressas in i sina fickor i bottnen, en droppe CA-lim |
| Dioden | Sitter på trådarna, under krympslang; en bit tejp mot golvet |
| Lagret i ringen | Pressas in i ringens säte (8 krossribbor) upp mot kanten, **epoxi** runt ytterringen. Kanten ligger bara mot ytterringens metall |
| Lagret på stolpen | Innerringen **glider** på stolpen (8 ribbor, 0,1 mm spel) ner mot stolpens ansats, **epoxi** på stolpens övre del. Tryck aldrig: kraften skulle gå genom kulorna |
| Ringens topp | 3 utskrivna nycklar i fickor i båda skarvytorna + lim mot kroppen |
| Ramen runt skärmen | **Epoxi bara mot stolpens topp.** Stolpens 3 tappar går upp i 3 spår i ramens undersida, så ramen hamnar centrerad och rätt vriden (den passar bara åt ett håll). Den vilar på lagrets innerring, *ovanpå* lagret, inte i det, och håller lagret och ringen kvar på stolpen |
| Skärmkortet | Vilar på en kant runt om i ramen, 1 mm in under kortet och bredare på 4 ställen (avbruten där kortet har delar vid kanten), glaset i ramens kant, USB-C:n i ramens urtag; några punkter varmlim (eller silikon) i kanten så det går att ta loss |
| **Dockan:** XIAO:n | Ligger i sin ficka **på locket**: locket håller den, fickans väggar tar emot när du sätter i och drar ur kabeln. Inget lim |
| Dockan: säkringen | I spåret, under locket |
| Dockan: lock | 2 skruvar M3 × 6 i gänginsatser, under de bakre fötterna |
| Dockan: pogo-hanen + 2 magneter | Pressas in i den sneda ytan, en droppe CA-lim |

**Aldrig CA-lim nära lagret.** Tunt CA kryper in under skärmarna och låser kulorna. Använd epoxi, och
bara på ytter- och innerringens cylindrar, aldrig på skärmarna (den platta ringen mellan dem).

## 14. Elektroniken på plats

Så sitter korten och trådarna när allt är ihop. TMAG-kortet limmas med **baksidan mot
pressplattans undersida** (chip och Qwiic-uttag nedåt), DRV2605L ligger i sin ficka på
mellanramen, och de kopplas i kedja: kontakten → Qwiic-kabel 1 → TMAG → Qwiic-kabel 2 → DRV.

![Elektroniken på plats, med namn](img/electronics-sv.png)

![Elektroniken uppifrån](img/electronics-top-sv.png)

## 15. Montera ratten, steg för steg

Delarna som svävar i bilden är de du sätter i just då, och de kommer från det hållet. Ha
5-minutersepoxi, lödpenna (för insatser och stift) och en 1,5 mm insexnyckel framme.

1. [ ] **Basen underifrån:** tryck in de två magneterna (10 × 1,6, rätt pol: de ska dra till sig
   dockans) och pogo-honan, en droppe CA-lim.
   ![Steg 1](img/steg-01.png)
2. [ ] **I basen:** dioden och laddtrådarna på pogo-honan (kapitel 8), batteriet på golvet mellan
   de två låga ribborna, långsidan i sidled (dubbelhäftande). **Stålkulorna** i lådan baktill: skaka
   dem plana och häll 5-minutersepoxi över så den rinner ner mellan dem. Låt härda med basen plan. **Valfritt:** ett USB-C-breakoutkort i hålet i bakväggen för att ladda utan dockan
   (5 V → en egen diod 1N5819, randen mot kortet → stift 1, GND → stift 2, precis som pogo-honan).
   ![Steg 2](img/steg-02.png)
3. [ ] **Mellanramen:** brytaren i sin ficka (tryck ner den), **stiften ner genom slitsen**, en droppe CA-lim under;
   löd COM (svart) och NO (grå) underifrån, trådarna i spåret under. DRV2605L på sina 4 stift,
   komponenterna uppåt: tryck ner kortet och smält stiftens toppar platta med lödpennan (låg värme,
   2 sekunder per stift).
   ![Steg 3](img/steg-03.png)
4. [ ] **Mellanramen ner i basen**, på hörnklackarna. Den blir
   lock över stålkulorna. Trådarna upp genom öppningen i mitten.
   ![Steg 4](img/steg-04.png)
5. [ ] **Pressplattans undersida:** TMAG-kortet på sina 4 stift (chip och Qwiic-uttag **nedåt**),
   en droppe CA-lim på varje stift. **Gänga upp stoppskruvens hål** nu, på bänken: skruva in
   stoppskruven genom bryggan med insexnyckeln, hela vägen, och ut igen.
   ![Steg 5](img/steg-05.png)
6. [ ] **Fjädrarna** i mellanramens koppar, parvis (kapitel 7), **pressplattan** ovanpå. LRA:n i koppen i stolpens botten, fliken i slitsen, trådarna ner genom
   hålet bredvid. Skruva in **stoppskruven** några varv i bryggan ovanför brytaren. Koppla
   Qwiic-kablarna (kontakten → TMAG → DRV), INT-tråden och LRA-trådarna. Alla trådar till kortet
   går upp genom stolpen.
   ![Steg 6](img/steg-06.png)
7. [ ] **Toppringen, underifrån:** smält in de 4 gänginsatserna i klackarnas ändar med lödpennan
   (rakt, långsamt, tills de ligger jäms).
   ![Steg 7](img/steg-07.png)
8. [ ] **Toppringen på:** över plattan, klackarna ner på mellanramens hörn. Tryck ner den mot
   fjädrarna och håll den.
   ![Steg 8](img/steg-08.png)
9. [ ] **Skruvarna underifrån:** tejpa fast toppringen mot basen med två bitar maskeringstejp (fjädrarna
   trycker upp den), vänd ratten, 4 skruvar M3 × 16 genom hörnen, korsvis. Ta bort tejpen. Dra lagom: plast. Plattan ska nu sitta stilla mot toppringen, utan glapp i sidled.
   **Fötterna** över skruvskallarna.
   ![Steg 9](img/steg-09.png)
10. [ ] **Ringens kropp, underifrån:** de 24 magneterna **växelvis N och S** (testa varje mot grannen:
    de ska dra till sig varandra sidledes), en droppe CA-lim var. Sedan **lagret** (6810-ZZ): epoxi
    runt sätets vägg, tryck in lagret rakt upp mot kanten, med en platt bit trä över **ytterringen**
    (aldrig på skärmen eller innerringen). Torka bort epoxi som kommit på skärmen.
    ![Steg 10](img/steg-10.png)
11. [ ] **Ringens topp:** 3 nycklar (`knob-ring-keys.stl`) i kroppens fickor, lim på skarvytan,
    toppen på (nycklarna i dess fickor). Kläm med några klädnypor tills limmet härdat.
    ![Steg 11](img/steg-11.png)
12. [ ] **Ringen på stolpen:** prova först torrt: lagret ska **glida** ner på stolpen till ansatsen
    (0,1 mm spel). Tryck aldrig hårt: kraften går genom lagrets kulor ner i mellanramen och batteriet.
    Går det trögt, slipa ribborna på stolpen lätt. Sedan lite epoxi på **stolpens övre halva**
    (aldrig nere vid ansatsen: den ligger 0,6 mm från lagrets nedre skärm), ringen ner. Snurra: den
    ska gå lätt och jämnt.
    ![Steg 12](img/steg-12.png)
13. [ ] **Ställ in klicket** innan ramen och skärmen kommer på, med ringen orörd: skruva **in** stoppskruven genom stolpen med insexnyckeln tills brytaren
    klickar, och sedan **ut ½ varv**. Nu: inget klick i vila, klick efter ca 0,25 mm tryck. Testa mitt på
    stolpen, vid ringens kant runt hela varvet, och snurra ringen: ett klick per tryck, inget klick när
    du snurrar. Klickar den inte vid kanten: ⅛ varv in. Klickar den av sig själv: ⅛ varv ut.
    **Ramen** på stolpen: vrid den tills den faller ner över stolpens **3 tappar**. Den passar bara åt ett
    håll, och då ligger **urtaget i ramens kant över stolpens USB-urtag**. Prova torrt först. Sedan epoxi
    **bara på stolpens topp** under ramen, aldrig på lagret. Tapparna håller den centrerad och på plats
    medan epoxin härdar.
    ![Steg 13](img/steg-13.png)
14. [ ] **Skärmen:** 8-poliga kontakten i kortets hylslist (kapitel 10), batteriet i kortets
    batterikontakt, kortet ner i ramen. Kortets USB-C (på baksidan) ska ner i **urtaget i stolpens topp**:
    USB-C:n i ramens urtag, kortet plant på ramens kant. Några punkter varmlim i kanten.
    Kortets USB-C går inte att nå när ratten är ihop: ratten laddas i dockan (eller via
    breakoutkortet i basens baksida), och för att flasha om kortet lyfter du ur skärmen.
    ![Steg 14](img/steg-14.png)

### Dockan

1. [ ] **Underifrån:** smält in de 2 gänginsatserna. XIAO:n i fickan, komponenterna uppåt och
   USB-C:n mot hålet i bakväggen. Säkringen och trådarna i spåret (kapitel 11).
   ![Dockan steg 1](img/dock-steg-01.png)
2. [ ] **Locket:** 2 skruvar M3 × 6, sedan de 4 fötterna (de bakre över skruvarna).
   ![Dockan steg 2](img/dock-steg-02.png)
3. [ ] **Den sneda ytan:** pogo-hanen i sin ficka (stiften utåt) och magneterna, en droppe CA-lim.
   Testa först att magneterna **drar till sig** rattens.
   ![Dockan steg 3](img/dock-steg-03.png)
