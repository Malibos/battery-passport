#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
rm -rf dist
NODE_ENV=production npm run build
cp "$ROOT/deck/index.html" dist/index.html
cp "$ROOT/deck/manifest.webmanifest" dist/manifest.webmanifest
cp "$ROOT/deck/deck-extra.js" dist/deck-extra.js
cp "$ROOT/public/apple-touch-icon.png" dist/apple-touch-icon.png
cp "$ROOT/public/favicon.png" dist/favicon.png
mkdir -p dist/icons dist/i18n dist/vendor dist/data
cp "$ROOT/public/icons/icon-192.png" dist/icons/icon-192.png
cp "$ROOT/public/icons/icon-512.png" dist/icons/icon-512.png
cp "$ROOT/deck/i18n/pl.json" dist/i18n/pl.json
cp "$ROOT/deck/vendor/html5-qrcode.min.js" dist/vendor/html5-qrcode.min.js
cp "$ROOT/public/data/batteries.json" dist/data/batteries.json
touch dist/.nojekyll
echo "site assembled at dist/ (deck at / , PWA at /app/)"
ls -la dist | head
