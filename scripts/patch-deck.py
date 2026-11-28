#!/usr/bin/env python3
"""Patch the Battery Flow PH deck: Polish i18n hooks, extra slide, QR overlay."""
from pathlib import Path

p = Path("/workspace/deck/index.html")
t = p.read_text()

# Extra CSS before </style>
extra_css = """
.cta-row{display:flex;gap:6px;flex:0 0 auto;align-items:center}
.cta-row .cta{padding:8px 11px;font-size:13.5px}
.overlay{position:fixed;inset:0;z-index:60;background:rgba(7,12,22,.96);display:flex;flex-direction:column;padding:calc(12px + env(safe-area-inset-top)) 16px calc(16px + env(safe-area-inset-bottom))}
.overlay[hidden]{display:none!important}
.ov-hd{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}
.ov-hd b{font-size:20px}
.ov-x{width:44px;height:44px;border-radius:50%;border:1px solid var(--bd);background:rgba(255,255,255,.06);color:#fff;font-size:22px}
#qrReader{width:100%;max-width:360px;margin:10px auto;border-radius:16px;overflow:hidden;min-height:220px;background:#0a1424}
.bat-card{width:100%;text-align:left;cursor:pointer;color:inherit}
body.ov-open .fab{display:none}
@media (max-width:430px){
.cta-row .cta{padding:7px 9px;font-size:12.5px}
}
"""
if ".cta-row{" not in t:
    t = t.replace("</style>", extra_css + "</style>", 1)

# Header buttons
t = t.replace(
    '<header class="top"><div class="tile">BF</div><div class="appname"><b>Battery Flow PH</b><span>Chain of custody · lithium batteries</span></div><button class="cta" id="ctaStart">Start demo</button></header>',
    '<header class="top"><div class="tile">BF</div><div class="appname"><b data-i18n="header.name">Battery Flow PH</b><span data-i18n="header.tag">Łańcuch posiadania · baterie litowe</span></div><div class="cta-row"><button class="cta" id="ctaScan" data-i18n="header.scan">Skanuj QR</button><button class="cta" id="ctaStart" data-i18n="header.cta">Uruchom demo</button></div></header>',
)

# Nav aria
t = t.replace(
    '<nav class="nav"><button id="nPrev" aria-label="Previous">&larr;</button>',
    '<nav class="nav"><button id="nPrev" data-i18n-aria="nav.prev" aria-label="Poprzedni slajd">&larr;</button>',
)
t = t.replace(
    '<button id="nNext" class="nx" aria-label="Next">&rarr;</button></nav>',
    '<button id="nNext" class="nx" data-i18n-aria="nav.next" aria-label="Następny slajd">&rarr;</button></nav>',
)

# FAB + assistant chrome
t = t.replace(
    'aria-label="Open assistant"',
    'data-i18n-aria="fab" aria-label="Asystent"',
)
t = t.replace(
    '</svg>Assistant</button>',
    '</svg><span data-i18n="fab">Asystent</span></button>',
)
t = t.replace(
    'aria-label="Assistant"',
    'data-i18n-aria="assistant.title" aria-label="Asystent"',
)
t = t.replace(
    '<b>Assistant</b></div><div class="lab">Demo assistant — rules-based, not legal advice</div><button class="sh-x" id="asX" aria-label="Close">',
    '<b data-i18n="assistant.title">Asystent</b></div><div class="lab" data-i18n="assistant.label">Asystent demo — reguły, nie porada prawna</div><button class="sh-x" id="asX" data-i18n-aria="assistant.close" aria-label="Zamknij">',
)
t = t.replace(
    'placeholder="Ask…" autocomplete="off"',
    'placeholder="Napisz pytanie…" autocomplete="off" data-i18n-placeholder="assistant.placeholder"',
)
t = t.replace(
    '<button id="asSend">Send</button>',
    '<button id="asSend" data-i18n="assistant.send">Wyślij</button>',
)

# Slide 1
repls = [
    ('<div class="kicker">Track every kilogram</div>', '<div class="kicker" data-i18n="slides.s1.kicker">Śledź każdy kilogram</div>'),
    ('<h1>Battery chain of custody</h1>', '<h1 data-i18n="slides.s1.title">Łańcuch posiadania baterii</h1>'),
    ('<p class="lead">Every lithium battery in the Philippines, from the port to black mass — each hand-over clicked, weighed and traceable.</p>',
     '<p class="lead" data-i18n="slides.s1.lead">Każda bateria litowa na Filipinach, od portu do black mass — każde przekazanie kliknięte, zważone i możliwe do śledzenia.</p>'),
    ('<button data-go="steps" class="on">Flow</button><button data-go="trail">Map</button><button data-go="report">Report</button>',
     '<button data-go="steps" class="on" data-i18n="slides.s1.flow">Przepływ</button><button data-go="trail" data-i18n="slides.s1.map">Mapa</button><button data-go="report" data-i18n="slides.s1.report">Raport</button>'),
    ('<span><i class="d-cy"></i>import &amp; sale</span><span><i class="d-gr"></i>collection</span><span><i class="d-or"></i>processing</span>',
     '<span><i class="d-cy"></i><span data-i18n="slides.s1.legendIn">import i sprzedaż</span></span><span><i class="d-gr"></i><span data-i18n="slides.s1.legendCol">zbiórka</span></span><span><i class="d-or"></i><span data-i18n="slides.s1.legendProc">przetwarzanie</span></span>'),
    ('<small>Stage 1 · Port</small><b>Registered at import</b>',
     '<small data-i18n="slides.s1.c1s">Etap 1 · Port</small><b data-i18n="slides.s1.c1b">Zarejestrowana przy imporcie</b>'),
    ('<small>Stage 2 · Retail</small><b>Sold, serial linked</b>',
     '<small data-i18n="slides.s1.c2s">Etap 2 · Sprzedaż</small><b data-i18n="slides.s1.c2b">Sprzedana, numer powiązany</b>'),
    ('<small>Stage 3 · Island</small><b>Collected &amp; weighed</b>',
     '<small data-i18n="slides.s1.c3s">Etap 3 · Wyspa</small><b data-i18n="slides.s1.c3b">Zebrana i zważona</b>'),
    ('<small>Stage 7 · Manila</small><b>Black mass + COT</b>',
     '<small data-i18n="slides.s1.c4s">Etap 7 · Manila</small><b data-i18n="slides.s1.c4b">Black mass + COT</b>'),
    ('<small>Live preview</small><b>Flow dashboard</b>',
     '<small data-i18n="slides.s1.live">Podgląd na żywo</small><b data-i18n="slides.s1.dash">Pulpit przepływu</b>'),
    ('<p class="small" style="margin-top:14px">Swipe left or tap &rarr; to continue. Tap <b>Assistant</b> for help.</p>',
     '<p class="small" style="margin-top:14px" data-i18n="slides.s1.hint">Przesuń w lewo albo stuknij →. Asystent — jeśli potrzebujesz pomocy.</p>'),
    # slide 2
    ('<div class="kicker">The problem</div>', '<div class="kicker" data-i18n="slides.s2.kicker">Problem</div>'),
    ('<h2>Batteries without a paper trail</h2>', '<h2 data-i18n="slides.s2.title">Baterie bez papierowego śladu</h2>'),
    ('<b>Enter through ports</b><div class="tx">Lithium batteries arrive via Manila, Batangas, Cebu and other ports — loose, or inside phones, laptops and e-bikes.</div>',
     '<b data-i18n="slides.s2.t1">Wchodzą przez porty</b><div class="tx" data-i18n="slides.s2.b1">Baterie litowe wpływają przez Manilę, Batangas, Cebu i inne porty — luzem albo w telefonach, laptopach i e-rowerach.</div>'),
    ('<b>Spread over 7,000+ islands</b><div class="tx">After sale they move through shops and homes across the whole archipelago.</div>',
     '<b data-i18n="slides.s2.t2">Rozchodzą się po 7000+ wyspach</b><div class="tx" data-i18n="slides.s2.b2">Po sprzedaży krążą przez sklepy i domy po całym archipelagu.</div>'),
    ('<b>Leak into informal scrap</b><div class="tx">End-of-life batteries end up in informal scrap and household waste — a fire and toxic risk.</div>',
     '<b data-i18n="slides.s2.t3">Wyciek do nieformalnego złomu</b><div class="tx" data-i18n="slides.s2.b3">Zużyte baterie lądują na nieformalnym złomie i w odpadach domowych — ryzyko pożaru i toksyczności.</div>'),
    ('<b>No chain of custody by weight</b><div class="tx">Nobody can show how many kilograms came in, were collected, treated or exported.</div>',
     '<b data-i18n="slides.s2.t4">Brak łańcucha posiadania według masy</b><div class="tx" data-i18n="slides.s2.b4">Nikt nie pokaże, ile kilogramów weszło, zebrano, przetworzono albo wyeksportowano.</div>'),
    # slide 3
    ('<div class="kicker">The solution</div>', '<div class="kicker" data-i18n="slides.s3.kicker">Rozwiązanie</div>'),
    ('<h2>One app. Every hand-over.</h2>', '<h2 data-i18n="slides.s3.title">Jedna aplikacja. Każde przekazanie.</h2>'),
    ('<b>Click</b><div class="tx">Each actor confirms receipt — importer, shop, collector, yard, processor.</div>',
     '<b data-i18n="slides.s3.t1">Klik</b><div class="tx" data-i18n="slides.s3.b1">Każdy podmiot potwierdza odbiór — importer, sklep, zbierający, yard, przetwórca.</div>'),
    ('<b>Weigh</b><div class="tx">Kilograms recorded at every hand-over; gaps flagged automatically.</div>',
     '<b data-i18n="slides.s3.t2">Waga</b><div class="tx" data-i18n="slides.s3.b2">Kilogramy zapisywane przy każdym przekazaniu; luki flagowane automatycznie.</div>'),
    ('<b>Trace</b><div class="tx">Serial no. &rarr; collection lot &rarr; manifest &rarr; black mass &rarr; export.</div>',
     '<b data-i18n="slides.s3.t3">Ślad</b><div class="tx" data-i18n="slides.s3.b3">Nr seryjny → partia zbiórki → manifest → black mass → eksport.</div>'),
    ('<b>Report</b><div class="tx">Compliance summary for DENR-EMB generated from the same data.</div>',
     '<b data-i18n="slides.s3.t4">Raport</b><div class="tx" data-i18n="slides.s3.b4">Podsumowanie zgodności dla DENR-EMB z tych samych danych.</div>'),
    ('<b>Assistant for people</b><div class="tx">Guides every user step by step. Demo: rules-based, offline. Production version: AI assistant in English, Filipino and Cebuano (planned).</div>',
     '<b data-i18n="slides.s3.t5">Asystent dla ludzi</b><div class="tx" data-i18n="slides.s3.b5">Prowadzi użytkownika krok po kroku. Demo: reguły, offline. Wersja produkcyjna: asystent AI po angielsku, filipińsku i cebuano (plan).</div>'),
    # slide 4
    ('<div class="kicker">8 stages</div>', '<div class="kicker" data-i18n="slides.s4.kicker">8 etapów</div>'),
    ('<h2>The flow</h2>', '<h2 data-i18n="slides.s4.title">Przepływ</h2>'),
    ('<small><span class="c-cy">&#9679;</span> 1 · Port</small><b>Importer registers serial, kg</b>',
     '<small><span class="c-cy">&#9679;</span> <span data-i18n="slides.s4.1s">1 · Port</span></small><b data-i18n="slides.s4.1b">Importer rejestruje nr seryjny, kg</b>'),
    ('<small><span class="c-cy">&#9679;</span> 2 · Retail</small><b>Shop records the sale</b>',
     '<small><span class="c-cy">&#9679;</span> <span data-i18n="slides.s4.2s">2 · Sprzedaż</span></small><b data-i18n="slides.s4.2b">Sklep zapisuje sprzedaż</b>'),
    ('<small><span class="c-gr">&#9679;</span> 3 · Island</small><b>Collection point weighs</b>',
     '<small><span class="c-gr">&#9679;</span> <span data-i18n="slides.s4.3s">3 · Wyspa</span></small><b data-i18n="slides.s4.3b">Punkt zbiórki waży</b>'),
    ('<small><span class="c-gr">&#9679;</span> 4 · Collector</small><b>Pick-up + manifest</b>',
     '<small><span class="c-gr">&#9679;</span> <span data-i18n="slides.s4.4s">4 · Zbierający</span></small><b data-i18n="slides.s4.4b">Odbiór + manifest</b>'),
    ('<small><span class="c-gr">&#9679;</span> 5 · Sea</small><b>Inter-island shipment</b>',
     '<small><span class="c-gr">&#9679;</span> <span data-i18n="slides.s4.5s">5 · Morze</span></small><b data-i18n="slides.s4.5b">Przewóz między wyspami</b>'),
    ('<small><span class="c-gr">&#9679;</span> 6 · Yard</small><b>Receipt confirmed, kg</b>',
     '<small><span class="c-gr">&#9679;</span> <span data-i18n="slides.s4.6s">6 · Yard</span></small><b data-i18n="slides.s4.6b">Odbiór potwierdzony, kg</b>'),
    ('<small><span class="c-or">&#9679;</span> 7 · Manila</small><b>Shred, grind, COT</b>',
     '<small><span class="c-or">&#9679;</span> <span data-i18n="slides.s4.7s">7 · Manila</span></small><b data-i18n="slides.s4.7b">Rozdrabnianie, mielenie, COT</b>'),
    ('<small><span class="c-or">&#9679;</span> 8 · Export</small><b>Black mass + clearance</b>',
     '<small><span class="c-or">&#9679;</span> <span data-i18n="slides.s4.8s">8 · Eksport</span></small><b data-i18n="slides.s4.8b">Black mass + zezwolenie</b>'),
    # slide 5
    ('<div class="kicker">Live app demo</div>', '<div class="kicker" data-i18n="slides.s5.kicker">Demo aplikacji</div>'),
    ('<h2 style="margin-bottom:10px">Try the app</h2>', '<h2 style="margin-bottom:10px" data-i18n="slides.s5.title">Wypróbuj aplikację</h2>'),
    ('<div class="apphd"><b>Battery Flow PH · app</b><span class="sample">Sample data</span></div>',
     '<div class="apphd"><b data-i18n="slides.s5.appTitle">Battery Flow PH · aplikacja</b><span class="sample" data-i18n="slides.s5.sample">Dane przykładowe</span></div>'),
    ('<button class="btn or" id="bRun">&#9654; Run full demo</button>',
     '<button class="btn or" id="bRun" data-i18n="slides.s5.run">▶ Uruchom pełne demo</button>'),
    ('<button class="btn gh" id="bReset">Reset</button>',
     '<button class="btn gh" id="bReset" data-i18n="slides.s5.reset">Reset</button>'),
    ('placeholder="Paste serial no. or weight (kg)" autocomplete="off" aria-label="Serial number or weight"',
     'placeholder="Wklej nr seryjny albo masę (kg)" autocomplete="off" aria-label="Numer seryjny lub masa" data-i18n-placeholder="slides.s5.placeholder"'),
    ('<button class="btn" id="qGo">Register</button>',
     '<button class="btn" id="qGo" data-i18n="slides.s5.register">Zarejestruj</button>'),
    ('<button data-t="steps" class="on">Steps</button><button data-t="trail">Map</button><button data-t="report">Report</button><button data-t="settings">Rules</button>',
     '<button data-t="steps" class="on" data-i18n="slides.s5.tabs.steps">Etapy</button><button data-t="trail" data-i18n="slides.s5.tabs.map">Mapa</button><button data-t="report" data-i18n="slides.s5.tabs.report">Raport</button><button data-t="settings" data-i18n="slides.s5.tabs.rules">Reguły</button>'),
    ('<p class="note">All names, numbers and document IDs in the app are fictional sample data. Manifest, COT and clearance numbers use a demo format, not the official EMB format.</p>',
     '<p class="note" data-i18n="slides.s5.note">Wszystkie nazwy, liczby i numery dokumentów w aplikacji to fikcyjne dane przykładowe. Numery manifestu, COT i zezwoleń mają format demo, nie oficjalny format EMB.</p>'),
    # slide 6
    ('<div class="kicker">Current PH rules</div>', '<div class="kicker" data-i18n="slides.s6.kicker">Obecne przepisy PH</div>'),
    ('<h2>Compliance built in</h2>', '<h2 data-i18n="slides.s6.title">Zgodność wbudowana</h2>'),
    ('<p class="small" style="margin:-6px 0 12px">Based on current Philippine rules (Nov 2026). Summary only — not legal advice.</p>',
     '<p class="small" style="margin:-6px 0 12px" data-i18n="slides.s6.lead">Na podstawie obecnych przepisów Filipin (listopad 2026). Skrót — nie porada prawna.</p>'),
    ('<b>Hazardous waste</b><div class="tx">Li-ion batteries are treated as hazardous waste under RA 6969 and DAO 2013-22 (WEEE, code M506*).</div>',
     '<b data-i18n="slides.s6.t1">Odpad niebezpieczny</b><div class="tx" data-i18n="slides.s6.b1">Baterie Li-ion traktuje się jako odpad niebezpieczny na podstawie RA 6969 i DAO 2013-22 (WEEE, kod M506*).</div>'),
    ('<b>Registered actors + manifest</b><div class="tx">Generators, transporters and treatment (TSD) facilities register with DENR-EMB; each shipment travels with an online Hazardous Waste Manifest.</div>',
     '<b data-i18n="slides.s6.t2">Zarejestrowani aktorzy + manifest</b><div class="tx" data-i18n="slides.s6.b2">Wytwórcy, przewoźnicy i zakłady TSD rejestrują się w DENR-EMB; każda przesyłka jedzie z internetowym Hazardous Waste Manifest.</div>'),
    ('<b>Certificate of Treatment</b><div class="tx">Issued within 45 days of receipt. Processors need an ECC and file quarterly reports to EMB.</div>',
     '<b data-i18n="slides.s6.t3">Certificate of Treatment</b><div class="tx" data-i18n="slides.s6.b3">Wystawiany w 45 dni od przyjęcia. Przetwórcy potrzebują ECC i składają raporty kwartalne do EMB.</div>'),
    ('<b>Export</b><div class="tx">Basel Party since 1993: prior informed consent of the importing country + EMB export clearance. Black mass has no dedicated Basel entry yet; the EU classifies it as hazardous (19&nbsp;14&nbsp;02) from Nov 2026.</div>',
     '<b data-i18n="slides.s6.t4">Eksport</b><div class="tx" data-i18n="slides.s6.b4">Strona konwencji bazylejskiej od 1993: prior informed consent kraju importu + zezwolenie eksportowe EMB. Black mass nie ma jeszcze osobnej pozycji bazylejskiej; UE od listopada 2026 klasyfikuje ją jako niebezpieczną (19 14 02).</div>'),
    ('<b>Rules engine</b><div class="tx">Rules engine: fields, codes and thresholds are configurable — ready for upcoming DENR battery rules under RA 11697 (EVIDA) and future Basel battery guidance.</div>',
     '<b data-i18n="slides.s6.t5">Silnik reguł</b><div class="tx" data-i18n="slides.s6.b5">Pola, kody i progi są konfigurowalne — gotowe na nadchodzące przepisy DENR o bateriach (RA 11697 EVIDA) i przyszłe wytyczne bazylejskie.</div>'),
    ('<p class="small">The EPR Act (RA 11898) covers plastic packaging only, not batteries. *Code as cited in a 2025 EMB presentation.</p>',
     '<p class="small" data-i18n="slides.s6.foot">Ustawa EPR (RA 11898) obejmuje wyłącznie opakowania z tworzyw, nie baterie. *Kod jak w prezentacji EMB z 2025 r.</p>'),
    # slide 7
    ('<div class="kicker">Local pre-processing</div>', '<div class="kicker" data-i18n="slides.s7.kicker">Lokalne przetwarzanie wstępne</div>'),
    ('<h2>Small-scale, island to Manila</h2>', '<h2 data-i18n="slides.s7.title">Mała skala, z wyspy do Manili</h2>'),
    ('<small><span class="c-gr">&#9679;</span> A · Island collection points</small><b>Cebu, Davao, Iloilo&hellip;</b><p>Sort, weigh, check discharge, pack safely. Ship with a manifest.</p>',
     '<small><span class="c-gr">&#9679;</span> <span data-i18n="slides.s7.as">A · Punkty zbiórki na wyspach</span></small><b data-i18n="slides.s7.ab">Cebu, Davao, Iloilo…</b><p data-i18n="slides.s7.ap">Sortuj, waż, sprawdź rozładowanie, pakuj bezpiecznie. Wysyłaj z manifestem.</p>'),
    ('<small><span class="c-or">&#9679;</span> B · Central plant, Manila</small><b>Black-mass grinding</b><p>Discharge, shred, grind; separate metals and plastics.</p>',
     '<small><span class="c-or">&#9679;</span> <span data-i18n="slides.s7.bs">B · Zakład centralny, Manila</span></small><b data-i18n="slides.s7.bb">Mielenie black mass</b><p data-i18n="slides.s7.bp">Rozładowanie, rozdrabnianie, mielenie; oddzielenie metali i tworzyw.</p>'),
    ('<small><span class="c-or">&#9679;</span> C · Export</small><b>Black mass to licensed refiners</b><p>With prior informed consent + EMB export clearance.</p>',
     '<small><span class="c-or">&#9679;</span> <span data-i18n="slides.s7.cs">C · Eksport</span></small><b data-i18n="slides.s7.cb">Black mass do licencjonowanych rafinerii</b><p data-i18n="slides.s7.cp">Z prior informed consent + zezwoleniem eksportowym EMB.</p>'),
    ('<b>Why</b><div class="tx">Ship a concentrated, lower-volume material instead of whole batteries; keep collection jobs and pre-processing value in the Philippines.</div>',
     '<b data-i18n="slides.s7.why">Dlaczego</b><div class="tx" data-i18n="slides.s7.whyb">Wysyłać skoncentrowany, mniejszy ładunek zamiast całych baterii; zostawić miejsca pracy przy zbiórce i wartość przetwarzania wstępnego na Filipinach.</div>'),
    # slide 8
    ('<div class="kicker">Data privacy</div>', '<div class="kicker" data-i18n="slides.s8.kicker">Prywatność danych</div>'),
    ('<h2>Data stays in the Philippines</h2>', '<h2 data-i18n="slides.s8.title">Dane zostają na Filipinach</h2>'),
    ('<p class="lead">Hosted on servers located in the Philippines. Designed for the Data Privacy Act (RA 10173).</p>',
     '<p class="lead" data-i18n="slides.s8.lead">Hosting na serwerach na Filipinach. Zaprojektowane pod Data Privacy Act (RA 10173).</p>'),
    ('<b>Not personal data</b><div class="tx">Serial and batch IDs, chemistry, weights, manifests, certificates.</div>',
     '<b data-i18n="slides.s8.t1">To nie dane osobowe</b><div class="tx" data-i18n="slides.s8.b1">Numery seryjne i partii, chemia, masy, manifesty, certyfikaty.</div>'),
    ('<b>Personal data</b><div class="tx">End-user names and contacts: optional, minimised, consent-based, encrypted.</div>',
     '<b data-i18n="slides.s8.t2">Dane osobowe</b><div class="tx" data-i18n="slides.s8.b2">Imiona i kontakty użytkowników końcowych: opcjonalne, ograniczone, za zgodą, szyfrowane.</div>'),
    ('<b>Breach notification</b><div class="tx">Process built in to notify within 72 hours.</div>',
     '<b data-i18n="slides.s8.t3">Zgłoszenie naruszenia</b><div class="tx" data-i18n="slides.s8.b3">Wbudowana procedura zgłoszenia w 72 godziny.</div>'),
    ('<b>Role-based access</b><div class="tx">Each company sees its own records; DENR-EMB gets report access.</div>',
     '<b data-i18n="slides.s8.t4">Dostęp według roli</b><div class="tx" data-i18n="slides.s8.b4">Każda firma widzi swoje rekordy; DENR-EMB ma dostęp do raportów.</div>'),
    # slide 9
    ('<div class="kicker">Next step</div>', '<div class="kicker" data-i18n="slides.s9.kicker">Następny krok</div>'),
    ('<h2>Pilot</h2>', '<h2 data-i18n="slides.s9.title">Pilotaż</h2>'),
    ('<b>Port importer</b><div class="tx">Register incoming batteries by serial / batch and kg</div>',
     '<b data-i18n="slides.s9.t1">Importer portowy</b><div class="tx" data-i18n="slides.s9.b1">Rejestracja wchodzących baterii według numeru seryjnego / partii i kg</div>'),
    ('<b>Retail chain</b><div class="tx">Record sales of devices with batteries</div>',
     '<b data-i18n="slides.s9.t2">Sieć sprzedaży</b><div class="tx" data-i18n="slides.s9.b2">Zapis sprzedaży urządzeń z bateriami</div>'),
    ('<b>2–3 island collection points</b><div class="tx">e.g. Cebu, Davao, Iloilo</div>',
     '<b data-i18n="slides.s9.t3">2–3 punkty zbiórki na wyspach</b><div class="tx" data-i18n="slides.s9.b3">np. Cebu, Davao, Iloilo</div>'),
    ('<b>Manila processor</b><div class="tx">Black mass output, COT and export lots</div>',
     '<b data-i18n="slides.s9.t4">Przetwórca w Manili</b><div class="tx" data-i18n="slides.s9.b4">Wyjście black mass, COT i partie eksportu</div>'),
    ('<b>DENR-EMB feedback</b><div class="tx">Agree the report format and rules settings</div>',
     '<b data-i18n="slides.s9.t5">Informacja zwrotna DENR-EMB</b><div class="tx" data-i18n="slides.s9.b5">Uzgodnić format raportu i ustawienia reguł</div>'),
    ('<b>AI assistant (planned)</b><div class="tx">Production version: AI assistant in English, Filipino and Cebuano.</div>',
     '<b data-i18n="slides.s9.t6">Asystent AI (plan)</b><div class="tx" data-i18n="slides.s9.b6">Wersja produkcyjna: asystent AI po angielsku, filipińsku i cebuano.</div>'),
    ('<button class="btn or" onclick="BF.go(4)">Replay the app demo</button>',
     '<button class="btn or" onclick="BF.go(4)" data-i18n="slides.s9.replay">Odtwórz demo aplikacji</button>'),
    ('<p class="foot">Battery Flow PH · demo deck, November 2026 · Contact: Arkadiusz Kwas</p>',
     '<p class="foot" data-i18n="slides.s9.foot">Battery Flow PH · talia demo, listopad 2026 · Kontakt: Arkadiusz Kwas</p>'),
]
missing = []
for a, b in repls:
    if a not in t:
        missing.append(a[:80])
    else:
        t = t.replace(a, b, 1)
print("missing html replacements:", len(missing))
for m in missing:
    print("  ", m)

slide10 = """
<section class="slide" data-title="Baterie demo"><div class="inner">
  <div class="kicker" data-i18n="slides.s10.kicker">Dane demo</div>
  <h2 data-i18n="slides.s10.title">Skanuj QR albo wybierz baterię</h2>
  <p class="lead" data-i18n="slides.s10.lead">Te same cztery baterie przykładowe co w paszporcie. Skanuj QR albo stuknij kartę — bez kamery też działa.</p>
  <div class="btnrow"><button class="btn or" id="slideScan" data-i18n="slides.s10.scan">Skanuj QR baterii</button></div>
  <p class="small" data-i18n="slides.s10.scanHint">Aparat telefonu (Safari / Chrome)</p>
  <div class="kicker" style="margin-top:12px" data-i18n="slides.s10.samples">Baterie demo</div>
  <div id="sampleList"></div>
</div></section>
"""
marker = '</div></div>\n<nav class="nav">'
if 'data-title="Baterie demo"' not in t:
    if marker not in t:
        # try alternate
        marker2 = '</div></div>\n\n<nav class="nav">'
        if marker2 in t:
            t = t.replace(marker2, slide10 + marker2, 1)
            print("inserted slide 10 via marker2")
        else:
            # find last </section> before nav
            i = t.rfind("</section>")
            j = t.find('<nav class="nav">')
            print("last section", i, "nav", j)
            t = t[: i + len("</section>")] + slide10 + t[i + len("</section>") :]
            print("inserted slide 10 after last section")
    else:
        t = t.replace(marker, slide10 + marker, 1)
        print("inserted slide 10")

overlays = """
<div class="overlay" id="qrOverlay" hidden>
  <div class="ov-hd"><b data-i18n="qr.title">Skaner QR</b><button class="ov-x" id="qrX" type="button" data-i18n-aria="qr.close" aria-label="Zamknij">&times;</button></div>
  <p class="small" data-i18n="qr.help">Skieruj aparat na kod QR paszportu. W Safari na iOS zezwól na kamerę.</p>
  <div id="qrReader" class="noswipe"></div>
  <p class="small" id="qrErr" style="color:var(--rd)"></p>
  <div class="quick"><input id="qrManual" data-i18n-placeholder="qr.placeholder" placeholder="np. DEMO-BP-CEB-001"><button class="btn" id="qrGo" data-i18n="qr.open">Otwórz</button></div>
</div>
<div class="overlay" id="batOverlay" hidden>
  <div class="ov-hd"><b data-i18n="battery.passport">Paszport</b><button class="ov-x" id="batX" type="button" data-i18n-aria="battery.close" aria-label="Zamknij">&times;</button></div>
  <div id="batBody" class="inner"></div>
</div>
"""
if 'id="qrOverlay"' not in t:
    sheet_end = '</div>\n\n<script>'
    if sheet_end in t:
        t = t.replace(sheet_end, '</div>\n' + overlays + '\n<script>', 1)
    else:
        t = t.replace("</html>", overlays + "</html>", 1)

# Wrap original script to wait for i18n
old_start = "<script>\n\n(function(){"
new_start = """<script src="vendor/html5-qrcode.min.js"></script>
<script src="deck-extra.js"></script>
<script>
window.BFPH.ready.then(function(){
(function(){
function T(path, vars){return window.BFPH.t(path, vars);}
function TH(path){var v=window.BFPH.get(path);return typeof v==='string'?v:path;}
"""
if old_start in t:
    t = t.replace(old_start, new_start, 1)
    print("wrapped script start")
else:
    print("WARN no script start", t.find("<script>"))

old_end = "render();\n})();\n\n</script>"
new_end = """window.BFPH.localizeSteps(STEPS);
window.BFPH.localizeAssistant({AS:AS,ROLES:ROLES,RSTEP:RSTEP,INTRO:INTRO,DOCS:DOCS,CPTS:CPTS,LV:LV});
ROLES=window.BFPH.get('assistant.roles')||ROLES;
INTRO=window.BFPH.get('assistant.intro')||INTRO;
DOCS=window.BFPH.get('assistant.docs')||DOCS;
CPTS=window.BFPH.get('assistant.cpts')||CPTS;
LV=window.BFPH.get('levels')||LV;
RSTEP={};ROLES.forEach(function(r,i){RSTEP[r]=i===ROLES.length-1?-1:i;});
window.BFPH.initExtras();
render();
})();
});
</script>"""
if old_end in t:
    t = t.replace(old_end, new_end, 1)
    print("wrapped script end")
else:
    print("WARN no script end")

# JS string replacements — unique English in generated UI
js_repls = [
    ("var LV={ok:'OK',amb:'CHECK',red:'DISCREPANCY',na:'n/a'};",
     "var LV={ok:'OK',amb:'SPRAWDŹ',red:'ROZBIEŻNOŚĆ',na:'bd'};"),
    ("if(!o[f.k])e.push(f.l+' is required');else if(f.t==='num'&&!(num(o[f.k])>0))e.push(f.l+' must be a positive number');",
     "if(!o[f.k])e.push(T('app.required',{field:f.l}));else if(f.t==='num'&&!(num(o[f.k])>0))e.push(T('app.positive',{field:f.l}));"),
    ('e.push(\'Serial "\'+o.serial+\'" not found in registry for this trail (expected \'+S.rec[0].serial+\')\')',
     "e.push(T('app.serialMismatch',{got:o.serial,exp:S.rec[0].serial}))"),
    ("e.push('Manifest no. does not match the collector\\'s manifest')",
     "e.push(T('app.manifestMismatch'))"),
    ("<span>Weight check</span>",
     "'+T('app.weightCheck')+'"),
    # fix the above if it broke HTML string — we'll check
    ("if(f.t==='sel'&&!R&&!running){h+='<div class=\"fld\"'+wide+'><label>'+f.l+'</label><select id=\"f_'+f.k+'\">'+f.o.map(function(o){return'<option'+(o===v?' selected':'')+'>'+esc(o)+'</option>';}).join('')+'</select></div>';}",
     "if(f.t==='sel'&&!R&&!running){h+='<div class=\"fld\"'+wide+'><label>'+f.l+'</label><select id=\"f_'+f.k+'\">'+f.o.map(function(o){return'<option value=\"'+esc(o)+'\"'+(o===v?' selected':'')+'>'+esc(window.BFPH.optLabel(o))+'</option>';}).join('')+'</select></div>';}"),
    ("'Confirmed by '+esc(R.actor||'—')+' · '+esc(R.date||'')",
     "T('app.confirmedBy',{actor:esc(R.actor||'—'),date:esc(R.date||'')})"),
    ("'Next role: '+STEPS[i+1].role+' &rarr;'",
     "T('app.nextRole',{role:STEPS[i+1].role})+' &rarr;'"),
    (">Confirm &amp; sign hand-over</button>",
     ">'+T('app.confirm')+'</button>"),
    ("<b>Full trail complete.</b> Open <b>Trail</b> for the map or <b>Report</b> for the DENR-EMB summary.",
     "'+T('app.trailComplete')+'"),
    ("aria-label=\"Stylised Philippines schematic with battery trail\"",
     "aria-label=\"'+T('app.mapAria')+'\""),
    (">Schematic — not to scale</text>",
     ">'+T('app.mapNote')+'</text>"),
    (">Register a battery to start the trail</text>",
     ">'+T('app.mapEmpty')+'</text>"),
    ("nodes.push([PORTS[r[0].port],'Port',-9,4,'end']);if(r[1])nodes.push([CITIES[r[1].city],'Shop',9,-5,'start']);if(r[2])nodes.push([CITIES[r[2].city],'Collection',9,11,'start']);",
     "nodes.push([PORTS[r[0].port],T('app.mapNodes.Port'),-9,4,'end']);if(r[1])nodes.push([CITIES[r[1].city],T('app.mapNodes.Shop'),9,-5,'start']);if(r[2])nodes.push([CITIES[r[2].city],T('app.mapNodes.Collection'),9,11,'start']);"),
    ("if(r[4])nodes.push([YARD,'Yard',9,10,'start']);if(r[5])nodes.push([PROC,'Processor',9,-6,'start']);if(r[6])nodes.push([EXP,'Export',2,-10,'start']);",
     "if(r[4])nodes.push([YARD,T('app.mapNodes.Yard'),9,10,'start']);if(r[5])nodes.push([PROC,T('app.mapNodes.Processor'),9,-6,'start']);if(r[6])nodes.push([EXP,T('app.mapNodes.Export'),2,-10,'start']);"),
    ("var labels=['Registered at port','Sold by shop','Collected','Picked up & shipped','Received at yard','Treated in Manila','Exported'];",
     "var labels=window.BFPH.get('app.trailLabels')||['Registered at port','Sold by shop','Collected','Picked up & shipped','Received at yard','Treated in Manila','Exported'];"),
    ("if(!r[0])return'<div class=\"done-msg\">No data yet. Run the full demo or register a battery.</div>';",
     "if(!r[0])return'<div class=\"done-msg\">'+T('app.noData')+'</div>';"),
    ("var names=['Import (port)','Retail sale','Collection point','Collector pick-up','Consolidation yard','Processor receipt','Export (black mass)'];",
     "var names=window.BFPH.get('app.stageNames')||['Import (port)','Retail sale','Collection point','Collector pick-up','Consolidation yard','Processor receipt','Export (black mass)'];"),
    ("'<div class=\"demo\">DEMO — SAMPLE DATA — NOT AN OFFICIAL EMB FORM</div><h4>Battery chain-of-custody report</h4>'+",
     "'<div class=\"demo\">'+T('app.reportDemo')+'</div><h4>'+T('app.reportTitle')+'</h4>'+"),
    ("'<div>To: DENR-EMB (draft) · Period: '+esc(c.freq)+' report · Generated '+today()+'</div>'+",
     "'<div>'+T('app.reportTo',{freq:esc(c.freq),date:today()})+'</div>'+"),
    ("'<h5>Item</h5><table><tr><td>Serial no.</td><td>'+esc(r[0].serial)+'</td></tr><tr><td>Import batch</td><td>'+esc(r[0].batch)+' · '+esc(r[0].qty)+' units · HS '+esc(r[0].hs)+'</td></tr><tr><td>Chemistry</td><td>'+esc(r[0].chem)+'</td></tr><tr><td>Waste code</td><td>'+esc(c.wasteCode)+' ('+esc(c.wasteClass)+')</td></tr><tr><td>Importer</td><td>'+esc(r[0].actor)+', '+esc(r[0].port)+'</td></tr>'+(r[2]?'<tr><td>Collection lot</td><td>'+esc(r[2].lot)+'</td></tr>':'')+'</table>'+",
     "'<h5>'+T('app.item')+'</h5><table><tr><td>'+T('app.serial')+'</td><td>'+esc(r[0].serial)+'</td></tr><tr><td>'+T('app.importBatch')+'</td><td>'+esc(r[0].batch)+' · '+esc(r[0].qty)+' '+T('app.units')+' · HS '+esc(r[0].hs)+'</td></tr><tr><td>'+T('app.chemistry')+'</td><td>'+esc(r[0].chem)+'</td></tr><tr><td>'+T('app.wasteCode')+'</td><td>'+esc(c.wasteCode)+' ('+esc(c.wasteClass)+')</td></tr><tr><td>'+T('app.importer')+'</td><td>'+esc(r[0].actor)+', '+esc(r[0].port)+'</td></tr>'+(r[2]?'<tr><td>'+T('app.collectionLot')+'</td><td>'+esc(r[2].lot)+'</td></tr>':'')+'</table>'+"),
    ("'<h5>Mass in / out per stage (kg)</h5><table><tr><th>Stage</th><th class=\"r\">Prev.</th><th class=\"r\">This</th><th class=\"r\">Δ</th></tr>'+rows+'</table>'+",
     "'<h5>'+T('app.massTable')+'</h5><table><tr><th>'+T('app.stage')+'</th><th class=\"r\">'+T('app.prev')+'</th><th class=\"r\">'+T('app.this')+'</th><th class=\"r\">'+T('app.delta')+'</th></tr>'+rows+'</table>'+"),
    ("'<h5>Documents</h5><table><tr><td>Hazardous waste manifest</td><td>'+(r[3]?esc(r[3].manifest)+' · '+esc(r[3].actor):'pending')+'</td></tr><tr><td>Receipt at yard</td><td>'+(r[4]?esc(r[4].actor)+' · '+esc(r[4].date):'pending')+'</td></tr>'+",
     "'<h5>'+T('app.documents')+'</h5><table><tr><td>'+T('app.hwm')+'</td><td>'+(r[3]?esc(r[3].manifest)+' · '+esc(r[3].actor):T('app.pending'))+'</td></tr><tr><td>'+T('app.yardReceipt')+'</td><td>'+(r[4]?esc(r[4].actor)+' · '+esc(r[4].date):T('app.pending'))+'</td></tr>'+"),
    ("'<tr><td>Certificate of Treatment</td><td>'+(p?esc(p.cot)+' · '+esc(p.cotDate)+' ('+Math.round((new Date(p.cotDate)-new Date(p.date))/864e5)+' days after receipt; limit '+c.cotDays+')':'pending')+'</td></tr>'+",
     "'<tr><td>'+T('app.cot')+'</td><td>'+(p?esc(p.cot)+' · '+esc(p.cotDate)+' ('+T('app.daysAfter',{n:Math.round((new Date(p.cotDate)-new Date(p.date))/864e5),limit:c.cotDays}):T('app.pending'))+'</td></tr>'+"),
    ("'<tr><td>Export</td><td>'+(x?esc(x.lot)+' · '+esc(x.kg)+' kg → '+esc(x.dest)+' · PIC '+esc(x.pic)+' · clearance '+esc(x.clear):'pending')+'</td></tr></table>';",
     "'<tr><td>'+T('app.export')+'</td><td>'+(x?esc(x.lot)+' · '+esc(x.kg)+' kg → '+esc(x.dest)+' · PIC '+esc(x.pic)+' · '+esc(x.clear):T('app.pending'))+'</td></tr></table>';"),
    ("h+='<h5>Treatment output</h5><table><tr><td>Received</td><td class=\"r\">'+esc(p.kg)+' kg</td></tr><tr><td>Black mass</td><td class=\"r\">'+esc(p.bm)+' kg ('+y.toFixed(1)+'%)</td></tr><tr><td>Metals</td><td class=\"r\">'+esc(p.met)+' kg</td></tr><tr><td>Plastics / separator</td><td class=\"r\">'+esc(p.pla)+' kg</td></tr><tr><td>Process loss</td><td class=\"r\">'+(num(p.kg)-num(p.bm)-num(p.met)-num(p.pla)).toFixed(1)+' kg</td></tr></table><div style=\"font-size:13px\">Expected black mass yield for '+r[0].chem+': '+rg[0]+'–'+rg[1]+'% (indicative literature values).</div>';}",
     "h+='<h5>'+T('app.treatment')+'</h5><table><tr><td>'+T('app.received')+'</td><td class=\"r\">'+esc(p.kg)+' kg</td></tr><tr><td>'+T('app.blackMass')+'</td><td class=\"r\">'+esc(p.bm)+' kg ('+y.toFixed(1)+'%)</td></tr><tr><td>'+T('app.metals')+'</td><td class=\"r\">'+esc(p.met)+' kg</td></tr><tr><td>'+T('app.plastics')+'</td><td class=\"r\">'+esc(p.pla)+' kg</td></tr><tr><td>'+T('app.loss')+'</td><td class=\"r\">'+(num(p.kg)-num(p.bm)-num(p.met)-num(p.pla)).toFixed(1)+' kg</td></tr></table><div style=\"font-size:13px\">'+T('app.yieldNote',{chem:r[0].chem,lo:rg[0],hi:rg[1]})+'</div>';}"),
    ("h+='<h5>Discrepancies &amp; notes</h5>'+(disc.length?'<ul style=\"padding-left:18px\">'+disc.map(function(d){return'<li>'+esc(d)+'</li>';}).join('')+'</ul>':'<div class=\"flag-ok\">None</div>');",
     "h+='<h5>'+T('app.notes')+'</h5>'+(disc.length?'<ul style=\"padding-left:18px\">'+disc.map(function(d){return'<li>'+esc(d)+'</li>';}).join('')+'</ul>':'<div class=\"flag-ok\">'+T('app.none')+'</div>');"),
    ("h+='<div style=\"font-size:13px;margin-top:10px\">Rules version: current PH rules (RA 6969, DAO 2013-22) as configured in Rules tab. Configurable for future DENR battery rules (RA 11697).</div></div><button class=\"btn confirm\" id=\"bRepDl\" style=\"margin-top:10px\">Save report as file</button>';return h;}",
     "h+='<div style=\"font-size:13px;margin-top:10px\">'+T('app.rulesVer')+'</div></div><button class=\"btn confirm\" id=\"bRepDl\" style=\"margin-top:10px\">'+T('app.saveReport')+'</button>';return h;}"),
    ("alert('Saving is not supported in this viewer.');",
     "alert(T('app.saveFail'));"),
    ("var h='<div class=\"set\"><div class=\"form\"><h3>Regulation settings</h3><div class=\"who\">Current PH rules preset. Edit to match new rules — checks and report update instantly.</div>'+",
     "var h='<div class=\"set\"><div class=\"form\"><h3>'+T('app.settingsTitle')+'</h3><div class=\"who\">'+T('app.settingsWho')+'</div>'+"),
    ("'<div class=\"grid2\"><div class=\"fld\"><label>Waste code</label><input id=\"s_wasteCode\" value=\"'+esc(c.wasteCode)+'\"></div><div class=\"fld\"><label>Report frequency</label><select id=\"s_freq\">'+['Monthly','Quarterly','Semi-annual','Annual'].map(function(o){return'<option'+(o===c.freq?' selected':'')+'>'+o+'</option>';}).join('')+'</select></div>'+",
     "'<div class=\"grid2\"><div class=\"fld\"><label>'+T('app.wasteCodeLbl')+'</label><input id=\"s_wasteCode\" value=\"'+esc(c.wasteCode)+'\"></div><div class=\"fld\"><label>'+T('app.freqLbl')+'</label><select id=\"s_freq\">'+['Monthly','Quarterly','Semi-annual','Annual'].map(function(o){return'<option value=\"'+o+'\"'+(o===c.freq?' selected':'')+'>'+window.BFPH.optLabel(o)+'</option>';}).join('')+'</select></div>'+"),
    ("'<div class=\"fld\" style=\"grid-column:1/-1\"><label>Waste class / legal basis</label><input id=\"s_wasteClass\" value=\"'+esc(c.wasteClass)+'\"></div>'+",
     "'<div class=\"fld\" style=\"grid-column:1/-1\"><label>'+T('app.wasteClassLbl')+'</label><input id=\"s_wasteClass\" value=\"'+esc(c.wasteClass)+'\"></div>'+"),
    ("'<div class=\"fld\"><label>Green below (%)</label><input id=\"s_green\" inputmode=\"decimal\" value=\"'+c.green+'\"></div><div class=\"fld\"><label>Red above (%)</label><input id=\"s_red\" inputmode=\"decimal\" value=\"'+c.red+'\"></div>'+",
     "'<div class=\"fld\"><label>'+T('app.greenLbl')+'</label><input id=\"s_green\" inputmode=\"decimal\" value=\"'+c.green+'\"></div><div class=\"fld\"><label>'+T('app.redLbl')+'</label><input id=\"s_red\" inputmode=\"decimal\" value=\"'+c.red+'\"></div>'+"),
    ("'<div class=\"fld\" style=\"grid-column:1/-1\"><label>COT deadline (days after receipt)</label><input id=\"s_cotDays\" inputmode=\"numeric\" value=\"'+c.cotDays+'\"></div></div>'+",
     "'<div class=\"fld\" style=\"grid-column:1/-1\"><label>'+T('app.cotLbl')+'</label><input id=\"s_cotDays\" inputmode=\"numeric\" value=\"'+c.cotDays+'\"></div></div>'+"),
    ("'<div class=\"fld\"><label>Black mass yield range (% of input) — indicative</label></div>';",
     "'<div class=\"fld\"><label>'+T('app.yieldLbl')+'</label></div>';"),
    ("h+='<button class=\"btn gh confirm\" id=\"sDef\">Restore current-rules preset</button><div class=\"note\">Thresholds are proposed working values, not legal requirements. Ready for upcoming DENR battery rules under RA 11697 (EVIDA) and future Basel battery guidance.</div></div></div>';return h;}",
     "h+='<button class=\"btn gh confirm\" id=\"sDef\">'+T('app.restore')+'</button><div class=\"note\">'+T('app.settingsNote')+'</div></div></div>';return h;}"),
    ("$('bRun').innerHTML='&#9654; Run full demo';",
     "$('bRun').innerHTML=T('slides.s5.run');"),
    ("$('bRun').innerHTML='&#9632; Stop demo';",
     "$('bRun').innerHTML=T('slides.s5.stop');"),
    ("$('bRun').innerHTML='&#9654; Run full demo again';",
     "$('bRun').innerHTML=T('slides.s5.runAgain');"),
    ("extra.push(['amb','Damaged battery: special packaging required (demo rule)']);",
     "extra.push(['amb',T('app.extra.damaged')]);"),
    ("extra.push(['amb','Not discharged: discharge before transport (demo rule)']);",
     "extra.push(['amb',T('app.extra.notDischarged')]);"),
    ("extra.push([yl,'Black mass yield '+y.toFixed(1)+'% (expected '+rg[0]+'–'+rg[1]+'% for '+ch+', indicative literature values)']);",
     "extra.push([yl,T('app.extra.yield',{y:y.toFixed(1),lo:rg[0],hi:rg[1],chem:ch})]);"),
    ("extra.push([loss>=0&&loss/a<0.15?'ok':'amb','Mass balance: process loss (electrolyte, moisture) '+loss.toFixed(1)+' kg = '+(loss/a*100).toFixed(1)+'%']);",
     "extra.push([loss>=0&&loss/a<0.15?'ok':'amb',T('app.extra.massBal',{kg:loss.toFixed(1),pct:(loss/a*100).toFixed(1)})]);"),
    ("extra.push([d<=+S.settings.cotDays&&d>=0?'ok':'red','COT issued '+d+' days after receipt (limit '+S.settings.cotDays+' days)']);",
     "extra.push([d<=+S.settings.cotDays&&d>=0?'ok':'red',T('app.extra.cot',{d:d,limit:S.settings.cotDays})]);"),
    ("pills=['<span class=\"sp\"><i style=\"background:#ffc04d;box-shadow:0 0 6px #ffc04d\"></i>SAMPLE PREVIEW</span>','<span class=\"sp\">LCO · Cebu &rarr; Manila</span>'];",
     "pills=['<span class=\"sp\"><i style=\"background:#ffc04d;box-shadow:0 0 6px #ffc04d\"></i>'+T('app.dash.sample')+'</span>','<span class=\"sp\">LCO · Cebu → Manila</span>'];"),
    ("var st=['registered','sold','collected','in transit','at yard','treated','exported'][n-1];",
     "var st=(window.BFPH.get('app.dash.st')||['registered','sold','collected','in transit','at yard','treated','exported'])[n-1];"),
    ("pills=['<span class=\"sp live\"><i></i>LIVE'+(running?' · demo':'')+'</span>','<span class=\"sp\"><i></i>'+st+'</span>','<span class=\"sp\">'+esc(r[0].chem)+' · '+esc(r[0].serial)+'</span>'];}",
     "pills=['<span class=\"sp live\"><i></i>'+T('app.dash.live')+(running?' · demo':'')+'</span>','<span class=\"sp\"><i></i>'+st+'</span>','<span class=\"sp\">'+esc(r[0].chem)+' · '+esc(r[0].serial)+'</span>'];}"),
    ("'<div class=\"w\"><small>Lot in</small><b>'+kin+'</b></div><div class=\"w\"><small>Latest weight</small><b>'+kout+'</b></div>'+",
     "'<div class=\"w\"><small>'+T('app.dash.lotIn')+'</small><b>'+kin+'</b></div><div class=\"w\"><small>'+T('app.dash.latest')+'</small><b>'+kout+'</b></div>'+"),
    ("'<div class=\"w '+dl+'\"><small>Max discrepancy</small><b>'+(Math.abs(disc)).toFixed(2)+'%</b></div><div class=\"w '+ylv+'\"><small>Black mass yield</small><b>'+yl+'</b></div>'+",
     "'<div class=\"w '+dl+'\"><small>'+T('app.dash.maxDisc')+'</small><b>'+(Math.abs(disc)).toFixed(2)+'%</b></div><div class=\"w '+ylv+'\"><small>'+T('app.dash.yield')+'</small><b>'+yl+'</b></div>'+"),
    ("'<div class=\"w\" style=\"grid-column:1/-1\"><small>Stage '+stage+'</small><div class=\"bar\"><i style=\"width:'+(sample?100:Math.round(n/7*100))+'%\"></i></div></div></div>';}",
     "'<div class=\"w\" style=\"grid-column:1/-1\"><small>'+T('app.dash.stage',{stage:stage})+'</small><div class=\"bar\"><i style=\"width:'+(sample?100:Math.round(n/7*100))+'%\"></i></div></div></div>';}"),
    ("s+='<div class=\"small\" style=\"margin-top:6px\"><span class=\"c-cy\">&#9679;</span> import &amp; sale &nbsp; <span class=\"c-gr\">&#9679;</span> collection &amp; transport &nbsp; <span class=\"c-or\">&#9679;</span> processing &amp; export · dashed = by sea</div><ul class=\"tl\">';",
     "s+='<div class=\"small\" style=\"margin-top:6px\">'+T('app.legendMap')+'</div><ul class=\"tl\">';"),
]
js_miss = []
for a, b in js_repls:
    if a not in t:
        js_miss.append(a[:90])
    else:
        t = t.replace(a, b, 1)
print("missing js replacements:", len(js_miss))
for m in js_miss:
    print("  ", m)

# Assistant: Polish keyword matching added to answer()
old_ans = "function answer(raw){var t=raw.toLowerCase().trim(),m;"
new_ans = """function answer(raw){var t=raw.toLowerCase().trim(),m;
 if(/skanuj|qr|skaner/.test(t)){act(function(){window.BFPH.openQr();});return{h:T('qr.help')};}
 if(/baterie demo|przykładow|sample batter|paszport/.test(t)){act(function(){go(9);});return{h:T('slides.s10.lead')};}
"""
if old_ans in t:
    t = t.replace(old_ans, new_ans, 1)
    print("added PL assistant keywords")

# html lang
t = t.replace('<html lang="en">', '<html lang="pl">', 1)

p.write_text(t)
print("wrote", p, "bytes", p.stat().st_size)
"""
Run patcher
"""
