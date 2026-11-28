# Bygg ratten och dockan

Ratten är en trådlös vridratt med en rund pekskärm i mitten och en stor
utskriven ring runt den. Den har eget batteri och laddas i **dockan**, en liten
kloss med en 45°-ficka. Dockan är också **hubben**: XIAO-kortet från Prospectorn
sitter i den, med sin USB-C mot datorn. Tangentbordet, ratten och ljuslisten
pratar alla med dockan, och datorn ser bara ett vanligt USB-tangentbord.

**Läget (2026-11-28):** elektroniken är bestämd, dockan är omritad som hubb, och
**utskriftsfilerna finns** (kapitel 13). Modellen är kontrollerad: inga delar krockar
och pogo-stiften når honan. Inget är utskrivet eller provat än, och **skärmkortets mått
är fortfarande antagna**: mät ditt kort innan du skriver ut ramen och pressplattan.
Monteringen steg för steg finns i kapitel 15.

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
7. [Tryckbrytarna](#7-tryckbrytarna)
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
| ![Ratten](img/hero.png) | ![Ratten i dockan bredvid styrplattan](../img/skrivbordet-hoger.png) |

**Isärtagen, uppifrån och ner.** Så här byggs den: varje del ligger ovanför den den
sitter på. Det gula i mitten är den 8-poliga kontakten med trådarna, som går ner genom
den ihåliga stolpen till basen.

![Ratten isärtagen, med namn på delarna](img/exploded-sv.png)

**Genomskärning:** skärmen överst, ringen på lagret, magneterna i ringens undersida
precis över sensorn, pressplattan på de tre brytarna, och batteriet i botten.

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
- **Tre mikrobrytare** under ringen: tryck ner hela ratten för att klicka.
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
| 2 | GND | Jord: Qwiic, brytarna, pogo − |
| 3 | 3V3 | Matar sensorn och haptikkortet |
| 4 | GPIO44 | Tryckbrytarna |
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
| Stålkulor 3 mm | 220 | | | | **Beställda** |
| Mikrobrytare Omron D2FC-F-7N | 3 | | | 0 | **Har du** |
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

Samma verktyg som för ljuslisten ([lista](../lightbar/README.md#3-verktyg)):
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

LRA:n har två små **kontaktytor**, inga trådar. De är känsliga för värme.

1. [ ] Klipp två tunna trådar (28–30 AWG), 6–8 cm. Förtenna ändarna.
2. [ ] Förtenna LRA:ns två ytor snabbt (1 sekund, lite tenn).
3. [ ] Lägg tråden mot ytan och värm 1 sekund. Låt svalna innan nästa.
4. [ ] Den andra änden till DRV2605L-kortets **motorplattor** (märkta `-` och
   `+`). Polariteten spelar ingen roll för en LRA.
5. [ ] Qwiic-kabeln (100 mm) från TMAG-kortets andra kontakt till DRV2605L-kortet.
   Nu sitter de i kedja: hylslisten → sensorn → haptikkortet.
6. [ ] Svarar inte DRV2605L senare i testet: löd en tråd från kortets `EN` till
   3,3 V.

---

## 7. Tryckbrytarna

Tre Omron D2FC under pressplattan, **parallellt**: ett tryck var som helst på
ratten sluter minst en av dem. Använd bara **COM** och **NO** på varje brytare
(NC lämnas).

1. [ ] Löd en svart tråd från COM till COM till COM (alla tre ihop).
2. [ ] Löd en grå tråd från NO till NO till NO.
3. [ ] Svart → **stift 2** (GND), grå → **stift 4** (GPIO44). Firmware slår på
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

---

## 10. Den 8-poliga kontakten

När bänktesterna fungerar byts lösa Dupont-trådar mot en egen kontakt: 8 stift
från en stiftlist, med alla trådar lödda på. Den sticks i kortets hylslist och
går att dra ut om kortet behöver bytas.

![Den 8-poliga kontakten](img/kontakt-8-pol.svg)

1. [ ] Bryt av **8 stift** från stiftlisten (bryt vid stift 9 med en tång).
2. [ ] Klipp Dupont-ändarna av Qwiic-kabeln och avisolera 3 mm.
3. [ ] Löd varje tråd på den **korta** änden av stiften (den långa änden sticks
   i hylslisten), krympslang över varje lödning:

   | Stift | Trådar |
   |---|---|
   | 1 VBUS | från dioden (randänden) |
   | 2 GND | Qwiic svart + brytarnas COM + pogo − (tvinna ihop alla tre) |
   | 3 3V3 | Qwiic röd |
   | 4 GPIO44 | brytarnas NO |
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
5. [ ] Krympslang över säkringen och skarvarna.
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
- [ ] **Mät skärmkortet** (glasets och kortets diameter, höjden på delarna baktill) och
      rätta `GLASS_D`, `PCB_D`, `PARTS_H` i `knob.py` innan ramen och plattan skrivs ut.
- [ ] Var 8-poliga hylslisten sitter på kortet: modellen gissar (kontakten hänger ner i stolpen).
- [ ] Provutskrifter: ringen på lagret, pressplattan i toppringen (klick + fjädring).
- [ ] Firmware: testprogram för sensorn (steg 5), sedan rattens riktiga program
      och dongeln utan skärm.

*Kopplingsbilderna ritas av `guides/diagrams.py`; ändra där och kör om.*

---

## 13. Skriv ut

Filerna ligger i `3dprints/knob/print/` (de finns på GitHub). Alla skrivs ut **utan stöd**, i det läge
filen redan har. Det enda som "hänger i luften" är taken över fickorna (magneter, TMAG-kortet,
skruvskallarna, stålkulornas kanal): korta broar.

| Fil | Del | Tips |
|---|---|---|
| `knob-tray.stl` | Basen (tråget) | Golv nedåt |
| `knob-top-ring.stl` | Toppringen, **inga hål ovanpå** | Ovansidan mot plattan, klackarna uppåt |
| `knob-mid-frame.stl` | Mellanramen | Platt |
| `knob-press-plate.stl` | Pressplattan + stolpen | Flänsen nedåt |
| `knob-ring.stl` | Ringen | Undersidan nedåt; vit |
| `knob-bezel.stl` | Ramen runt skärmen | Svart |
| `dock.stl` | Dockan | **Upp och ner** (filen ligger så): den sneda fickan blir 45°, som skrivs ut utan stöd |
| `dock-lid.stl` | Dockans lock | Platt |

**Mät skärmkortet innan du skriver ut ramen och plattan:** kortets mått är fortfarande antagna
(glas Ø48, kort Ø46). Passar inte ditt kort, ändra `GLASS_D`/`PCB_D` överst i `knob.py` och kör
`./build.sh`.

### Så sitter allt fast

Inga skruvar syns: ratten skruvas ihop underifrån och fötterna sitter över skruvskallarna.

| Del | Hur den sitter |
|---|---|
| Toppringen | 4 skruvar M3 × 16 **underifrån**, genom basens hörn och mellanramen, in i gänginsatser i toppringens klackar. Fötterna sätts över skallarna |
| Mellanramen | Klämd i hörnen mellan basens och toppringens klackar (skruvarna går igenom den) |
| Pressplattan | Hålls fast av toppringen: dess fläns ligger under ringen. Brytarna trycker den uppåt |
| Batteriet | Dubbelhäftande tejp mot golvet; mellanramen ligger 0,9 mm ovanför, så det kan inte röra sig |
| Mikrobrytarna | I sina ramar på mellanramen, stiften genom slitsarna och lödda. En droppe CA-lim om de glappar |
| DRV2605L | Dubbelhäftande skumtejp i sin grunda ficka på mellanramen |
| TMAG5273 | Dubbelhäftande skumtejp, **baksidan** mot pressplattans undersida i sin grunda ficka (komponenterna nedåt). Fickan håller den i rätt läge under magnetbanan |
| LRA:n | En droppe CA-lim (eller dess egen tejp) i sin runda ficka under pressplattan |
| Pogo-honan + 2 magneter | Pressas in i sina fickor i bottnen, en droppe CA-lim |
| Dioden | Sitter på trådarna, under krympslang; en bit tejp mot golvet |
| Skärmkortet | Vilar på ramens kant inuti; några punkter varmlim (eller silikon) i kanten så det går att ta loss |
| Ramen runt skärmen | CA-lim mot stolpens topp |
| Ringen | Lagret pressas in i ringen och på stolpen (pressfit); magneter och stålkulor limmas |
| **Dockan:** XIAO:n | Ligger i sin ficka **på locket**: locket håller den, fickans väggar tar emot när du sätter i och drar ur kabeln. Inget lim |
| Dockan: säkringen | I spåret, under locket |
| Dockan: lock | 2 skruvar M3 × 6 i gänginsatser, under de bakre fötterna |
| Dockan: pogo-hanen + 2 magneter | Pressas in i den sneda ytan, en droppe CA-lim |

## 14. Elektroniken på plats

Så sitter korten och trådarna när allt är ihop. TMAG-kortet limmas med **baksidan mot
pressplattans undersida** (chip och Qwiic-uttag nedåt), DRV2605L ligger i sin ficka på
mellanramen, och de kopplas i kedja: kontakten → Qwiic-kabel 1 → TMAG → Qwiic-kabel 2 → DRV.

![Elektroniken på plats, med namn](img/electronics-sv.png)

![Elektroniken uppifrån](img/electronics-top-sv.png)

## 15. Montera ratten, steg för steg

Delarna som svävar i bilden är de du sätter i just då, och de kommer från det hållet.

1. [ ] **Basen underifrån:** tryck in de två magneterna (10 × 1,6, rätt pol: de ska dra till sig
   dockans) och pogo-honan, en droppe CA-lim.
   ![Steg 1](img/steg-01.png)
2. [ ] **I basen:** dioden och laddtrådarna på pogo-honan (kapitel 8), batteriet på golvet med
   långsidan i sidled (dubbelhäftande), USB-C-förlängningen om du vill ha den.
   ![Steg 2](img/steg-02.png)
3. [ ] **Mellanramen:** brytarna i sina ramar, **stiften ner genom slitsarna**. DRV2605L i fickan
   (tejp). Löd COM- och NO-trådarna under ramen, där stiften sticker ut bredvid batteriet.
   ![Steg 3](img/steg-03.png)
4. [ ] **Mellanramen ner i basen** på hörnklackarna. Trådarna upp genom hålet i mitten.
   ![Steg 4](img/steg-04.png)
5. [ ] **Pressplattans undersida:** TMAG-kortet i den grunda fickan (baksidan mot plattan, tejp),
   LRA:n i den runda fickan.
   ![Steg 5](img/steg-05.png)
6. [ ] **Pressplattan** på brytarna. Koppla Qwiic-kablarna (kontakten → TMAG → DRV), INT-tråden,
   LRA-trådarna. Alla trådar till kortet går upp genom stolpen.
   ![Steg 6](img/steg-06.png)
7. [ ] **Toppringen, underifrån:** smält in de 4 gänginsatserna i klackarnas ändar med lödpennan
   (rakt, långsamt, tills de ligger jäms).
   ![Steg 7](img/steg-07.png)
8. [ ] **Toppringen på:** över plattan, klackarna ner på mellanramens hörn.
   ![Steg 8](img/steg-08.png)
9. [ ] **Skruvarna underifrån:** vänd ratten, 4 skruvar M3 × 16 genom hörnen. Dra lagom: plast.
   Tryck på plattan: den ska klicka och fjädra tillbaka. **Fötterna** över skruvskallarna.
   ![Steg 9](img/steg-09.png)
10. [ ] **Ringen, underifrån:** tryck in lagret (6810-ZZ) till kanten, de 24 magneterna **växelvis
    N och S** (testa varje mot grannen: de ska dra till sig varandra sidledes), häll i stålkulorna i
    kanalen och fäst med epoxi.
    ![Steg 10](img/steg-10.png)
11. [ ] **Ringen på stolpen:** lagrets innerring trycks på stolpen. Snurra: den ska gå lätt.
    ![Steg 11](img/steg-11.png)
12. [ ] **Skärmen:** 8-poliga kontakten i kortets hylslist (kapitel 10), batteriet i kortets
    batterikontakt, kortet i ramen, ramen på stolpen (lim).
    ![Steg 12](img/steg-12.png)

### Dockan

1. [ ] **Underifrån:** smält in de 2 gänginsatserna. XIAO:n i fickan, komponenterna uppåt och
   USB-C:n mot hålet i bakväggen. Säkringen och trådarna i spåret (kapitel 11).
   ![Dockan steg 1](img/dock-steg-01.png)
2. [ ] **Locket:** 2 skruvar M3 × 6, sedan de 4 fötterna (de bakre över skruvarna).
   ![Dockan steg 2](img/dock-steg-02.png)
3. [ ] **Den sneda ytan:** pogo-hanen i sin ficka (stiften utåt) och magneterna, en droppe CA-lim.
   Testa först att magneterna **drar till sig** rattens.
   ![Dockan steg 3](img/dock-steg-03.png)
