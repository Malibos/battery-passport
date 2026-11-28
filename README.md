# Battery Flow PH

Demo **Battery Flow PH** dla **EVENERGY ARKADIUSZ KWAS** (Arkadiusz Kwas): łańcuch posiadania baterii litowych na Filipinach, od portu do eksportu black mass.

Wersja 1 jest **wyłącznie po polsku** (start + testy właściciela). Angielski na Filipiny przychodzi później, jako osobny krok — bez przełącznika języka i bez plików EN.

Live: **https://malibos.github.io/battery-passport/**

Strona główna to oryginalna talia slajdów Battery Flow PH (wygląd zachowany) plus skan QR i cztery baterie przykładowe. Przesuwaj w lewo/prawo albo użyj ← →. Opcjonalnie: dodaj do ekranu początkowego.

Paszport baterii (PWA) jest pod **https://malibos.github.io/battery-passport/app/**

Wszystkie nazwy, masy i numery dokumentów to dane przykładowe.

## Otwórz na telefonie

1. Otwórz https://malibos.github.io/battery-passport/
2. Przesuń slajdy albo stuknij strzałki.
3. **Skanuj QR** albo wejdź na ostatni slajd i wybierz baterię demo.

**iPhone (Safari):** Udostępnij → Dodaj do ekranu początkowego.  
**Android (Chrome):** ⋮ → Dodaj do ekranu początkowego / Zainstaluj aplikację.

## Źródło talii

[`deck/index.html`](deck/index.html) (samowystarczalna: fonty i ilustracje są wbudowane).  
Teksty UI: [`deck/i18n/pl.json`](deck/i18n/pl.json).

Lokalny zestaw:

```bash
npm install
bash scripts/prepare-site.sh
python3 -m http.server 4173 --directory dist
```

## Paszport PWA (`/app/`)

Vite + React. Domyślny i jedyny widoczny język: polski. Baterie demo: `public/data/batteries.json`.

```bash
npm install
npm run dev
```

## Backend (szkic, nie wdrożony)

Cloudflare Workers + D1 w [`backend/`](backend/). REST CRUD dla firm, baterii i zdarzeń cyklu życia (w tym magazynowanie, sprzedaż, recykling i unieszkodliwianie z lokalizacją i znacznikiem czasu). `GET /reports/mass-balance` to szkic bilansu masy (DENR-EMB / BDO). Front nie jest podpięty.

```bash
cd backend
npm install
npx wrangler types
npx wrangler d1 migrations apply battery-passport --local
npx wrangler d1 execute battery-passport --local --file=seed/seed.sql
npx wrangler dev
```

Szczegóły: [`backend/README.md`](backend/README.md) · spec: [`backend/openapi.yaml`](backend/openapi.yaml)

## GitHub Pages

Push na `main` uruchamia [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml): buduje talię w `/` i PWA w `/app/`, publikuje gałąź `gh-pages`.
