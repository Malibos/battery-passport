# Paszport baterii · Battery Flow PH

Mobilna aplikacja demo (PWA) paszportu baterii dla **EVENERGY ARKADIUSZ KWAS** (Arkadiusz Kwas).

Pokazuje kategorie danych z rozporządzenia UE **2023/1542** (art. 77–78, zał. XIII) oraz 8-etapowy łańcuch **Battery Flow PH** na Filipinach: Port (BOC) → sprzedaż → wyspa → zbierający → transport morski → yard → Manila (TSD) → **eksport black mass** (konwencja bazylejska).

**Wszystkie dane są przykładowe.** W interfejsie jest stały pasek „Dane przykładowe / Demo data”. Aplikacja nie twierdzi, że posiada certyfikaty, zgłoszenia DENR ani notyfikacje bazylejskie.

Live: **https://malibos.github.io/battery-passport/**

Działa od razu w przeglądarce (Safari / Chrome). Dodanie do ekranu początkowego jest opcjonalne.

## Otwórz na telefonie

1. Wejdź na https://malibos.github.io/battery-passport/
2. Na ekranie startowym dotknij jednej z **baterii demo** (kamera nie jest potrzebna).
3. Przełącznik **EN / PL** jest w prawym górnym rogu (domyślnie polski).

Skaner QR („Skanuj QR baterii”) używa kamery telefonu. Jeśli kamera nie zadziała, wpisz ID ręcznie albo wybierz kartę demo.

### Opcjonalnie: dodaj do ekranu początkowego (PWA)

**iPhone (Safari)**  
Udostępnij → **Do ekranu początkowego**.

**Android (Chrome)**  
Menu ⋮ → **Zainstaluj aplikację** (albo „Dodaj do ekranu głównego”).

Po pierwszej wizycie strona działa offline (service worker).

## Co jest w aplikacji

| Ekran | Co pokazuje |
| --- | --- |
| Start | Skaner QR, ręczne ID, 4 baterie demo |
| Paszport | Dane 2023/1542 + odznaki dostępu (publiczne / zainteresowani / organy) |
| Przepływ | 8 etapów CoC (data, miejsce, podmiot, masa kg, status) |
| Raport | Wzór bilansu masy DENR-EMB z łańcucha posiadania |
| Więcej | Ramy prawne, plan pilotażu, QR, kontakt |
| QR | Kod QR paszportu + udostępnianie |

Ramy prawne (skrót demo, nie porada prawna):

- PH: RA 6969, DAO 2013-22 (Li-ion = odpad niebezpieczny **M506**), DENR-EMB, konwencja bazylejska, RA 11697 EVIDA, RA 10173 (serwery w PH).
- **RA 11898 EPR obejmuje tylko opakowania z tworzyw — nie baterie.**
- UE: rozporządzenie 2023/1542; QR obowiązkowy od **18.02.2027** dla baterii przemysłowych > 2 kWh i EV.

Plan pilotażu (szkic): faza 1 jedna wyspa/trasa collector → faza 2 yard Manila → faza 3 eksport black mass.

## Edycja danych przykładowych

Plik: [`public/data/batteries.json`](public/data/batteries.json)

- `batteries[]` — paszport, skład, SoH, łańcuch 8 etapów.
- `stages[]` — etykiety Port … Eksport.
- Po zmianie: `npm run build` i push na `main` (GitHub Pages zbuduje stronę ponownie).

ID baterii demo: `DEMO-BP-CEB-001`, `DEMO-BP-CEB-002`, `DEMO-BP-MNL-003`, `DEMO-BP-EXP-004`.

## Lokalny podgląd

```bash
npm install
npm run dev
```

Produkcja (ścieżka `/battery-passport/`):

```bash
npm run build
npm run preview
```

Stack: Vite + React, statycznie, bez backendu.

## GitHub Pages

Workflow: [`.github/workflows/deploy.yml`](.github/workflows/deploy.yml) — build i deploy przy pushu na `main`.

Jeśli strona nie wstaje, w repozytorium GitHub:

1. **Settings → Pages**
2. **Build and deployment → Source:** ustaw **GitHub Actions** (nie „Deploy from a branch”).

Adres: `https://malibos.github.io/battery-passport/`
