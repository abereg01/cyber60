# Bygg hörlurshängaren (under skrivbordet)

En sluten låda under bordsskivan med en arm under sig som svänger ut hörlurarna
(Sennheiser Momentum 4) när du sätter dig, och tillbaka in under bordet när du
går. Ljuslistens radar bestämmer. **Rör ringen** i bottnens främre högra hörn så
svänger armen för hand (en touch-sensor sitter bakom). Armen sitter på en rotor som
går på **två kullager 608** på en fast **M8-bult**, en liten stegmotor (**28BYJ-48**)
driver den via ett kugghjul, och en **XIAO ESP32C3** lyssnar på ljuslisten över
Bluetooth.

![Armen ute: bygeln hänger fritt framför bordskanten, till höger om dig](img/desk-out.png)

| Ute (du sitter där) | Inne (du har gått) |
|---|---|
| ![Från stolen: hörlurarna hänger vid bordskanten](img/chair-out.png) | ![Från stolen: armen parkerad under bordet, hörlurarna bredvid bordsbenet](img/chair-parked.png) |

**Läget (2026-12-09, version 4, "lådan"):** modellen är klar och kontrollerad i
datorn: inga delar går in i varandra, armen och hörlurarna krockar inte med något
genom hela svängen (kollat var 5:e grad), kuggarna går i varandra, och alla sex
utskrifter ryms på plattan utan stöd. **Firmware 0.2.0** är byggd och testad i
datorn (logiken, med en låtsasarm som tappar steg och knuffas), men har **aldrig
körts på riktiga delar**. Inget är utskrivet eller köpt ännu.

**Från version 3 ("pucken"):** där var hela undersidan en knapp som hängde löst på
tre skruvar (med glapp med flit), och armen gick ut genom en springa strax ovanför
den. Det glappade och armen kunde skrapa. Nu är lådan sluten och botten sitter
fast. Armen sitter **under** lådan på ett eget nav, 1,5 mm under botten, och inget
står still under den. Ett tunt lager (6810) blev två 608 med 18 mm emellan på en
fastspänd bult: armens ände rör sig 0,15 mm, inte millimetrar. Knappen blev en
touch-sensor bakom botten: inget rör sig. Motorn hittar sitt läge på två tappar,
så kuggingreppet behöver inte ställas. **Priset: 47 mm under bordet i stället för
35** (lådan 36, ett mellanrum, armen 9).

**Antaget, mät dina egna:** ULN-kortets storlek (29 × 21 mm, från Electrokits
ritning), bygelns inre radie (~79 mm; bredden 33, tjockleken 19 och 110 mm fram till bak har du mätt) och bordsbenen
(70 mm breda, 72 cm från mitten). Bordsbenen spelar roll: prova svängen i kapitel 8
innan du borrar.

---

## Innehåll

1. [Så fungerar den](#1-så-fungerar-den)
2. [Delar](#2-delar)
3. [Verktyg](#3-verktyg)
4. [Skriv ut](#4-skriv-ut)
5. [Löd trådarna](#5-löd-trådarna)
6. [Flasha och testa på bordet](#6-flasha-och-testa-på-bordet)
7. [Montera](#7-montera)
8. [Skruva upp den under bordet](#8-skruva-upp-den-under-bordet)
9. [Ställ in](#9-ställ-in)
10. [Ljuslisten och ratten](#10-ljuslisten-och-ratten)
11. [Felsökning](#11-felsökning)

---

## 1. Så fungerar den

![Underifrån: lådans botten med de fyra skruvarna, touch-ringen i hörnet, armen på sitt nav](img/below.png)

- **Överdelen** är lådans tak och väggar. Taket ligger mot bordsskivan och två
  **träskruvar 4×20** inifrån håller det där. I taket sitter M8-bultens mutter
  (i en sexkantig ficka på bordssidan), motorns två fästen och Hall-sensorn.
- **Botten** är lådans lock nedåt. En kant på ovansidan går in innanför väggarna
  (0,2 mm spel), så den sitter utan glapp. Fyra **träskruvar 4×50** går upp genom
  dess hörn och överdelens hörntorn in i bordet. Korten ligger i vaggor på botten:
  XIAO:n, motorkortet, touch-sensorn och antennen.
- **Bulten** (M8×35) står still: muttern sitter i taket, huvudet under det nedre
  lagret. Dragen åt blir taket, en krage, lagrens innerringar och en distans mellan
  dem en enda fast stapel.
- **Rotorn** är en utskrift: kugghjulet (52 kuggar) överst och ett rör under det
  med **båda lagersätena**, 18 mm isär. Den svänger på lagrens ytterringar. Röret
  går ner genom ett hål i botten (1,5 mm runt om).
- **Armen** är en egen utskrift, skruvad under rotorrörets ände med tre M3 i
  gängade insatser. Hålen sitter inte jämnt fördelade, så den passar bara på ett
  sätt. Den kan bytas utan att lådan öppnas.
- **Motorn** hänger med axeln **uppåt** i två fästen från taket. En tapp i vart och
  ett av öronens hål bestämmer var den sitter, så avståndet mellan kuggarna är
  fast. **Drevet** (16 kuggar) på axeln driver kugghjulet: 3,25 varv på drevet = ett
  varv på armen. Svängen är 110° och tar cirka 6 sekunder. Motorns växellåda håller
  armen still utan ström, så strömmen slås av mellan rörelserna (inget surr).
- **Magnet + Hall-sensor:** en liten magnet i kugghjulets ovansida hamnar under
  sensorn (i taket) när armen är inne. Varje gång armen åker in nollställs räkningen
  på just den punkten, så tappade steg aldrig samlas på hög.
- **Touch-knappen:** en TTP223B ligger med sin platta sida mot botten, med 1,5 mm
  plast emellan. En ring i bottnens yta visar var. Rör den: ut om armen är inne,
  in om den är ute.
- **Ljuslisten:** dess radar ser om du sitter vid bordet och skickar det i sin
  Bluetooth-annons. Du sätter dig: armen åker ut. Du går: armen åker in. Har du
  rört knappen gäller ditt val tills du går från bordet nästa gång.

Lådan är **113 × 89 mm** och **36 mm** hög, armen under den gör det **47 mm**
under bordsskivan. Navet sitter 12 mm höger om lådans mitt: motorn tar plats till
vänster.

![Från sidan: lådan, armen under den](img/side.png)

![Snitt: motorn och drevet till vänster, kugghjulet överst, bulten genom de två lagren, armen under botten](img/cutaway.png)

![Närbild i snitt: bulten, de två kullagren 608-2RS med distansen emellan, rotorn runt dem och armen under](img/bearings.png)

![Underifrån utan botten: motorn på sina två fästen, drevet, kugghjulet, hörntornen, armen på rotorn](img/gears.png)

![Botten ovanifrån: XIAO:n bak (USB-C mot hålet i bakväggen), motorkortet fram till vänster, antennen fram, touch-sensorn till höger, kanten runt om](img/inside.png)

![Isärplockad i den ordning den sätts ihop: muttern, överdelen, motorn, övre lagret, rotorn, distansen, nedre lagret, brickan, bulten, botten med korten, armen och skruvarna](img/exploded.png)

---

## 2. Delar

**Electrokit** (sök på artikelnumret; priser inkl. moms och lager kollade 2026-12-09):

| Del | Antal | Art.nr | ca kr | Kommentar |
|---|---|---|---|---|
| Stegmotor 28BYJ-48 med drivkort ULN2003A | 1 | 41014801 | 59 | 5 V-versionen. Kortet följer med |
| Kapacitiv touchknapp **TTP223B**, 14 × 14 mm | 1 | 41016201 | 28 | Den utan LED. Från början "momentan, aktiv hög": rör inga byglar |
| Hall-sensor **A3144** (naken, tre ben) | 1 | 41035744 | 11 | Köp gärna 2: den är liten och lätt att tappa. Går på 5 V |
| Seeed XIAO ESP32C3 | 1 | 41024000 | 109 | Antennen (U.FL) följer med i påsen: den **måste** sitta i |
| Skruv PH M3×10 | 2 | 41010773 | 0,75 st | Motorns öron, skär sina egna gängor i fästena |
| Kopplingskabel 10 st hona/hona 15 cm | 1 | 41035553 | 22 | Sex av dem till motorkortet (stiften på kortet) |

Cirka **230 kr** (beställt 2026-12-10).

**Amazon:** kullager **608-2RS** (8 × 22 × 7, gummitätade), ett 20-pack. Det är billiga lager: snurra
några mellan fingrarna och ta de två som går jämnast, utan att skrapa eller hacka. Tvätta **inte** ur fettet:
lite tröghet dämpar motorns glapp.

**Järnhandeln** (Biltema, Clas Ohlson, Bauhaus):

- **Sexkantskruv M8×35**, helgängad (DIN 933), en **mutter M8** och en **bricka M8** (Ø16 × 1,6)
- **Försänkt insex M3×12** (DIN 7991), 3 st: armen
- **Träskruv 4×50 försänkt**, 4 st (hörnen, 14 mm in i skivan) och **4×20 försänkt**, 2 st (taket, 17 mm in)
- Självhäftande **filt**, cirka 1 mm, en bit 50 × 50 mm (filtdynor till möbler duger)

**Har du redan:** tre **gängade insatser M3** (värmeinsatser, från rattens påse), en
magnet **Ø5 × 2 mm**, tunn silikontråd 28–30 AWG, krympslang, snabblim, en bit
dubbelhäftande skumtejp (1 mm), en USB-C-kabel som räcker till grenuttaget under
bordet och en USB-laddare (5 V, 1 A räcker: motorn tar cirka 0,25 A). Filament i
neutrala färger: grått till lådan, vitt PETG till rotorn, armen och drevet.
En **spillbit** trä, minst 20 mm tjock och större än lådan, att provmontera på.

---

## 3. Verktyg

- Lödpenna med fin spets och tenn med flussmedel (lödpennan trycker också i insatserna)
- **Multimeter** med summer
- Avbitare, avisoleringstång, pincett, en liten flacktång
- Stjärnskruvmejsel **PH2** (lång: når upp genom lådan), **2 mm insexnyckel** (M3×12)
- **13 mm** hylsa eller ringnyckel (bulten)
- Ett skruvstycke med mjuka käftar, eller en **hylsa ca 20 mm** som bara tar på
  lagrets ytterring (pressa i lagren)
- Borrmaskin, **3 mm borr** och en bit tejp som djupstopp
- En lång spik eller en syl (märka hålen i bordet genom hörntornen)
- Skjutmått
- En USB-C-**data**kabel för att flasha XIAO:n
- Macen (flasha) och gärna OMV (bygga firmware)

---

## 4. Skriv ut

Filerna ligger i [`headphones/print/`](../print/).
De ligger redan vända som de ska skrivas ut. Bygg om dem med `./build.sh` i
`headphones/` (alla mått står överst i `hanger.py`; kontrollerna hamnar i
`report.json` och ska alla vara 0). Skala inte och lägg inte på krympkompensation:
filerna har redan skrivarens 0,6 % (samma som rattens).

| Fil | Vad | Material, färg | Mått (mm) | Hur |
|---|---|---|---|---|
| `hanger-shell.stl` | Överdelen: tak och väggar | PLA eller PETG, grå | 114 × 90 × 34 | Bordssidan mot plattan, väggarna uppåt. Taket över mutterns ficka är en kort bro |
| `hanger-cover.stl` | Botten med vaggorna | PLA eller PETG, grå | 113 × 89 × 7 | Undersidan mot plattan: det är ytan du ser och rör. Texturerad PEI ger en jämn matt yta |
| `hanger-rotor.stl` | Rotorn: kugghjul och rör med båda lagersätena | **PETG**, vit | 82 × 82 × 35 | Kugghjulets ovansida mot plattan, röret uppåt (filen ligger så) |
| `hanger-arm.stl` | Armen med sadel | **PETG**, vit | 190 × 50 × 14 | Undersidan mot plattan, sadelns kanter uppåt |
| `hanger-pinion.stl` | Drevet | **PETG**, vit | 27 × 27 × 6 | Platt |
| `hanger-spacer.stl` | Distansen mellan lagren | PETG, vit | 12 × 12 × 11 | Stående. Skriv ut den med drevet |

**Inställningar** (0,6 mm munstycke):

- **0,2 mm** lagerhöjd: kuggarna (modul 1,5) blir bättre än med 0,3
- 3 väggar, rotorn och armen **4 väggar**; 25 % fyllning (gyroid)
- Inget stödmaterial
- **PETG till rotorn, armen och drevet:** de bär hörlurarna hela tiden, och PLA
  kryper (sjunker sakta) under konstant last. Drevet nöts mest.

**Kontrollera efter utskrift** (allt torrt, utan lim):

- [ ] Muttern M8 går ner i sin sexkantiga ficka i överdelens bordssida.
- [ ] Bulten går genom distansen och genom hålet i överdelens krage.
- [ ] Lagren går in i rotorns säten med pressen, inte med tummarna (de ska sitta hårt).
      Prova bara det övre en bit: sätt i dem på riktigt i kapitel 7.
- [ ] Bottnens kant glider in innanför överdelens väggar utan att kärva och utan glapp.
- [ ] Armens fördjupning går över rotorrörets ände, och de tre hålen står mitt för
      insatsernas hål i ett läge.
- [ ] Drevet går på motoraxeln: hålet har två plana sidor som axeln, så det
      passar bara på ett sätt (två lägen). Det tar stopp där axelns plana del slutar.
- [ ] Magneten går ner i fickan i kugghjulets ovansida (Ø5, 30 mm från mitten).
- [ ] A3144:an går ner i sitt lilla fyrkantiga hål i takets insida, benen i spåret.
- [ ] Motorns öron går upp på de två tapparna under fästena.

---

## 5. Löd trådarna

![Hela kopplingen](img/koppling-hangare.svg)

Löd trådarna **innan** något monteras. Längderna nedan kommer från modellen, med
lite slack. Hall-sensorns trådar går från taket ner till botten: de är längre, så
att botten kan tas av med allt inkopplat.

| Från | Till | Tråd | Längd |
|---|---|---|---|
| XIAO 5V, GND | motorkortet +, − | hona/hona-kabel, ena kontakten avklippt | 12 cm |
| XIAO D1, D2, D3, D4 | motorkortet IN1, IN2, IN3, IN4 | hona/hona-kabel, ena kontakten avklippt | 11 cm |
| XIAO 5V, GND, D5 | A3144 ben 1, 2, 3 | tunn tråd | 15 cm |
| XIAO 3V3, D10, GND | TTP223B VCC, I/O, GND | tunn tråd | 9 cm |

### 5.1 XIAO:n

1. [ ] Löd trådarna direkt i XIAO:ns hål, **ovanifrån** (komponentsidan). Inga stift:
       kortet ligger i en vagga på botten på två skenor, 2 mm upp. Klipp det som
       sticker ut under kortet jäms med lödpunkten.
2. [ ] Sex hona/hona-kablar: klipp av ena kontakten, skala 3 mm, löd i **5V**, **GND**,
       **D1–D4**. Ta röd till 5V och svart till GND om påsen har dem.
3. [ ] **5V behöver två trådar** (motorkortet, A3144:an) och **GND tre** (motorkortet,
       A3144:an, touch-sensorn). Lägg dem i samma hål, eller löd en kort bit och skarva
       med krympslang.
4. [ ] **3V3** och **D10** till touch-sensorn.
5. [ ] **D0, D8 och D9 lämnas fria:** de styr hur kortet startar.
6. [ ] Antennen: tryck U.FL-kontakten rakt ner på XIAO:ns lilla kontakt tills den klickar.

### 5.2 A3144:an (Hall-sensorn)

1. [ ] Håll den med **textsidan** (den med fasade hörn och tryck) mot dig och benen
       nedåt. Benen från vänster: **1 VCC**, **2 GND**, **3 OUT**.
2. [ ] Löd 5V → **1**, GND → **2**, D5 → **3**. Krympslang på varje ben, så de inte
       når varandra. Kort värme: den är liten.
3. [ ] **5 V, inte 3,3 V:** A3144 vill ha 4,5–24 V. Det är ändå säkert för XIAO:n:
       OUT kan bara dra ner till GND, aldrig upp. XIAO:ns egen pull-up håller D5 på
       3,3 V (firmware slår på den).
4. [ ] **Böj inte benen:** den ligger platt i taket med textsidan nedåt och benen
       rakt ut i spåret.

### 5.3 Touch-sensorn (TTP223B)

1. [ ] Stiftlisten behövs inte: löd trådarna direkt i hålen, från komponentsidan.
       Följ texten på kortet: **VCC** → 3V3, **I/O** → D10, **GND** → GND.
2. [ ] **3,3 V, aldrig 5 V:** dess utgång går rakt in i D10, och XIAO:n tål inte 5 V.
3. [ ] Rör inte byglarna A och B: från början är den "momentan, aktiv hög", vilket
       firmware väntar sig.
4. [ ] Klipp av allt som sticker ut på den **platta** sidan (plattan): den ska ligga
       plant mot botten.

### 5.4 Kolla innan ström

- [ ] Multimetern: ingen kontakt mellan 5V och GND, eller mellan 3V3 och GND, på XIAO:n.

---

## 6. Flasha och testa på bordet

Allt löst på bordet: XIAO:n, motorkortet med motorn, A3144:an och touch-sensorn.
Drevet kan sitta på axeln: då syns det hur axeln vrider sig.

### 6.1 Flasha

Firmware ligger i `headphones/fw/` (PlatformIO). På Macen (repot klonat
från GitHub):

```sh
cd headphones/fw
# Första gången: håll in B (BOOT) på XIAO:n och sätt i USB-C-kabeln, släpp B
pio run -t upload
pio device monitor              # visar loggen; skriv kommandon här (s, o, i, t, h, c)
```

Efter första gången behövs inte B: firmware håller USB-porten igång. På OMV
bygger `headphones/fw-build.sh` samma firmware och kör testerna.

Loggen ska börja med `hanger 0.2.0 28byj48 mac=…` och sedan `homing | …`.

### 6.2 Motorns riktning

Vid start letar den efter magneten genom att svänga armen **inåt**. Utan magnet
letar den i cirka 8 sekunder och säger sedan `LOST`. Det är rätt just nu.

- [ ] Titta på axelns ände (motorn med axeln mot dig) medan den letar: den ska
      vrida sig **medurs**. (Motorn står med axeln uppåt i lådan, så det är åt andra
      hållet mot i version 3.)
- [ ] Moturs? Skriv `c 1100 30 18 7` (flagga 2 = åt andra hållet, ovanpå de
      vanliga 5) och sedan `h` för att leta igen. Kolla att den nu går medurs.

### 6.3 Hall-sensorn

A3144:an reagerar bara på **magnetens sydpol** mot textsidan. Den har ingen
lysdiod: loggen visar vad den ser.

1. [ ] Skriv `s`: utan magnet ska det stå `hall 0`.
2. [ ] Håll magneten 1–2 mm från A3144:ans textsida och skriv `s` igen: `hall 1`.
       Står det fortfarande `hall 0`? Vänd magneten.
3. [ ] **Märk sidan** av magneten som fungerar (spritpenna). Den sidan ska **upp**
       mot sensorn i taket.
4. [ ] `hall 1` utan magnet och `hall 0` med? Då är flagga 4 borta: `c 1100 30 18 5`.

### 6.4 Touch-sensorn

1. [ ] Sätt i USB **utan att röra** sensorn: den mäter sig själv när den får ström.
2. [ ] Rör dess platta sida: `going out` eller `going in` i loggen.
3. [ ] Lägg sensorn platt mot en bit av bottnens utskrift (eller valfri 1,5 mm plast)
       och rör plasten: samma sak. Det är så den sitter.

### 6.5 Hela kedjan

1. [ ] Skriv `h`. Efter `LOST` backar den först en bit utåt (moturs), sedan letar den
       inåt (medurs). Håll magneten (märkta sidan) mot sensorn **när den har vänt**:
       motorn stannar efter ett ögonblick och loggen säger `in`.
2. [ ] Skriv `o`: axeln vrider sig cirka ett varv (armen skulle gå 110°) och loggen
       säger `out`.
3. [ ] Rör touch-sensorn: `going in`. Håll magneten mot sensorn när den har vridit
       sig nästan tillbaka, så hittar den hem (`in`).
4. [ ] Kolla att motorn blir sval: strömmen till spolarna slås av 0,3 s efter
       varje rörelse.
5. [ ] Bluetooth: på Macen, `python3 fw/hanger-ble.py info` och `… state`
       (`pip3 install bleak` en gång).

---

## 7. Montera

Allt utom upphängningen görs på arbetsbänken. Lägg överdelen med **bordssidan
nedåt** på en handduk: lådan är då öppen uppåt, och det som sedan är "upp" under
bordet är ner mot bänken.

**Överdelen**

1. [ ] **Muttern M8** ner i den sexkantiga fickan i bordssidan (vänd överdelen, lägg
       i muttern, vänd tillbaka: den vilar på handduken). Bulten drar den sedan mot
       fickans botten.
2. [ ] **A3144:an** i sitt hål i takets insida (30 mm från navet, mot höger),
       **textsidan ner i hålet**, benen och trådarna i spåret utåt. En droppe
       snabblim i spårets ände. Led trådarna längs väggen.

**Rotorn**

3. [ ] **Magneten** i fickan i kugghjulets ovansida, **märkta sidan uppåt** (mot
       taket). En droppe snabblim.
4. [ ] **Övre lagret** i kugghjulets sida: pressa rakt, bara på **ytterringen**
       (hylsan eller skruvstycket), aldrig på gummitätningen, tills det tar stopp mot den
       sneda kanten.
5. [ ] **Distansen** ner i rörets mitt.
6. [ ] **Nedre lagret** i rörets ände på samma sätt, tills det tar stopp mot kanten
       inne i röret. Distansen ligger nu löst mellan lagren.
7. [ ] **Insatserna:** de tre gängade insatserna i hålen i rörets ände, med
       lödpennan (cirka 230 °C för PETG). Rakt och jäms med änden: armen ligger mot den.

**Rotorn på plats**

8. [ ] Rotorn med **kugghjulet mot taket** över kragen i mitten.
9. [ ] Brickan på bulten, bulten in i rörets ände, genom nedre lagret, distansen,
       övre lagret och kragen, in i muttern. Dra med 13 mm-hylsan tills det tar
       stopp, sedan ett kvarts varv till. Inte hårdare: stapeln är delvis plast.
10. [ ] **Snurra rotorn:** den ska gå lätt och jämnt, utan att vicka. Kärvar den
        efter att bulten dragits? Se kapitel 11 (distansen).

**Motorn**

11. [ ] **Drevet** på axeln, ner tills det tar stopp där de plana sidorna slutar.
        En droppe snabblim.
12. [ ] Motorn med **axeln mot taket**: drevet glider in bredvid kugghjulet, öronen
        på de två tapparna under fästena. Två **M3×10** genom öronen in i fästena
        (de skär sina gängor: dra lugnt, inte för hårt).
13. [ ] Vrid rotorn för hand en bit åt båda hållen: kuggarna ska gå i varandra hela
        vägen, utan att kärva. (Det går trögt: motorns växellåda följer med.)

**Botten**

14. [ ] **XIAO:n** i sin vagga, USB-C bakåt mot hålet i bakväggen.
15. [ ] **Motorkortet** på 1 mm skumtejp mellan sina skenor.
        Motorns kabel i kontakten: den passar bara åt ett håll.
16. [ ] **Touch-sensorn** med platta sidan ner i sin ficka, två droppar snabblim i
        kanterna. **Antennen** i sitt fack.
17. [ ] Koppla ihop enligt kapitel 5. Lägg trådarna längs väggarna: rotorröret
        snurrar mitt i lådan.
18. [ ] Botten på: kanten in innanför väggarna, rotorröret genom hålet, USB-kabeln i
        hålet i bakväggen. Tills lådan sitter under bordet håller du den med tejp
        (hörnskruvarna går in i bordet).

**Armen**

19. [ ] Armen mot rotorrörets ände: den passar bara i ett läge. Tre **M3×12
        försänkta** in i insatserna, 2 mm insex. **Armen sätts på sist och tas av
        först:** bottnens hål är mindre än armens nav.
20. [ ] **Filt** på sadeln.

---

## 8. Skruva upp den under bordet

**Platsen** (bordet 160 × 80 cm, du sitter i mitten): navet **6–10 cm in från
framkanten** och **37 cm från bordets högra kant** (43 cm höger om mitten).
Armen är gjord för 10 cm (bilderna): ute är bygeln då 2,5 cm fri från kanten, inne
sticker inget ut (hörlurarna är som närmast 5,4 cm innanför kanten). Vid 6 cm är
bygeln 6,5 cm fri ute, men inne bara 1,4 cm innanför kanten: **8–10 cm** är bäst.
Lådans framkant hamnar 5,5 cm (vid 10) från bordets framkant och dess högra kant
32,5 cm från bordets högra kant.

![Snett underifrån: armen parkerad under bordet, hörlurarna längre åt höger](img/desk-parked.png)

1. [ ] **Prova svängen innan du borrar.** Armen av, botten av. Skruva fast
       överdelen på spillbiten med de två **4×20** genom taket. Botten på med tejp,
       armen på. Spänn fast spillbiten under bordet på platsen (två tvingar). Lådan
       hänger då en spillbit lägre än sedan, vilket bara gör provet strängare.
       Hörlurarna på, USB i, kör `o` och `i` (eller rör knappen). Inget får ta i:
       bordsben, låda, kabelränna, kablar. Hörlurarna ska komma ut där handen hittar
       dem. Flytta hellre hela lådan än att ändra vinkeln.
2. [ ] Ta ner spillbiten. **Armen av** (tre M3), botten av, de två 4×20 ur.
3. [ ] **Märk hålen:** håll överdelen mot bordet på platsen och tryck spiken eller
       sylen genom takets två skruvhål och de fyra hörntornen in i skivan.
4. [ ] Borra **3 mm**: de två i mitten **18 mm** djupt, de fyra i hörnen **15 mm**.
       Tejp på borret. Skivan är 25 mm: **borra aldrig igenom**.
5. [ ] Överdelen upp med de två **4×20** inifrån. Dra tills taket ligger tätt mot
       skivan och huvudena jäms med taket.
6. [ ] **Botten på:** kanten in, USB-kabeln i hålet, de fyra **4×50** genom hörnen.
       Dra tills botten ligger an, inte hårdare: hörnen är plast.
7. [ ] **Armen på** (tre M3×12) och hörlurarna på sadeln.
8. [ ] USB-kabeln från bakväggen längs skivans undersida till laddaren (kabelklämmor).

---

## 9. Ställ in

Allt går med `fw/hanger-ble.py` från Macen, eller med `c` i loggen
(`pio device monitor`). Inställningarna sparas i XIAO:n.

```sh
python3 hanger-ble.py config                  # visa: out 110°, park 3°, 18 °/s, flags 5
python3 hanger-ble.py config 110 3 18 5       # ändra: ut-vinkel, parkering, fart, flaggor
```

- **Ut-vinkeln** (110°): ändras den medan armen är ute åker armen dit direkt. Justera
  tills hörlurarna hänger där du vill ha dem. 10–114° (firmware stoppar där).
- **Parkering** (3°): hur långt armen går förbi punkten där Hall-sensorn slår om. Mer
  = längre in. Ändra den bara några grader.
- **Fart** (18 °/s, svängen tar 6 s): 10 är lugnt, 25 är vad motorn klarar. För fort
  tappar den steg (det rättar sig nästa gång den parkerar, men det låter illa).
- **Flaggor**, summeras: **1** = följ ljuslisten, **2** = motorn åt andra hållet,
  **4** = Hall-sensorn drar ner (A3144:an gör det: låt 4 vara på). Från början 5.

Kommandon: `out`, `in`, `toggle` (som knappen), `home` (leta efter magneten igen),
`state`, `watch`, `info`.

---

## 10. Ljuslisten och ratten

**Ljuslisten** skickar sin närvaro i Bluetooth-annonsen med sin flagga **2** (den heter
"Shelly-pluggen" i ljuslistens guide, men den skickar bara en annons som alla kan höra).
Den är på från början sedan ljuslistens firmware 0.3.1, så det finns inget att göra.
Kolla bara att 2 finns kvar om du ändrar flaggorna:

```sh
python3 lightbar-ble.py pconfig                 # visa: flags 2 (eller 7 = allt på, 7 innehåller 2)
```

Sedan visar `hanger-ble.py state` "at the desk" eller "away".

- Du sätter dig: armen åker ut. Ljuslisten säger att du har gått (efter dess tysta tid
  och varning): armen åker in.
- Knappen eller `out`/`in` gäller tills du går nästa gång.
- Hör hängaren inget från ljuslisten på 90 s (den är avslagen eller för långt bort)
  står armen kvar där den är.

**Ratten** får en skrivbordsvy: ljuset och hörlurarna på samma vy. Ett tryck på
hörlurarna skickar samma sak som knappen. Protokollet finns i
[`headphones/BLE-SPEC.md`](../BLE-SPEC.md); inget
att göra på hängaren för det.

**Senare:** laddning i sadeln (en magnetisk USB-C-spets som bor i hörlurarnas
laddport, och dess magnetkontakt i sadeln, kabeln genom armen), och en magnet där
fodralets magnet sitter så att lurarna stängs av när de hänger.

---

## 11. Felsökning

| Det händer | Troligen | Gör |
|---|---|---|
| `LOST` direkt efter start | Hittar inte magneten | `hanger-ble.py state` / `s`: står det `hall 1` när armen är inne? Annars: magneten fel sida upp (A3144 vill ha sydpolen), sensorn inte jäms med takets insida, tråden till D5, 5V till ben 1, flagga 4 |
| Armen åker **utåt** när den letar | Motorn går åt fel håll | Dra ur USB. Flagga 2 (`c 1100 30 18 7`), prova på bordet först |
| Rotorn kärvar när bulten är åtdragen, men går lätt när den är lös | Distansen och rörets kant är inte lika långa, så lagren trycks snett | Distansen ur, slipa 0,1 mm av den på ett sandpapper på bordet, prova igen. Kärvar den redan innan: det övre lagret sitter inte i botten, pressa det sista |
| Rotorn vickar | Bulten inte åtdragen, eller ett lager sitter löst i sitt säte | Dra bulten. Löst lager: en droppe lagerlim (inte snabblim) på ytterringen |
| Armen glappar mot rotorn | Armens skruvar | Dra de tre M3:orna. Insatserna ska sitta jäms med rörets ände |
| Armen har ett litet glapp i sidled (1–2 mm ytterst) | Motorns egen växellåda glappar alltid lite | Normalt. Lagrens fett dämpar det. Det tar inte i något: inget står still under armen |
| Motorn surrar men armen står still eller hackar | Kuggarna kärvar, eller för fort | Drevet i botten på axeln? En fläns ("elefantfot") på kuggarnas nederkant: putsa med en nålfil. Sänk farten |
| Armen parkerar lite olika varje gång | Magneten eller sensorn sitter löst | Kolla limmet. A3144:an ska ligga jäms med takets insida |
| Touch reagerar inte | Fel spänning, eller den mätte sig själv med handen nära | 3V3, inte 5V. Dra ur och sätt i USB utan att röra botten. Ligger den platt mot botten? |
| Touch reagerar av sig själv | Trådarna till den ligger mot motorns kabel | Lägg dem isär. Dra ur och sätt i USB |
| "no word from the light bar" | Ljuslistens flagga 2 av, eller avstånd | Kapitel 10. Kolla att antennen sitter i XIAO:n |
| Armen åker ut fast du inte sitter där | Ljuslistens radar | Ställ in ljuslistens zon (dess guide, kapitel 11) |
| Hörlurarna glider av sadeln | Sadeln är 38 mm mellan kanterna för en 33 mm bygel | Tjockare filt på sadelns sidor |

**Bilderna** görs om från källorna: `headphones/build.sh` (modellen och
renderingarna) och `python3 tools/diagrams.py` (kopplingsbilden).
