# Battery Passport API (szkic)

Cloudflare Workers + D1. REST CRUD dla firm, baterii i zdarzeń cyklu życia
(import, magazynowanie, sprzedaż, zbiórka, transport, obróbka, recykling,
unieszkodliwianie, eksport) z lokalizacją, firmą, masą kg, znacznikiem czasu
i referencją dokumentu. `GET /reports/mass-balance` to szkic bilansu masy
(DENR-EMB / BDO) — nie zgłoszenie urzędowe.

Front (`/` i `/app`) **nie** jest podpięty do tego API. Brak sekretów.
Worker nie jest wdrażany w tej wersji.

## Wymagania

- Node 20+
- [Wrangler](https://developers.cloudflare.com/workers/wrangler/) (`npx wrangler`)

## Lokalnie

```bash
cd backend
npm install
npx wrangler types
npx wrangler d1 migrations apply battery-passport --local
npx wrangler d1 execute battery-passport --local --file=seed/seed.sql
npx wrangler dev
```

API: `http://127.0.0.1:8787`

Przykłady:

```bash
curl http://127.0.0.1:8787/health
curl http://127.0.0.1:8787/companies
curl 'http://127.0.0.1:8787/batteries?q=DEMO-BP'
curl 'http://127.0.0.1:8787/events?type=storage'
curl 'http://127.0.0.1:8787/events?type=sale'
curl 'http://127.0.0.1:8787/events?type=recycling'
curl 'http://127.0.0.1:8787/reports/mass-balance?from=2025-01-01&to=2026-12-31'
```

Specyfikacja: [openapi.yaml](./openapi.yaml)

## Późniejszy deploy (nie teraz)

1. `npx wrangler d1 create battery-passport`
2. Wstaw prawdziwe `database_id` w `wrangler.jsonc` (zastąp placeholder).
3. `npx wrangler d1 migrations apply battery-passport --remote`
4. `npx wrangler d1 execute battery-passport --remote --file=seed/seed.sql`
5. `npx wrangler deploy`

Konto Cloudflare i `npx wrangler login` są wymagane dopiero wtedy.
Żadnych tokenów ani sekretów nie commitujemy.

## Model

- `companies` — importer / producent / dystrybutor / zbierający / recykler / procesor / transporter
- `batteries` — ID paszportu, chemia, skład JSON, masa, firma wprowadzenia na rynek
- `lifecycle_events` — typ, lokalizacja, aktor, masa, `occurred_at`, dokument

Seed odpowiada próbkom z PWA: `DEMO-BP-CEB-001`, `DEMO-BP-CEB-002`,
`DEMO-BP-MNL-003`, `DEMO-BP-EXP-004`.
