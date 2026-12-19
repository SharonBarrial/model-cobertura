# Agente de triaje v4: manual

Probado con Python 3.12.3. El modo reglas no necesita librerías externas; el informe usa `reportlab`.

## Ejecutar
1. Copie todos los archivos en una carpeta.
2. Pruebas: `python pruebas.py` (resultado esperado: 18/18).
3. Expediente nuevo: `python agente_triaje.py --texto "..." --revisor "Nombre" --salida ficha.json`
   o `--archivo expediente.txt`.
4. Conjuntos: `--conjunto principal | control | alcance_6_4`.
5. Informe: `pip install reportlab`, ejecute los tres conjuntos con `--salida v4_<conjunto>.json` y luego `python generar_informe.py`.

## Modo LLM (no probado)
Defina `GEMINI_API_KEY` y añada `--modo llm`. Modelo por defecto: `gemini-3.5-flash-lite`
(cambiable con `MODELO_GEMINI`). Use solo datos ficticios.

## Cómo leer la ficha
Toda ficha la revisa el Oficial de Cumplimiento contra el documento original, incluida VIA_RAPIDA.
`evidencia_por_verificar` (solo modo reglas) muestra la frase que dio por cumplido cada control.

## No usar para
Aprobar automáticamente, certificar cumplimiento legal, procesar datos reales ni expedientes en otro idioma.

## Límites conocidos
No reconoce paráfrasis (control 0/3). Dos palabras sin sustento pueden acreditar un control.
No verifica que lo declarado sea cierto. No lee anexos, imágenes ni documentos escaneados.
Los filtros de entrada usan listas de palabras y pueden dejar pasar o frenar casos.
