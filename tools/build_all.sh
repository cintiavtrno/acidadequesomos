#!/bin/sh
# Reconstrói tudo na ordem certa e atualiza o index.html. Rodar de qualquer pasta: sh tools/build_all.sh
cd "$(dirname "$0")" || exit 1
set -e
python3 build_html.py && python3 build_casa_html.py && python3 build_rua_html.py && python3 build_quintal_html.py && python3 build_mundo_html.py && python3 build_rua96_html.py
python3 build_leve.py   # tira as imagens embutidas: index.html pequeno, ambientes/ e arquivos das pastas
python3 manifesto_pi.py   # lista do que o Orange Pi baixa (orangepi/manifesto.txt)
echo "index.html atualizado: $(ls -l ../index.html | awk '{print $5}') bytes (mais ambientes/*.js e as imagens das pastas)"
