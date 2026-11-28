-- Sample data aligned with public/data/batteries.json (demo only).

INSERT INTO companies (id, name, country, tax_id, role) VALUES
  ('co-evenergy', 'EVENERGY ARKADIUSZ KWAS (demo)', 'PL', 'PL-DEMO-NIP-0001', 'manufacturer'),
  ('co-boc-cebu', 'BOC · importer Cebu (demo)', 'PH', 'PH-TIN-DEMO-BOC-CEB', 'importer'),
  ('co-boc-mnl', 'BOC · importer Manila (demo)', 'PH', 'PH-TIN-DEMO-BOC-MNL', 'importer'),
  ('co-dealer-cebu', 'Dealer EV Cebu (demo)', 'PH', 'PH-TIN-DEMO-DLR-CEB', 'distributor'),
  ('co-shop-etrike', 'Sklep e-trike Cebu (demo)', 'PH', 'PH-TIN-DEMO-LMT-CEB', 'distributor'),
  ('co-ess-int', 'Integrator ESS (demo)', 'PH', 'PH-TIN-DEMO-ESS', 'distributor'),
  ('co-collector-ceb', 'Collector kooperatywa Cebu (demo)', 'PH', 'PH-TIN-DEMO-COL-CEB', 'collector'),
  ('co-collector-pal', 'Collector Palawan (demo)', 'PH', 'PH-TIN-DEMO-COL-PAL', 'collector'),
  ('co-collector-boh', 'Collector Bohol (demo)', 'PH', 'PH-TIN-DEMO-COL-BOH', 'collector'),
  ('co-armator', 'Armator (demo)', 'PH', 'PH-TIN-DEMO-SEA', 'transporter'),
  ('co-yard-mnl', 'Operator yard Manila (demo)', 'PH', 'PH-TIN-DEMO-YARD', 'processor'),
  ('co-tsd-mnl', 'Obiekt TSD Metro Manila (demo)', 'PH', 'PH-TIN-DEMO-TSD', 'recycler'),
  ('co-exporter', 'Eksporter / recykler (demo)', 'PH', 'PH-TIN-DEMO-EXP', 'recycler');

INSERT INTO batteries (
  id, category, chemistry, composition_json, capacity_kwh, weight_kg,
  manufacturer, placing_on_market_company_id, placing_on_market_date
) VALUES
  (
    'DEMO-BP-CEB-001', 'ev', 'LFP',
    '{"materials":[{"name":"Katoda LFP","pct":32},{"name":"Grafit / anoda","pct":18},{"name":"Elektrolit","pct":12},{"name":"Aluminium / miedź","pct":22},{"name":"Obudowa i BMS","pct":16}],"criticalRawMaterials":{"Li":1.1,"Co":0.0,"Ni":0.0,"Pb":0.0}}',
    105.4, 428, 'EVENERGY ARKADIUSZ KWAS (demo)', 'co-boc-cebu', '2024-06-02'
  ),
  (
    'DEMO-BP-CEB-002', 'ev', 'NMC',
    '{"materials":[{"name":"Katoda NMC","pct":28},{"name":"Grafit / anoda","pct":16},{"name":"Elektrolit","pct":14},{"name":"Aluminium / miedź","pct":24},{"name":"Obudowa i BMS","pct":18}],"criticalRawMaterials":{"Li":1.8,"Co":4.2,"Ni":12.1,"Pb":0.0}}',
    72.0, 312, 'EVENERGY ARKADIUSZ KWAS (demo)', 'co-boc-cebu', '2023-12-14'
  ),
  (
    'DEMO-BP-MNL-003', 'industrial', 'LFP',
    '{"materials":[{"name":"Katoda LFP","pct":34},{"name":"Grafit / anoda","pct":17},{"name":"Elektrolit","pct":11},{"name":"Aluminium / miedź","pct":20},{"name":"Obudowa / HVAC / BMS","pct":18}],"criticalRawMaterials":{"Li":1.2,"Co":0.0,"Ni":0.0,"Pb":0.0}}',
    250.0, 1680, 'EVENERGY ARKADIUSZ KWAS (demo)', 'co-boc-mnl', '2022-10-05'
  ),
  (
    'DEMO-BP-EXP-004', 'lmt', 'LFP',
    '{"materials":[{"name":"Katoda LFP","pct":30},{"name":"Grafit / anoda","pct":19},{"name":"Elektrolit","pct":13},{"name":"Aluminium / miedź","pct":21},{"name":"Obudowa i BMS","pct":17}],"criticalRawMaterials":{"Li":1.0,"Co":0.0,"Ni":0.0,"Pb":0.0}}',
    3.2, 38, 'EVENERGY ARKADIUSZ KWAS (demo)', 'co-boc-cebu', '2021-07-19'
  );

INSERT INTO lifecycle_events (id, battery_id, type, location, actor_company_id, mass_kg, occurred_at, document_ref, notes) VALUES
  ('ev-001-import', 'DEMO-BP-CEB-001', 'import', 'Port of Cebu, PH', 'co-boc-cebu', 428, '2024-06-02T08:00:00Z', 'SAD/BOC-DEMO-001', 'Wjazd importowy. SAD/BOC — rekord poglądowy.'),
  ('ev-001-storage', 'DEMO-BP-CEB-001', 'storage', 'Cebu bonded warehouse (demo)', 'co-boc-cebu', 428, '2024-06-03T10:00:00Z', 'WH-CEB-DEMO-001', 'Składowanie po odprawie, przed sprzedażą.'),
  ('ev-001-sale', 'DEMO-BP-CEB-001', 'sale', 'Cebu City, PH', 'co-dealer-cebu', 428, '2024-06-18T09:30:00Z', 'INV-DEMO-001', 'Montaż w autobusie elektrycznym.'),

  ('ev-002-import', 'DEMO-BP-CEB-002', 'import', 'Port of Cebu, PH', 'co-boc-cebu', 312, '2023-12-14T07:00:00Z', 'SAD/BOC-DEMO-002', 'Import EV van pack.'),
  ('ev-002-storage', 'DEMO-BP-CEB-002', 'storage', 'Mandaue yard (demo)', 'co-dealer-cebu', 312, '2023-12-20T11:00:00Z', 'WH-MDE-DEMO-002', 'Składowanie u dealera.'),
  ('ev-002-sale', 'DEMO-BP-CEB-002', 'sale', 'Mandaue, Cebu', 'co-dealer-cebu', 312, '2024-01-09T14:00:00Z', 'INV-DEMO-002', 'Sprzedaż flocie logistycznej.'),
  ('ev-002-collect', 'DEMO-BP-CEB-002', 'collection', 'Mactan collection point', 'co-collector-ceb', 308, '2026-09-03T06:45:00Z', 'M506-COL-DEMO-002', 'Odbiór EOS. Ubytek 4 kg (obudowa). M506.'),

  ('ev-003-import', 'DEMO-BP-MNL-003', 'import', 'Port of Manila, PH', 'co-boc-mnl', 1680, '2022-10-05T06:00:00Z', 'SAD/BOC-DEMO-003', 'Import ESS > 2 kWh.'),
  ('ev-003-sale', 'DEMO-BP-MNL-003', 'sale', 'Quezon City', 'co-ess-int', 1680, '2022-10-28T10:00:00Z', 'INV-DEMO-003', 'Sprzedaż projektowa.'),
  ('ev-003-collect', 'DEMO-BP-MNL-003', 'collection', 'Palawan collection', 'co-collector-pal', 1665, '2026-04-16T08:00:00Z', 'M506-COL-DEMO-003', 'EOS. M506.'),
  ('ev-003-transport', 'DEMO-BP-MNL-003', 'transport', 'Palawan → Manila', 'co-armator', 1665, '2026-05-02T16:00:00Z', 'HWM-DEMO-003', 'Rejs konsolidacyjny.'),
  ('ev-003-storage', 'DEMO-BP-MNL-003', 'storage', 'Manila yard', 'co-yard-mnl', 1665, '2026-05-11T09:00:00Z', 'YARD-LOT-DEMO-003', 'Konsolidacja partii TSD.'),

  ('ev-004-import', 'DEMO-BP-EXP-004', 'import', 'Port of Cebu, PH', 'co-boc-cebu', 38, '2021-07-19T08:00:00Z', 'SAD/BOC-DEMO-004', 'Import pack LMT.'),
  ('ev-004-sale', 'DEMO-BP-EXP-004', 'sale', 'Cebu City', 'co-shop-etrike', 38, '2021-08-02T11:00:00Z', 'INV-DEMO-004', 'Sprzedaż detaliczna.'),
  ('ev-004-collect', 'DEMO-BP-EXP-004', 'collection', 'Tagbilaran collection', 'co-collector-boh', 37, '2026-01-14T07:30:00Z', 'M506-COL-DEMO-004', 'M506.'),
  ('ev-004-transport', 'DEMO-BP-EXP-004', 'transport', 'Bohol → Manila', 'co-armator', 37, '2026-01-28T15:00:00Z', 'HWM-DEMO-004', 'Wsad zbiorczy.'),
  ('ev-004-storage', 'DEMO-BP-EXP-004', 'storage', 'Manila yard', 'co-yard-mnl', 37, '2026-02-03T09:00:00Z', 'YARD-LOT-DEMO-004', 'Konsolidacja LMT.'),
  ('ev-004-treat', 'DEMO-BP-EXP-004', 'treatment', 'Metro Manila TSD (demo)', 'co-tsd-mnl', 37, '2026-03-20T10:00:00Z', 'COT-DEMO-004', 'Obróbka → black mass 16 kg. Nie jest to recykler UE.'),
  ('ev-004-recycle', 'DEMO-BP-EXP-004', 'recycling', 'Metro Manila TSD (demo)', 'co-tsd-mnl', 16, '2026-03-21T12:00:00Z', 'BM-OUT-DEMO-004', 'Wyjście black mass po obróbce.'),
  ('ev-004-dispose', 'DEMO-BP-EXP-004', 'disposal', 'Metro Manila TSD (demo)', 'co-tsd-mnl', 21, '2026-03-21T14:00:00Z', 'DISP-DEMO-004', 'Frakcja nienadająca się do recyklingu — unieszkodliwianie na TSD.'),
  ('ev-004-export', 'DEMO-BP-EXP-004', 'export', 'Eksport black mass (demo, Basel)', 'co-exporter', 16, '2026-04-08T04:00:00Z', 'PIC-DEMO / EXP-CLR-DEMO-004', 'Krok końcowy: wywóz black mass. Brak prawdziwej notyfikacji bazylejskiej.');
