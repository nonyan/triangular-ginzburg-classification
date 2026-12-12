#!/bin/sh
set -eu
cd "$(dirname "$0")"
uplatex -interaction=nonstopmode -halt-on-error main.tex
uplatex -interaction=nonstopmode -halt-on-error main.tex
dvipdfmx -o main.pdf main.dvi
