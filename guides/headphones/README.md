# Bygg hörlurshängaren (under skrivbordet)

En liten sluten puck under bordsskivan med en arm som svänger ut hörlurarna
(Sennheiser Momentum 4) när du sätter dig, och tillbaka in under bordet när du
går. Ljuslistens radar bestämmer. **Hela undersidan är en knapp:** tryck var som
helst på den så svänger armen för hand. Armen vrider sig på reservlagret
**6810-ZZ** (samma sort som i ratten), en liten stegmotor (**28BYJ-48**) driver den
via ett kugghjul, och en **XIAO ESP32C3** lyssnar på ljuslisten över Bluetooth.

![Armen ute: hörlurarna hänger 5,5 cm framför bordskanten, till höger om dig](img/desk-out.png)

| Ute (du sitter där) | Inne (du har gått) |
|---|---|
| ![Från stolen: hörlurarna hänger vid bordskanten](img/chair-out.png) | ![Från stolen: armen parkerad under bordet, nästan osynlig](img/chair-parked.png) |

**Läget (2026-12-05, version 2, "pucken"):** modellen är klar och kontrollerad i
datorn: armen och hörlurarna krockar inte med något genom hela svängen (kollat var
5:e grad), kuggarna går i varandra, undersidan klickar var du än trycker (rakt upp
och snett, kollat mot allt runt den), och alla sex utskrifter ryms på plattan utan
stöd. **Firmware 0.1.0** är byggd och testad i datorn (logiken, med en låtsasarm
som tappar steg och knuffas), men har **aldrig körts på riktiga delar**. Inget är
utskrivet eller köpt ännu.

**Från version 1:** brickan (194 × 130 mm) blev en puck på **99 × 99 mm**, en
tredjedel av ytan. Kugghjulen och drevet syns inte längre: undersidan går runt dem
och upp över basens kant. Den lösa knappen i mitten blev hela undersidan. Rotorn
hänger nu **på** lagrets ytterring (i version 1 höll bara pressningen den uppe).
Hall-kortet blev en naken A3144-sensor för 11 kr. Hållringen och de fyra
bordsskruvarna är borta: navets tre skruvar håller allt. Höjden blev 35 mm i
stället för 32: motorn (burken 19 mm + axeln 10 mm) bestämmer höjden, och
undersidan och klicket behöver några millimeter under den.

**Antaget, mät dina egna:** ULN-kortets storlek (29 × 21 mm, från Electrokits
ritning), Momentum 4:ans bygel (cirka 30 mm bred, inre radie ~79 mm) och bordsbenen
(70 mm breda, 72 cm från mitten). Bordsbenen spelar roll: kolla svängen i kapitel 8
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

![Underifrån: undersidan (knappen) med de tre skruvtornen och det lilla hålet för stoppskruven, armen ut genom öppningen](img/below.png)

- **Basen** är pucken överdel: ett golv och väggar upp till bordsskivan. Bordet är
  dess lock. I basen ligger motorn, XIAO:n, motorkortet och Hall-sensorn.
- **Navet** sitter under basens golv. Tre **träskruvar 4×40** går upp genom navet,
  golvet och tre torn i basen, in i bordsskivan. De håller hela pucken.
- **Lagret:** innerringen sitter på navets tapp och vilar på navets fläns. Den står
  still. Ytterringen svänger.
- **Rotorn** är en enda utskrift: kugghjulsring (52 kuggar), lagersäte, arm och
  sadel. Den **hänger på ytterringen** med en kant ovanpå den. Lagret bär hörlurarnas
  vikt, inte motorn. Kuggarna finns bara på den del av ringen som drevet någonsin
  når. Resten är slät, så det är en slät trumma du ser genom armens öppning.
- **Motorn** står upp genom golvet med axeln nedåt. **Drevet** (16 kuggar) på axeln
  driver ringen: 3,25 varv på drevet = ett varv på armen. Svängen är 110° och tar
  cirka 6 sekunder. Motorns växellåda håller armen still utan ström, så strömmen
  slås av mellan rörelserna (inget surr).
- **Magnet + Hall-sensor:** en liten magnet i armens ovansida hamnar under sensorn
  (i golvet) när armen är inne. Varje gång armen åker in nollställs räkningen på
  just den punkten, så tappade steg aldrig samlas på hög.
- **Undersidan är knappen.** Den hänger löst på tre skruvar och kan tryckas upp
  knappt en millimeter. En stoppskruv i den trycker då på en mikrobrytare som hänger
  upp och ner i navet. Ett tryck: ut om armen är inne, in om den är ute. Mikrobrytaren
  sitter inte mitt i, utan mitt mellan de tre skruvarna, så ett tryck var som helst
  lyfter den.
- **Ljuslisten:** dess radar ser om du sitter vid bordet och skickar det i sin
  Bluetooth-annons. Du sätter dig: armen åker ut. Du går: armen åker in. Har du
  tryckt på knappen gäller ditt val tills du går från bordet nästa gång.

Hela bygget är **35 mm** under bordsskivan (basen 20 mm, rotorn ner till 30 mm,
undersidan ner till 35). Pucken är **99 × 99 mm**. Armen går ut genom en öppning i
undersidans kant, framåt och åt höger.

![Från sidan: basen, undersidan som går upp över basens kant, och öppningen där armen går ut](img/side.png)

![Snitt: motorn och drevet till vänster, navet med två av träskruvarna, lagret och rotorn](img/cutaway.png)

![Inuti basen, ovanifrån (utan bordet): motorn uppe till vänster, XIAO:n uppe till höger, motorkortet nere till höger, antennen nere till vänster, navets tre skruvtorn, mikrobrytarens springa och Hall-sensorn till höger](img/inside.png)

![Underifrån utan undersidan: navet med träskruvarnas hål och mikrobrytaren, lagret, kugghjulsringen och drevet](img/gears.png)

![Isärplockad: basen med korten, motorn, mikrobrytaren, drevet, navet, lagret, rotorn, undersidan och träskruvarna](img/exploded.png)

---

## 2. Delar

**Electrokit** (sök på artikelnumret; priser inkl. moms och lager kollade 2026-12-05):

| Del | Antal | Art.nr | ca kr | Kommentar |
|---|---|---|---|---|
| Stegmotor 28BYJ-48 med drivkort ULN2003A | 1 | 41014801 | 59 | 5 V-versionen. Kortet följer med |
| Hall-sensor **A3144** (naken, tre ben) | 1 | 41035744 | 11 | Köp gärna 2: den är liten och lätt att tappa. Går på 5 V |
| Seeed XIAO ESP32C3 | 1 | 41024000 | 109 | Antennen (U.FL) följer med i påsen: den **måste** sitta i |
| Mikrobrytare D2F-01F utan hävarm | 1 | 41018198 | 13,50 | Bara om reserven från ratten (D2FC) är slut. Samma mått |
| Skruv PH M3×10 | 5 | 41010773 | 0,75 st | 2 håller motorn, 3 håller undersidan |
| Mutter M3 | 2 | 41010787 | 0,50 st | Motorn |
| Kopplingskabel 10 st hona/hona 15 cm | 1 | 41035553 | 22 | Sex av dem till motorkortet (stiften på kortet) |

Cirka **220 kr** med mikrobrytaren, 205 utan.

**Järnhandeln** (Biltema, Clas Ohlson, Bauhaus):

- Stoppskruv (insex, "set screw") **M3×6**, 1 st (köp 2) och en 1,5 mm insexnyckel
- Träskruv **4×40 försänkt**, 3 st. Skivan är 25 mm: skruven går 10 mm in
- Självhäftande **filt**, cirka 1 mm, en bit 50 × 50 mm (filtdynor till möbler duger)
- **Tvåkomponentsepoxi** (5-minuters)

**Har du redan:** reservlagret 6810-ZZ, en magnet **Ø5 × 2 mm** (från rattens påse),
tunn silikontråd 28–30 AWG i flera färger, krympslang, en USB-C-kabel som räcker
till grenuttaget under bordet och en USB-laddare (5 V, 1 A räcker: motorn tar
cirka 0,25 A). Filament i neutrala färger: grå och vit, PETG till rotorn och drevet.
En **spillbit** trä (minst 12 mm tjock, större än pucken) att provmontera på.

---

## 3. Verktyg

- Lödpenna med fin spets och tenn med flussmedel
- **Multimeter** med summer
- Avbitare, avisoleringstång, pincett, en liten flacktång
- Stjärnskruvmejsel **PH1** (smal, når upp i undersidans skruvtorn) och PH2, 1,5 mm insexnyckel
- Borrmaskin, **3 mm borr** och en bit tejp som djupstopp
- En lång spik eller en syl (märka hålen i bordet)
- Skjutmått
- En USB-C-**data**kabel för att flasha XIAO:n
- Macen (flasha) och gärna OMV (bygga firmware)

---

## 4. Skriv ut

Filerna ligger i [`3dprints/headphones/print/`](../../3dprints/headphones/print/).
De ligger redan vända som de ska skrivas ut. Bygg om dem med `./build.sh` i
`3dprints/headphones/` (alla mått står överst i `hanger.py`; kontrollerna hamnar i
`report.json` och ska alla vara 0).

| Fil | Vad | Material, färg | Mått (mm) | Hur |
|---|---|---|---|---|
| `hanger-base.stl` | Basen | PLA eller PETG, ljusgrå | 94 × 94 × 20 | Golvet mot plattan. Två små broar (USB-hålet, XIAO:ns vagga): inget stöd |
| `hanger-hub.stl` | Navet | PLA eller PETG, ljusgrå | 55 × 55 × 10 | Flänsen mot plattan, tappen uppåt. Taket över brytarens ficka är en kort bro |
| `hanger-pan.stl` | Undersidan (knappen) | PLA eller PETG, vit | 99 × 99 × 18 | Bottnen mot plattan, kanten uppåt. Det är bottnen du ser och trycker på: en slät platta ger en slät yta. Taken i de tre skruvtornen är korta broar |
| `hanger-rotor.stl` | Rotorn: ring, lagersäte, arm och sadel | **PETG**, vit | 226 × 226 × 14 | Diagonalt på plattan (filen ligger så), som den hänger: lagersätet öppet nedåt, kanten som lagret hänger i överst |
| `hanger-pinion.stl` | Drevet | **PETG**, vit | 27 × 27 × 6 | Platt |
| `hanger-sleeves.stl` | Tre hylsor ("hattar") | PETG, vit | 30 × 8 × 5 | Flänsen mot plattan. Skriv ut dem med drevet |

**Inställningar** (0,6 mm munstycke):

- **0,2 mm** lagerhöjd: kuggarna (modul 1,5) blir bättre än med 0,3
- 3 väggar, rotorn **4 väggar**; 25 % fyllning (gyroid)
- Inget stödmaterial
- **PETG till rotorn och drevet:** rotorn bär hörlurarna hela tiden, och PLA
  kryper (sjunker sakta) under konstant last. Drevet nöts mest.

**Kontrollera efter utskrift** (allt torrt, utan lim):

- [ ] Lagret går in i rotorns säte **underifrån** med tummarna (de små räfflorna
      trycks ihop) tills ytterringen tar stopp mot kanten överst.
- [ ] Navets tapp går upp genom lagrets innerring med lite tryck (också räfflor),
      tills innerringen vilar på flänsen.
- [ ] Drevet går på motoraxeln: hålet har två plana sidor som axeln, så det
      passar bara på ett sätt (två lägen). Det tar stopp där axelns plana del slutar.
- [ ] Hylsorna glider fritt i hålen i taket på undersidans tre skruvtorn, och
      flänsen tar stopp mot taket.
- [ ] Magneten går ner i fickan i armens ovansida (Ø5, strax innanför kugghjulsringen).
- [ ] Mikrobrytaren går ner i navets ficka, kolven först.
- [ ] A3144:an går ner i sitt lilla fyrkantiga hål i basens golv (till höger om
      navets torn, 37 mm från mitten).

---

## 5. Löd trådarna

![Hela kopplingen](img/koppling-hangare.svg)

Löd trådarna **innan** något monteras. Längderna nedan kommer från modellen, med
lite slack.

| Från | Till | Tråd | Längd |
|---|---|---|---|
| XIAO 5V, GND | motorkortet +, − | hona/hona-kabel, ena kontakten avklippt | 13 cm (kabeln är 15) |
| XIAO D1, D2, D3, D4 | motorkortet IN1, IN2, IN3, IN4 | hona/hona-kabel, ena kontakten avklippt | 13 cm (kabeln är 15) |
| XIAO 5V, GND, D5 | A3144 ben 1, 2, 3 | tunn tråd | 10 cm |
| XIAO GND, D10 | mikrobrytaren COM, NO | tunn tråd | 12 cm |

### 5.1 XIAO:n

1. [ ] Löd trådarna direkt i XIAO:ns hål, **ovanifrån** (komponentsidan). Inga stift:
       kortet ligger i en vagga i basen på två skenor, 2 mm upp. Klipp det som
       sticker ut under kortet jäms med lödpunkten.
2. [ ] Sex hona/hona-kablar: klipp av ena kontakten, skala 3 mm, löd i **5V**, **GND**,
       **D1–D4**. Ta röd till 5V och svart till GND om påsen har dem.
3. [ ] **5V behöver två trådar** (motorkortet, A3144:an) och **GND tre** (motorkortet,
       A3144:an, brytaren). Lägg dem i samma hål, eller löd en kort bit och skarva
       med krympslang.
4. [ ] **D0, D8 och D9 lämnas fria:** de styr hur kortet startar.
5. [ ] Antennen: tryck U.FL-kontakten rakt ner på XIAO:ns lilla kontakt tills den klickar.

### 5.2 A3144:an (Hall-sensorn)

1. [ ] Håll den med **textsidan** (den med fasade hörn och tryck) mot dig och benen
       nedåt. Benen från vänster: **1 VCC**, **2 GND**, **3 OUT**.
2. [ ] Löd 5V → **1**, GND → **2**, D5 → **3**. Krympslang på varje ben, så de inte
       når varandra. Kort värme: den är liten.
3. [ ] **5 V, inte 3,3 V:** A3144 vill ha 4,5–24 V. Det är ändå säkert för XIAO:n:
       OUT kan bara dra ner till GND, aldrig upp. XIAO:ns egen pull-up håller D5 på
       3,3 V (firmware slår på den).
4. [ ] **Böj benen** 90° bakåt (bort från texten), precis vid kroppen. Då kan den
       ligga med textsidan nedåt i golvet med benen uppåt.

### 5.3 Mikrobrytaren

Brytaren hänger upp och ner i navet och dess stift sticker upp genom en springa i
basens golv: löd **innan** den sätts i navet.

1. [ ] Hitta stiften med multimeterns summer: **COM–NO** piper bara när du trycker,
       **COM–NC** piper när du inte trycker.
2. [ ] Löd GND → **COM** och D10 → **NO**. NC lämnas. Krympslang.
3. [ ] Kort värme: brytarens plasthus mjuknar.

### 5.4 Kolla innan ström

- [ ] Multimetern: ingen kontakt mellan 5V och GND, eller mellan 3V3 och GND, på XIAO:n.

---

## 6. Flasha och testa på bordet

Allt löst på bordet: XIAO:n, motorkortet med motorn, A3144:an och brytaren.
Drevet kan sitta på axeln: då syns det hur axeln vrider sig.

### 6.1 Flasha

Firmware ligger i `3dprints/headphones/fw/` (PlatformIO). På Macen (repot klonat
från GitHub):

```sh
cd 3dprints/headphones/fw
# Första gången: håll in B (BOOT) på XIAO:n och sätt i USB-C-kabeln, släpp B
pio run -t upload
pio device monitor              # visar loggen; skriv kommandon här (s, o, i, t, h, c)
```

Efter första gången behövs inte B: firmware håller USB-porten igång. På OMV
bygger `3dprints/headphones/fw-build.sh` samma firmware och kör testerna.

Loggen ska börja med `hanger 0.1.0 28byj48 mac=…` och sedan `homing | …`.

### 6.2 Motorns riktning

Vid start letar den efter magneten genom att svänga armen **inåt**. Utan magnet
letar den i cirka 8 sekunder och säger sedan `LOST`. Det är rätt just nu.

- [ ] Titta på axelns ände (motorn med axeln mot dig) medan den letar: den ska
      vrida sig **moturs**.
- [ ] Medurs? Skriv `c 1100 30 18 7` (flagga 2 = åt andra hållet, ovanpå de
      vanliga 5) och sedan `h` för att leta igen. Kolla att den nu går moturs.

### 6.3 Hall-sensorn

A3144:an reagerar bara på **magnetens sydpol** mot textsidan. Den har ingen
lysdiod: loggen visar vad den ser.

1. [ ] Skriv `s`: utan magnet ska det stå `hall 0`.
2. [ ] Håll magneten 1–2 mm från A3144:ans textsida och skriv `s` igen: `hall 1`.
       Står det fortfarande `hall 0`? Vänd magneten.
3. [ ] **Märk sidan** av magneten som fungerar (spritpenna). Den sidan ska upp mot
       sensorn i armen.
4. [ ] `hall 1` utan magnet och `hall 0` med? Då är flagga 4 borta: `c 1100 30 18 5`.

### 6.4 Hela kedjan

1. [ ] Skriv `h`. Efter `LOST` backar den först en bit utåt (medurs), sedan letar den
       inåt (moturs). Håll magneten (märkta sidan) mot sensorn **när den har vänt**:
       motorn stannar efter ett ögonblick och loggen säger `in`.
2. [ ] Skriv `o`: axeln vrider sig cirka ett varv (armen skulle gå 110°) och loggen
       säger `out`.
3. [ ] Tryck på mikrobrytaren: `going in`. Håll magneten mot sensorn när den har
       vridit sig nästan tillbaka, så hittar den hem (`in`).
4. [ ] Kolla att motorn blir sval: strömmen till spolarna slås av 0,3 s efter
       varje rörelse.
5. [ ] Bluetooth: på Macen, `python3 fw/hanger-ble.py info` och `… state`
       (`pip3 install bleak` en gång).

---

## 7. Montera

Pucken byggs ihop på **spillbiten** först: träskruvarna som ska hålla den under
bordet håller den i spillbiten medan du provkör. Ordningen: allt i basen, sedan
navet med rotorn, kuggingreppet, undersidan och sist knappens klick.

**I basen** (den ligger med golvet nedåt, öppen uppåt):

1. [ ] **A3144:an:** lägg basen med golvet mot en plan, ren yta. Släpp ner sensorn i
       sitt hål i golvet, **textsidan nedåt** och benen uppåt. Den vilar då mot ytan,
       jäms med golvets undersida. En prick epoxi runt kanten inifrån. Låt den härda.
2. [ ] **Motorn underifrån:** burken och det blå locket upp genom hålet, öronen mot
       golvets undersida. **M3×10** upp genom öronen och springorna, **mutter** inuti
       basen. Muttrarna ligger an mot en list bredvid springan: de kan glida längs
       springan men inte snurra, så motorn kan flyttas underifrån senare. Dra bara lätt.
3. [ ] **Drevet** på axeln, tills det tar stopp. Sitter det löst: en liten droppe CA på
       axeln (inget lager i närheten än).
4. [ ] **Motorkortet:** dubbelhäftande tejp i hörnet nere till höger (se bilden ovan).
       Motorns kontakt i kortets vita uttag (passar bara åt ett håll).
5. [ ] **XIAO:n:** skjut in den i vaggan framifrån, USB-C:n mot hålet i bakväggen, tills
       den tar stopp.
6. [ ] **Antennen:** tejpa den platt på golvet i hörnet nere till vänster, så långt från
       motorn som går.

**Navet och rotorn:**

7. [ ] **Mikrobrytaren i navet:** kolven först ner i fickan, stiften och trådarna uppåt.
8. [ ] **Magneten** i armens ficka, märkta sidan **uppåt**, med en prick epoxi.
9. [ ] **Lagret i rotorn**, underifrån: tryck jämnt med tummarna tills ytterringen tar
       stopp mot kanten överst. Kan det vrida sig i sätet: en tunn sträng epoxi längs
       kanten. **Aldrig CA nära lagret**: ångorna och limmet som kryper in förstör det.
10. [ ] **Rotorn på navet:** navets tapp upp genom innerringen tills innerringen vilar
        på flänsen.
11. [ ] **Navet mot basen:** vänd basen upp och ner på spillbiten (öppna sidan mot
        trät). Trä brytarens trådar upp genom springan i golvet. Lägg navet med rotorn
        mot golvet så att navets tre hål möter basens tre torn och kuggarna går i
        drevet. Tre **4×40 försänkt** genom navet och tornen in i spillbiten. Dra
        tills skruvhuvudena ligger jäms i navet, inte hårdare.

    Behöver du komma åt kablarna inuti igen: skruva ur de tre, så lossnar allt.

**Kuggingreppet och undersidan** (pucken ligger fortfarande upp och ner, navet uppåt):

12. [ ] **Kuggingreppet:** lossa motorns två skruvar ett halvt varv. Skjut motorn längs
        springorna mot ringen tills kuggarna går helt i varandra, sedan tillbaka en
        hårsmån. Ute vid sadeln ska armen kunna rubbas 1–2 mm (lite glapp) men inte mer.
        Dra åt skruvarna (muttrarna snurrar inte).
13. [ ] **Undersidan:** sätt en **hylsa** på var och en av de tre sista **M3×10**, med
        flänsen mot skruvhuvudet. Lägg undersidan på pucken. Stick ner skruven med
        hylsan i ett skruvtorn: hylsan går genom hålet i tornets tak, flänsen tar stopp.
        Skruva i basens torn med PH1-mejseln **i botten**: hylsan bestämmer djupet, och
        undersidan kan ändå röra sig knappt en millimeter.
14. [ ] **Stoppskruven:** skruva in den i det lilla hålet i undersidan (det enda lilla
        hålet; den gänger själv i plasten) bara så långt att den inte syns.

**Vänd** spillbiten så att pucken hänger under, och lägg den på två bokstaplar (minst
6 cm höga) så att armen kan svänga fritt. Klicket ställs in så: undersidan ska hänga
av sin egen vikt, annars trycker den på brytaren hela tiden.

**Knappens klick** (dra ur USB, så hörs klicket och armen står still):

15. [ ] Underifrån: skruva in stoppskruven med insexnyckeln tills mikrobrytaren
        **klickar**. Skruva sedan tillbaka tills den klickar tillbaka, och därifrån
        **ett varv till ut** (0,5 mm).
16. [ ] Tryck mitt på undersidan: klick. Tryck nära varje hörn och kant: klick. Släpp:
        undersidan faller tillbaka och brytaren klickar tillbaka.
        - Klickar det inte vid kanterna: **¼ varv in**.
        - Klickar det inte tillbaka när du släpper: **¼ varv ut**.
17. [ ] **Filt** på sadeln.

**Provkör:**

18. [ ] Sätt i USB: den letar, hittar magneten och parkerar. Prova `o`, `i` och knappen.
        Häng på hörlurarna och prova igen.

---

## 8. Skruva upp den under bordet

**Platsen** (bordet 160 × 80 cm, du sitter i mitten): navet **15 cm in från
framkanten** och **37 cm från bordets högra kant** (43 cm höger om mitten).
Puckens framkant hamnar då 10,5 cm från bordets framkant och dess högra kant 33 cm
från bordets högra kant. Ute hänger hörlurarna 5,5 cm framför kanten, mitt framför
navet. Inne ligger de 22 cm in under bordet, längre åt höger.

![Snett underifrån: armen parkerad under bordet, hörlurarna längre åt höger](img/desk-parked.png)

1. [ ] **Prova svängen innan du borrar.** Spänn fast spillbiten med pucken under
       bordet på platsen (två tvingar). Pucken hänger då en spillbit lägre än sedan,
       vilket bara gör provet strängare. Hörlurarna på, USB i, kör `o` och `i` (eller
       knappen). Inget får ta i: bordsben, låda, kabelränna, kablar. Hörlurarna ska
       komma ut där handen hittar dem. Flytta hellre hela pucken än att ändra vinkeln.
2. [ ] Ta ner spillbiten. **Undersidan av:** de tre M3:orna ur (hylsorna följer med).
       Skruva ur de tre träskruvarna och **håll ihop** navet, rotorn och basen med handen.
3. [ ] **Märk hålen:** håll pucken mot bordet på platsen (navet mot basen med en hand)
       och tryck spiken eller sylen genom navets tre hål in i skivan.
4. [ ] Borra **3 mm, 12 mm djupt** i märkena. Tejp på borret vid 12 mm. Skivan är
       25 mm: **borra aldrig igenom**.
5. [ ] Håll pucken på plats igen och skruva i de tre **4×40**. Dra tills basen ligger
       tätt mot skivan och huvudena jäms i navet.
6. [ ] **Undersidan på** igen: hylsorna på skruvarna, skruva i botten (kapitel 7, steg 13).
       Klicket är redan inställt.
7. [ ] USB-kabeln från bakväggen längs skivans undersida till laddaren (kabelklämmor).

Kuggingreppet kan ställas när som helst underifrån: undersidan av, lossa motorns
två skruvar, skjut, dra åt.

---

## 9. Ställ in

Allt går med `fw/hanger-ble.py` från Macen, eller med `c` i loggen
(`pio device monitor`). Inställningarna sparas i XIAO:n.

```sh
python3 hanger-ble.py config                  # visa: out 110°, park 3°, 18 °/s, flags 5
python3 hanger-ble.py config 110 3 18 5       # ändra: ut-vinkel, parkering, fart, flaggor
```

- **Ut-vinkeln** (110°): ändras den medan armen är ute åker armen dit direkt. Justera
  tills hörlurarna hänger där du vill ha dem. 10–114°: längre räcker inte
  undersidans öppning (firmware stoppar där).
- **Parkering** (3°): hur långt armen går förbi punkten där Hall-sensorn slår om. Mer
  = längre in. Ändra den bara några grader: öppningen räcker 4° längre in än
  modellens parkering.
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
[`3dprints/headphones/BLE-SPEC.md`](../../3dprints/headphones/BLE-SPEC.md); inget
att göra på hängaren för det.

**Senare:** laddning i sadeln (en magnetisk USB-C-spets som bor i hörlurarnas
laddport, och dess magnetkontakt i sadeln, kabeln genom armen), och en magnet där
fodralets magnet sitter så att lurarna stängs av när de hänger.

---

## 11. Felsökning

| Det händer | Troligen | Gör |
|---|---|---|
| `LOST` direkt efter start | Hittar inte magneten | `hanger-ble.py state` / `s`: står det `hall 1` när armen är inne? Annars: magneten fel sida upp (A3144 vill ha sydpolen), sensorn inte jäms med golvet, tråden till D5, 5V till ben 1, flagga 4 |
| Armen åker **utåt** när den letar | Motorn går åt fel håll | Dra ur USB. Flagga 2 (`c 1100 30 18 7`), prova på bordet först |
| Motorn surrar men armen står still eller hackar | Kuggarna kärvar, eller för fort | Undersidan av, lossa motorns skruvar, motorn en hårsmån bort från ringen. Sänk farten |
| Armen parkerar lite olika varje gång | Magneten eller sensorn sitter löst | Kolla epoxin. A3144:an ska ligga jäms med golvets undersida |
| Armen skrapar mot undersidans kant när den parkerar | Parkeringen för stor | Sänk den (kapitel 9) |
| Knappen klickar inte (eller bara mitt på) | Stoppskruven för kort in | ¼ varv in |
| Brytaren klickar inte tillbaka / armen svänger av sig själv | Stoppskruven för långt in, eller en M3 inte i botten | ¼ varv ut. Skruva undersidans tre M3 i botten (hylsorna bestämmer höjden) |
| Undersidan skallrar när motorn går | Den hänger löst på flänsarna | En bit tunn skumtejp på varje hylsas fläns |
| "no word from the light bar" | Ljuslistens flagga 2 av, eller avstånd | Kapitel 10. Kolla att antennen sitter i XIAO:n |
| Armen åker ut fast du inte sitter där | Ljuslistens radar | Ställ in ljuslistens zon (dess guide, kapitel 11) |
| Hörlurarna glider av sadeln | Bygeln smalare än antaget | Tjockare filt på sadelns sidor |

**Bilderna** görs om från källorna: `3dprints/headphones/build.sh` (modellen och
renderingarna) och `python3 guides/diagrams.py` (kopplingsbilden).
