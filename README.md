<div align="center">

# Kritične sirovine u domaćinima Cr³⁺ fosfora

### Skrining zasnovan na podacima za bliskoinfracrvene (NIR) fosfore

**XVII međunarodna konferencija o pripremi mineralnih sirovina i reciklaži — IMPRC 2027**
Beograd, 22–24. april 2027.

*Univerzitet u Beogradu – Tehnički fakultet u Boru, u saradnji sa Privrednom komorom Srbije*

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas&logoColor=white)
![matplotlib](https://img.shields.io/badge/matplotlib-3.x-11557C)
![Tema](https://img.shields.io/badge/tema-AI%20u%20preradi%20i%20recikla%C5%BEi-1b7f5a)

</div>

---

## O radu

> S. D. Đurković, *AI for optimization, automation and sustainability in mineral processing and recycling: a critical-raw-material screening of Cr³⁺ phosphor hosts*, IMPRC 2027, Beograd.

Fosfori aktivirani jonima Cr³⁺ koji emituju širokopojasno u bliskoj infracrvenoj oblasti važni su za spektroskopiju, senzore i biomedicinsko snimanje. Sam hrom nije na listi kritičnih sirovina Evropske unije, ali **matrica domaćina čini najveći deo materijala**. Ovaj repozitorijum odgovara na pitanje:

> **Koliko domaćina koje model mašinskog učenja ocenjuje kao najpogodnije za širokopojasnu emisiju zapravo ne sadrži kritične sirovine (CRM)?**

> [!NOTE]
> **Šta su kritične sirovine (CRM)?**
> CRM je skraćenica od engleskog *Critical Raw Materials*, kritične sirovine. To su sirovine koje Evropska unija smatra ekonomski važnim, a čije je snabdevanje rizično: vade se ili prerađuju uglavnom van EU, često u jednoj zemlji, i teško se zamenjuju. Spisak od 34 sirovine utvrđen je Uredbom (EU) 2024/1252, poznatom kao *Critical Raw Materials Act*. Na njemu su, na primer, retke zemlje, skandijum, galijum, germanijum, niobijum, litijum, magnezijum, fosfor i boksit. Spisak se revidira svake tri godine.

Istraživanje je **u potpunosti zasnovano na podacima**. Nema iskopavanja, uzorkovanja, pogonskih ispitivanja ni laboratorijske sinteze. Analiziraju se javno objavljena predviđanja i Uredba EU o kritičnim sirovinama.

<p align="center">
  <img src="figures/fig_concept.png" width="720" alt="Koncept rada">
</p>
<p align="center"><sub><b>Slika 1.</b> Tok mase i informacija u pripremi mineralnih sirovina i reciklaži, sa metodama mašinskog učenja i njihovim ciljem: optimizacija (O), automatizacija (A), održivost (S). Ovaj rad pripada fazi dizajna materijala.</sub></p>

---

## Glavni rezultati

| Veličina | Vrednost |
|:--|--:|
| Oksidni unosi (različite formule) | **5409** (4085) |
| Opseg predviđenog *Dq/B*, medijana | 1,54–3,28; 2,28 |
| Pouzdani kandidati za slabo polje (različite formule) | **2364** (1918) |
| … sa bar jednim „manjim” kritičnim metalom | **1532 (64,8 %)** |
| … samo sa „rasutim” kritičnim sirovinama | 754 (31,9 %) |
| … bez ijedne kritične sirovine | **78 (3,3 %)** |

**Zaključak.** Domaćini koje model ocenjuje kao najpogodnije za širokopojasnu emisiju po pravilu nisu bez kritičnih sirovina. Najčešći su fosfor (43,7 %), magnezijum (22,6 %), niobijum (17,9 %) i retke zemlje sa itrijumom (16,9 %).

<p align="center">
  <img src="figures/fig_crm_screening.png" width="720" alt="Rezultati skrininga">
</p>
<p align="center"><sub><b>Slika 3.</b> (a) Predviđeni <i>Dq/B</i> za 5409 oksidnih unosa, po klasi kritičnih sirovina; isprekidana linija označava prelaz slabo/jako polje (2,3). (b) Udeo pouzdanih kandidata za slabo polje koji sadrže dati element.</sub></p>

---

## Algoritam

<p align="center">
  <img src="figures/fig_algorithm.png" width="720" alt="Algoritam skrininga">
</p>
<p align="center"><sub><b>Slika 2.</b> Algoritam skrininga.</sub></p>

| Korak | Šta se radi | Preostaje |
|:--:|:--|--:|
| 1 | Učitavanje javnih predviđanja | 6059 |
| 2 | Razlaganje formula na elemente (ugnežđene zagrade i decimalni indeksi) | — |
| 3 | Samo oksidi: sadrže O, a ne sadrže F, Cl, Br, I, N, S, H | 5409 |
| 4 | Filter slabog polja: *Dq/B*<sub>pred</sub> + σ < 2,3 | 2364 |
| 5 | Označavanje kritičnih sirovina prema Uredbi (EU) 2024/1252, Aneks II | — |
| 6 | Klasifikacija: „manji” CRM / samo „rasuti” CRM / bez CRM | 1532 / 754 / 78 |

Kriterijum u koraku 4 traži da predviđena vrednost bude ispod prelaza za bar jednu nesigurnost modela σ. Time se izdvajaju samo kandidati za koje je model pouzdan.

---

## Pokretanje

**1. Preuzimanje ulaznih podataka.** Ulazni fajl je javni rezultat modela DqBpredictor. Nije deo ovog repozitorijuma; preuzima se iz repozitorijuma autora:

```bash
git clone https://github.com/BrgochGroup/DqBpredictor.git
```

Koristi se fajl `DqBpredictor/final_prediction_with_uncertainty.xlsx` (6059 redova) sa kolonama `Formula`, `central cation`, `SGR No.`, `Predicted Dq/B` i `Uncertainty`. Nesigurnost je standardna devijacija preko bootstrap-agregiranih CatBoost modela.

**2. Instalacija i analiza:**

```bash
pip install -r requirements.txt
python crm_screening.py DqBpredictor/final_prediction_with_uncertainty.xlsx
python figures/make_figures.py crm_screening_oxides.csv
```

Skript `crm_screening.py` ispisuje sve brojeve navedene u radu, proverava osetljivost na prag i zapisuje tabelu `crm_screening_oxides.csv`. Skript `make_figures.py` iz te tabele crta Slike 1–3.

---

## Metodološki izbori

Izbori koji nisu preuzeti iz izvora označeni su u kodu sa `CHOICE`.

- **Prag slabog i jakog polja.** Koristi se *Dq/B* = 2,3, prema Tanabe–Sugano dijagramu. Zaključak ostaje isti za pragove od 2,2 do 2,4; udeo kandidata bez CRM tada je 3,7 %, 3,3 % i 2,9 %. Ovaj opseg obuhvata i granice klasa koje koriste Kumar i sar., 2,23 i 2,42.
- **Definicija oksida.** Formula sadrži kiseonik, a ne sadrži F, Cl, Br, I, N, S ni H.
- **Poređenje po elementima.** Lista EU navodi sirovine, a ne elemente. Si se ne računa, jer lista navodi silicijum-metal, a ne silikate. Mg, Ti i Al se računaju.
- **Podela kritičnih sirovina.** Podela je autorska i nije deo liste EU:
  - *„manji” i sporedni metali:* retke zemlje sa Y, Sc, Ga, Ge, Hf, Nb, Ta, Sb, Bi, W, Be, Co, As, platinski metali;
  - *„rasute” sirovine:* Al, Mg, P, Ti, Ba, Sr, B, Li, Mn, V, Cu, Ni, F.

## Ograničenja

- Vrednosti *Dq/B* su predviđanja modela, a ne merenja.
- Udeo elementa u formulskoj jedinici se ne ponderiše.
- Mogućnost sinteze i kvantna efikasnost se ne razmatraju.
- Lista kandidata se može delimično preklapati sa skupom za treniranje modela.
- Oznaka „bez CRM” važi za jednu regulatornu listu u jednom trenutku. In, Se i Te, česti među domaćinima bez CRM, retki su, ali nisu na listi.

---

## Šta ovo znači za Srbiju

Rezultat dobija geopolitičku dimenziju kada se posmatra u sadašnjem poretku tržišta sirovina.

**Rat u Ukrajini** pokazao je kako se izvozna ograničenja, bilateralne zavisnosti i koncentracija proizvodnje u nekoliko zemalja pretvaraju u šokove u snabdevanju [1].

**Kina** je od 2023. uvela izvozne dozvole za galijum i germanijum, a zatim i za grafit, antimon, volfram, telur i više retkih zemalja [2]. Pogođeni su upravo antimon, volfram i retke zemlje, metali koji se često pojavljuju u domaćinima koje model ocenjuje kao najbolje (Slika 3b). Tako su pod kontrolom jedne države neki od metala na kojima počivaju najbolji kandidati iz ovog skrininga.

**Srbija se nalazi na raskršću ovih sila:**

- kompleks bakra u Boru je od 2018. u 63 % vlasništvu kineske kompanije Zijin Mining [3];
- Srbija je 2024. sa EU potpisala strateško partnerstvo o sirovinama, lancima vrednosti baterija i električnim vozilima [4];
- ležište litijuma i borata Jadar prebačeno je 2025. u fazu održavanja [5], iako ima status strateškog projekta EU i nakon što su dozvole poništene usred masovnih protesta 2022. [6].

Bakar, litijum i bor nalaze se na evropskoj listi kritičnih sirovina. Za Srbiju to nije tehničko pitanje, već pitanje ekonomske stabilnosti i dugoročnog razvoja: mora da vodi računa ne samo o tome šta proizvodi, već i od čega proizvodi. Svaki materijal napravljen bez kritičnih metala oslobađa nas pritiska tuđih izvoznih politika i vraća nam deo kontrole nad sopstvenim razvojem. Nasuprot tome, svaki materijal koji zavisi od kritičnih metala vezuje nas za tuđe odluke.

> [!WARNING]
> **Upozorenje za buduće primene veštačke inteligencije**
>
> Uz veštačku inteligenciju, novi materijali se otkrivaju brže nego ikada. Ali dozvole, procena uticaja na životnu sredinu i poverenje ljudi ne mogu se ubrzati istom merom.
>
> Model predviđa svojstva materijala, ali poreklo sirovina ne ulazi u njegov proračun. Veštačka inteligencija je ipak dragocen alat za sužavanje izbora: uz nju se od hiljada mogućih materijala izdvajaju desetine vredne provere. Odluka o tome koji će materijal ući u laboratoriju, u industriju i u razvojnu strategiju zemlje ostaje na stručnjacima i na onima koji za nju snose odgovornost. Zato pitanja snabdevanja, geopolitičke izloženosti i laboratorijske provere moraju doći na početku procesa, a ne kada je odluka već doneta.

<sub>[1] OECD (2022), *The supply of critical raw materials endangered by Russia’s war on Ukraine*, [doi:10.1787/e01ac7be-en](https://doi.org/10.1787/e01ac7be-en) · [2] Global Trade Alert (2025), [*A short history of Chinese export controls on critical raw materials*](https://globaltradealert.org/blog/a-short-history-of-chinese-export-controls-on-critical-raw-materials) · [3] IOC 2027, Tehnički fakultet u Boru, [*Serbia Zijin Copper Doo*](https://ioc.tfbor.bg.ac.rs/?p=2290) · [4] Evropska komisija (2024), [*EU and Serbia sign strategic partnership on sustainable raw materials, battery value chains and electric vehicles*](https://enlargement.ec.europa.eu/news/eu-and-serbia-sign-strategic-partnership-sustainable-raw-materials-battery-value-chains-and-electric-2024-07-19_en) · [5] Mining.com (2025), [*Rio Tinto puts Jadar lithium project on backburner*](https://www.mining.com/?p=1192892) · [6] Reuters (2025), [*Rio Tinto revising cost of Serbia lithium project*](https://www.mining.com/web/rio-tinto-revising-cost-of-serbia-lithium-project/)</sub>

---

## Struktura repozitorijuma

```
├── crm_screening.py          analiza i provera osetljivosti
├── requirements.txt
└── figures/
    ├── make_figures.py       kod za Slike 1–3
    ├── fig_concept.png
    ├── fig_algorithm.png
    └── fig_crm_screening.png
```

## Izvori podataka

- A. Kumar, A. Akbar, H. Lesmes, S. R. Kavanagh, D. O. Scanlon, J. Brgoch, *Machine-learning-assisted discovery of Cr³⁺-based near-infrared phosphors*, Chem. Mater. **37** (2025) 7762–7770. [doi:10.1021/acs.chemmater.5c01208](https://doi.org/10.1021/acs.chemmater.5c01208)
- DqBpredictor: [github.com/BrgochGroup/DqBpredictor](https://github.com/BrgochGroup/DqBpredictor)
- Uredba (EU) 2024/1252 o kritičnim sirovinama (*Critical Raw Materials Act*), Aneks II

---

## Autorka

**Snežana D. Đurković**
Centar izuzetnih vrednosti za fotokonverziju
Institut za nuklearne nauke „Vinča” – Institut od nacionalnog značaja za Republiku Srbiju, Univerzitet u Beogradu

✉️ snezana.djurkovic@vin.bg.ac.rs · ORCID [0009-0007-6638-0682](https://orcid.org/0009-0007-6638-0682)

<sub>Rad je finansiran od strane Ministarstva nauke, tehnološkog razvoja i inovacija Republike Srbije, ugovor br. 451-03-33/2026-03/200017.</sub>
