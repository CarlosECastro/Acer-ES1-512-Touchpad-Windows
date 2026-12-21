#!/bin/sh
# Genera paper/informe-touchpad-elan0501.pdf a partir de README.md (requiere pandoc y xelatex).
set -e
export LC_ALL=C.UTF-8 LANG=C.UTF-8
cd "$(dirname "$0")/.."
cat > /tmp/hdr.tex <<'TEX'
\usepackage{graphicx}
\setkeys{Gin}{width=\linewidth,keepaspectratio}
\usepackage[font=small]{caption}
\usepackage{fvextra}
\DefineVerbatimEnvironment{Highlighting}{Verbatim}{breaklines,commandchars=\\\{\}}
\fvset{breaklines=true}
\usepackage{longtable,booktabs,array}
\usepackage{etoolbox}
\AtBeginEnvironment{longtable}{\footnotesize}
\usepackage{xurl}
\usepackage{fancyhdr}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small Touchpad ELAN0501 (I2C-HID) en Windows 11 IoT --- Acer Aspire ES1-512}
\fancyfoot[C]{\thepage}
\usepackage{titlesec}
\titleformat{\section}{\large\bfseries}{}{0em}{}
TEX
sed '1d' README.md | pandoc -f markdown-citations-smart-implicit_figures-tex_math_dollars-raw_tex --columns=60 -o paper/informe-touchpad-elan0501.pdf \
  --pdf-engine=xelatex --resource-path=. -H /tmp/hdr.tex \
  -V mainfont="DejaVu Serif" -V monofont="DejaVu Sans Mono" -V fontsize=10pt \
  -V geometry:margin=2.2cm -V lang=es -V colorlinks=true -V linkcolor=blue -V urlcolor=blue \
  --metadata title="Touchpad ELAN0501 (I2C-HID) no detectado en Windows 11 IoT Enterprise sobre Intel Bay Trail: diagnóstico y resolución mediante instalación manual del controlador Intel Serial IO I2C (Acer Aspire ES1-512)" \
  --metadata author="Carlos E. Castro" --metadata date="20 de diciembre de 2026"
