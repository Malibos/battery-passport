-- Battery Flow PH / battery passport lifecycle schema (D1 / SQLite)

CREATE TABLE companies (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  country TEXT NOT NULL,
  tax_id TEXT,
  role TEXT NOT NULL CHECK (role IN (
    'importer',
    'manufacturer',
    'distributor',
    'collector',
    'recycler',
    'processor',
    'transporter'
  )),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX idx_companies_country ON companies (country);
CREATE INDEX idx_companies_role ON companies (role);
CREATE INDEX idx_companies_name ON companies (name);

CREATE TABLE batteries (
  id TEXT PRIMARY KEY,
  category TEXT NOT NULL,
  chemistry TEXT NOT NULL,
  composition_json TEXT NOT NULL DEFAULT '{}',
  capacity_kwh REAL,
  weight_kg REAL NOT NULL,
  manufacturer TEXT,
  placing_on_market_company_id TEXT REFERENCES companies (id),
  placing_on_market_date TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX idx_batteries_category ON batteries (category);
CREATE INDEX idx_batteries_chemistry ON batteries (chemistry);
CREATE INDEX idx_batteries_company ON batteries (placing_on_market_company_id);
CREATE INDEX idx_batteries_pom_date ON batteries (placing_on_market_date);

CREATE TABLE lifecycle_events (
  id TEXT PRIMARY KEY,
  battery_id TEXT NOT NULL REFERENCES batteries (id) ON DELETE CASCADE,
  type TEXT NOT NULL CHECK (type IN (
    'import',
    'storage',
    'sale',
    'collection',
    'transport',
    'treatment',
    'recycling',
    'disposal',
    'export'
  )),
  location TEXT,
  actor_company_id TEXT REFERENCES companies (id),
  mass_kg REAL,
  occurred_at TEXT NOT NULL,
  document_ref TEXT,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX idx_events_battery ON lifecycle_events (battery_id);
CREATE INDEX idx_events_type ON lifecycle_events (type);
CREATE INDEX idx_events_company ON lifecycle_events (actor_company_id);
CREATE INDEX idx_events_occurred ON lifecycle_events (occurred_at);
CREATE INDEX idx_events_location ON lifecycle_events (location);
