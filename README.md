# Bloch — Apologie pour l'histoire | Apología de la historia

Traducción automática francés→español del libro *Apologie pour l'histoire ou Métier d'historien* de **Marc Bloch**, con visualización bilingüe lado a lado.

## Resultado

El archivo [`bloch_side_by_side.html`](bloch_side_by_side.html) contiene las 271 secciones del libro en dos columnas: francés (original) a la izquierda, español (traducción DeepL) a la derecha. Diseño limpio e imprimible.

## Uso

### Requisitos

```bash
pip install pdfplumber deepl
```

### Ejecución

```bash
export DEEPL_API_KEY="tu_api_key_aqui"
export PDF_PATH="ruta/al/archivo.pdf"   # opcional, por defecto busca en el directorio actual
python translate_bloch.py
```

En Windows (PowerShell):

```powershell
$env:DEEPL_API_KEY = "tu_api_key_aqui"
python translate_bloch.py
```

## Cómo funciona

1. **Extracción** — `pdfplumber` lee el PDF página a página y reconstruye párrafos detectando finales de oración + inicio en mayúscula.
2. **Traducción** — cada párrafo se envía a la API de DeepL (`FR` → `ES`).
3. **HTML** — se genera una tabla de dos columnas alineadas párrafo a párrafo, con estilos imprimibles.

## Tecnologías

- [`pdfplumber`](https://github.com/jsvine/pdfplumber)
- [`deepl`](https://github.com/DeepLcom/deepl-python) (API gratuita o Pro)
