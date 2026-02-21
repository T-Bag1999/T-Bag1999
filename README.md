# Psychologische test scorer + rapportgenerator

Dit project bevat een eenvoudige **MVP** waarmee je:

1. testantwoorden omzet naar een **ruwe score**;
2. een kopieerbare regel genereert voor gebruik in **ANDI Norms**;
3. een eerste **automatisch rapport** opbouwt op basis van score + norminschatting.

## Structuur

- `psych_tool.py` – CLI-tool met scoreberekening, normclassificatie en rapportoutput.
- `examples/test_definition.json` – voorbeeld van een testdefinitie.
- `examples/session.json` – voorbeeld van een afname/sessie.
- `tests/test_psych_tool.py` – unittests.

## Gebruik

```bash
python psych_tool.py \
  --session examples/session.json \
  --test examples/test_definition.json \
  --csv output.csv \
  --report rapport.txt
```

Na uitvoeren krijg je in de terminal:
- ruwe score
- geschatte T-score
- classificatie
- een tab-gescheiden regel die je direct kunt plakken in een spreadsheet/ANDI-werkblad

## Inputformaat

### Testdefinitie

- `items`: lijst van vragen/items met toegestane antwoordwaarden (`allowed`)
- optioneel `reverse: true` voor omgekeerd gescoorde items
- `norms.mean` en `norms.std` voor eenvoudige T-score-inschatting

### Sessiebestand

- `participant`: id, naam, leeftijd, geslacht
- `test_name`
- `responses`: key-value per item-id

## Volgende stappen

- Koppeling maken met jouw echte testbatterij.
- Exporteerformaat afstemmen op jouw ANDI Norms workflow.
- Rapporttekst uitbreiden per testtype (klinisch sjabloon per instrument).
- Eventueel webinterface bouwen voor nog sneller invoeren.
