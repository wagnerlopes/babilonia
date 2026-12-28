#!/usr/bin/env bash

set -euo pipefail

mkdir -p quality

VERSION=$(mvn -q -ntp help:evaluate \
    -Dexpression=project.version \
    -DforceStdout)

BUILD_DATE=$(date -u '+%d/%m/%Y %H:%M UTC')

COMMIT_SHA="${GITHUB_SHA:-$(git rev-parse HEAD)}"

export VERSION BUILD_DATE COMMIT_SHA

# Copiar os arquivos visuais
cp quality-template/style.css quality/style.css

# Gerar os cards dos relatórios
CARDS_FILE=$(mktemp)
trap 'rm -f "$CARDS_FILE"' EXIT

add_report() {

    local title="$1"
    local description="$2"
    local path="$3"
    local icon="$4"

    if [ -f "quality/$path" ]; then

        cat >> "$CARDS_FILE" <<EOF
<div class="report-card">
    <h3>${icon} ${title}</h3>
    <p>${description}</p>
    <a href="${path}">Abrir relatório →</a>
</div>
EOF

    fi
}

add_report \
    "Cobertura de Testes" \
    "Relatório de cobertura de código JaCoCo." \
    "coverage/index.html" \
    "📊"

add_report \
    "Documentação Java" \
    "Documentação técnica gerada pelo Javadoc." \
    "javadocs/index.html" \
    "📚"

add_report \
    "Checkstyle" \
    "Verificação dos padrões de código." \
    "checkstyle.html" \
    "✅"

add_report \
    "SpotBugs" \
    "Análise estática de possíveis problemas." \
    "spotbugs.html" \
    "🔍"

if [ ! -s "$CARDS_FILE" ]; then
    echo '<p>Nenhum relatório disponível nesta publicação.</p>' \
        > "$CARDS_FILE"
fi

# Substituir marcadores do template
python3 - "$CARDS_FILE" <<'PY'
import os
import pathlib
import sys

template = pathlib.Path("quality-template/index.html")
output = pathlib.Path("quality/index.html")

html = template.read_text(encoding="utf-8")
cards = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")

for key in ("VERSION", "BUILD_DATE", "COMMIT_SHA"):
    html = html.replace("{{" + key + "}}", os.environ[key])

html = html.replace("{{REPORT_CARDS}}", cards)

output.write_text(html, encoding="utf-8")
PY

echo "Portal de Qualidade gerado com sucesso."
