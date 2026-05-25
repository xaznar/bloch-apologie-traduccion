import sys
import os
import pdfplumber
import deepl
import html
import re

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PDF_PATH = os.environ.get("PDF_PATH", "M_Bloch_Apologie_pour_lhistoire_ou_metie.pdf")
OUTPUT_PATH = os.environ.get("OUTPUT_PATH", "bloch_side_by_side.html")
DEEPL_API_KEY = os.environ.get("DEEPL_API_KEY")

if not DEEPL_API_KEY:
    print("ERROR: define la variable de entorno DEEPL_API_KEY antes de ejecutar.")
    sys.exit(1)


def extract_paragraphs(pdf_path):
    raw_lines = []
    with pdfplumber.open(pdf_path) as pdf:
        print(f"   PDF tiene {len(pdf.pages)} paginas.")
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                raw_lines.extend(text.splitlines())

    if not raw_lines:
        print("   AVISO: no se pudo extraer texto (PDF puede ser imagen escaneada).")
        return []

    # Fix hyphenated word-breaks across lines
    merged = []
    i = 0
    while i < len(raw_lines):
        line = raw_lines[i].rstrip()
        if line.endswith("-") and i + 1 < len(raw_lines):
            next_line = raw_lines[i + 1].strip()
            if next_line and next_line[0].islower():
                merged.append(line[:-1] + next_line)
                i += 2
                continue
        merged.append(line)
        i += 1

    paragraphs = []
    current = []
    sentence_end = re.compile(r"[.!?:»]\s*$")
    page_header = re.compile(r"^\s*\d+\s*$")

    for line in merged:
        stripped = line.strip()
        if not stripped or page_header.match(stripped):
            if current:
                para = " ".join(current).strip()
                if len(para) > 30:
                    paragraphs.append(para)
                current = []
            continue

        if current:
            prev = current[-1]
            starts_new = (
                sentence_end.search(prev)
                and stripped[0].isupper()
                and len(prev) > 40
            )
            if starts_new:
                para = " ".join(current).strip()
                if len(para) > 30:
                    paragraphs.append(para)
                current = [stripped]
            else:
                current.append(stripped)
        else:
            current.append(stripped)

    if current:
        para = " ".join(current).strip()
        if len(para) > 30:
            paragraphs.append(para)

    if len(paragraphs) < 5:
        print("   Usando segmentacion alternativa por oraciones...")
        all_text = " ".join(
            l.strip() for l in merged if l.strip() and not page_header.match(l.strip())
        )
        sentences = re.split(r"(?<=[.!?»])\s+(?=[A-ZÁÉÍÓÚÀÂÄÈÊËÎÏÔÙÛÜ])", all_text)
        chunk_size = 3
        paragraphs = []
        for j in range(0, len(sentences), chunk_size):
            chunk = " ".join(sentences[j : j + chunk_size]).strip()
            if chunk:
                paragraphs.append(chunk)

    return paragraphs


def translate_paragraphs(paragraphs, api_key):
    translator = deepl.Translator(api_key)
    translated = []
    total = len(paragraphs)
    for i, para in enumerate(paragraphs, 1):
        print(f"   Traduciendo {i}/{total}...", end="\r", flush=True)
        result = translator.translate_text(para, source_lang="FR", target_lang="ES")
        translated.append(result.text)
    print(f"   Traduccion completa ({total} parrafos).          ")
    return translated


def build_html(fr_paragraphs, es_paragraphs, output_path):
    rows = []
    for fr, es in zip(fr_paragraphs, es_paragraphs):
        fr_esc = html.escape(fr)
        es_esc = html.escape(es)
        rows.append(f"""
        <tr>
          <td class="fr">{fr_esc}</td>
          <td class="es">{es_esc}</td>
        </tr>""")

    rows_html = "\n".join(rows)

    doc = f"""<!DOCTYPE html>
<html lang="fr-es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Marc Bloch - Apologie pour l'histoire | Apologia de la historia</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: Georgia, "Times New Roman", serif;
      font-size: 11pt;
      line-height: 1.6;
      color: #1a1a1a;
      background: #fff;
      padding: 1cm 0;
    }}
    h1 {{
      text-align: center;
      font-size: 14pt;
      margin: 1em auto 0.3em;
      max-width: 90%;
    }}
    .subtitle {{
      text-align: center;
      font-size: 10pt;
      color: #555;
      margin-bottom: 1.5em;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    thead th {{
      padding: 6px 16px;
      background: #f5f5f5;
      border-bottom: 2px solid #333;
      font-size: 10pt;
      letter-spacing: 0.05em;
      text-transform: uppercase;
    }}
    thead th.fr-head {{ text-align: left; width: 50%; }}
    thead th.es-head {{ text-align: left; width: 50%; border-left: 1px solid #ccc; }}
    td {{
      padding: 10px 16px;
      vertical-align: top;
      border-bottom: 1px solid #e8e8e8;
      text-align: justify;
    }}
    td.es {{ border-left: 1px solid #ccc; }}
    tr:hover td {{ background: #fafaf7; }}
    @media print {{
      body {{ padding: 0; font-size: 10pt; }}
      tr {{ page-break-inside: avoid; }}
      tr:hover td {{ background: transparent; }}
      thead {{ display: table-header-group; }}
    }}
  </style>
</head>
<body>
  <h1>Marc Bloch &mdash; <em>Apologie pour l&apos;histoire ou M&eacute;tier d&apos;historien</em></h1>
  <p class="subtitle">Fran&ccedil;ais (original) &middot; Espa&ntilde;ol (traducci&oacute;n DeepL)</p>
  <table>
    <thead>
      <tr>
        <th class="fr-head">Fran&ccedil;ais</th>
        <th class="es-head">Espa&ntilde;ol</th>
      </tr>
    </thead>
    <tbody>
{rows_html}
    </tbody>
  </table>
</body>
</html>
"""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(doc)


def main():
    print("1. Extrayendo texto del PDF...")
    paragraphs = extract_paragraphs(PDF_PATH)
    print(f"   {len(paragraphs)} parrafos extraidos.")

    if not paragraphs:
        print("ERROR: No se extrajo texto. El PDF puede ser una imagen escaneada.")
        return

    print("2. Traduciendo con DeepL (FR -> ES)...")
    translated = translate_paragraphs(paragraphs, DEEPL_API_KEY)

    print("3. Generando HTML...")
    build_html(paragraphs, translated, OUTPUT_PATH)
    print(f"   Guardado en: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
