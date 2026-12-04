#!/usr/bin/env bash
# Regenera las páginas y publica la web en Cloudflare Pages (proyecto "diverglobos").
# Uso:  ./publicar.sh
set -euo pipefail
cd "$(dirname "$0")"

python3 generar_paginas.py

# Copia solo lo que necesita la web (sin el README ni las fotos originales pesadas)
rm -rf dist
mkdir -p dist
cp -r ./*.html robots.txt css js fonts dist/
[ -f sitemap.xml ] && cp sitemap.xml dist/
mkdir -p dist/images
cp -r images/web dist/images/

npx wrangler pages deploy dist --project-name diverglobos --branch main --commit-dirty=true
