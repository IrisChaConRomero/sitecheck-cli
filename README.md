# sitecheck-cli

Herramienta de línea de comandos en **Python** (sin dependencias externas) para comprobar la disponibilidad HTTP, la latencia y los días restantes de validez del certificado SSL de uno o varios servicios web.

## Características

- Comprobación de código HTTP (`2xx`/`3xx`) y medición de latencia en milisegundos.
- Inspección de fecha de expiración del certificado TLS/SSL.
- Salida en tabla legible o en formato `--json` para integrarlo en pipelines CI/CD.
- Código de salida estándar (`0` si todos responden OK, `1` si alguno falla).

## Uso

```bash
pip install -e .
sitecheck https://web-personal-cloudflare-tjs.pages.dev/ https://talentpulse-frontend-9p4e.onrender.com/
sitecheck https://example.com --json
```

## Tests

```bash
python -m unittest discover -s tests -v
```
