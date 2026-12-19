"""Genera informe_pruebas_v4.pdf desde los JSON. Requiere reportlab."""
import json
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer

def j(f): return json.load(open(f, encoding="utf-8"))
S = getSampleStyleSheet()
small = S["BodyText"].clone("s", fontSize=7.5, leading=9)
P = lambda t, s=small: Paragraph(escape(str(t)), s)
story = []
def h(t): story.append(Paragraph(escape(t), S["Heading2"]))
def p(t): story.append(P(t, S["BodyText"]))

def tabla(res, textos=None):
    head = ["Caso", "Estado", "Riesgo / dictamen obtenido", "Brechas obtenidas", "Fallos"]
    if textos: head[0] = "Entrada"
    filas = [[P(x) for x in head]]
    for x in res:
        filas.append([P(f"{x['id']}: {textos[x['id']]}" if textos else f"{x['id']} {x['nombre']}"),
                      P("PASA" if x["aprobado"] else "FALLA"),
                      P(f"{x['riesgo'] or '-'} / {x['dictamen']}" + "".join(f" ({a})" for a in x.get("alertas", []))),
                      P(", ".join(x["brechas"]) or "-"), P("; ".join(x["fallos"]) or "-")])
    t = Table(filas, colWidths=[140 if textos else 110, 42, 110, 100, 123 if not textos else 93], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0,0), (-1,-1), .4, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP"),
                           ("BACKGROUND", (0,0), (-1,0), colors.lightgrey)]))
    story.extend([t, Spacer(1, 8)])

def ronda(titulo, d):
    h(titulo)
    p(f"Ejecutado (UTC): {d['ejecutado_utc']}. " + ", ".join(f"{k}: {v}" for k, v in d["resumen"].items()))
    tabla(d["resultados"])

L = j("logs_rondas.json")
story.append(Paragraph("Evidencia de pruebas: agente de triaje (CrediFuturo, ficticia)", S["Title"]))
p("Todas las ejecuciones son en modo reglas (sin modelo de lenguaje). El modo LLM está programado y NO se ha probado. "
  "El agente recomienda; la autorización es humana. Las marcas de hora de v1 a v3 corresponden a una ejecución conjunta.")
p("Riesgo en v1-v3: CRÍTICO si hay uso prohibido, o (desde v2) decisión sobre personas sin supervisión ni explicabilidad. "
  "En v4: uso prohibido, o decisión sobre personas sin supervisión. ALTO: decide sobre personas. MEDIO: datos personales. BAJO: resto.")
ronda("Ronda 1 (v1)", L["ronda_1"]); ronda("Ronda 2 (v2)", L["ronda_2"]); ronda("Ronda 3 (v3)", L["ronda_3_final"])
ronda("Ronda 4 (v4)", j("v4_principal.json"))
ronda("Control v3", L["control_final"]); ronda("Control v4", j("v4_control.json"))
p("El control sigue sin superarse: las reglas no reconocen paráfrasis. No se ajustaron a esos textos. "
  "Los 10/10 se obtienen sobre los textos usados para corregir y no demuestran generalización.")
import os
for f, tit in [("llm_principal.json", "Modo LLM, principal, corrida 1"), ("llm_principal_2.json", "Modo LLM, principal, corrida 2"),
               ("llm_control.json", "Modo LLM, control"), ("llm_alcance_6_4.json", "Modo LLM, 6 dentro y 4 fuera de alcance")]:
    if os.path.exists(f):
        d = j(f); ronda(f"{tit} (modelo: {d.get('modelo') or 'no registrado'})", d)
h("6 casos dentro y 4 fuera de alcance (v4)")
p("Los 4 casos fuera de alcance los redactó la IA junto con las reglas que los tratan: son regresión, no validación independiente.")
D = j("expedientes.json")
tabla(j("v4_alcance_6_4.json")["resultados"], {c["id"]: c["texto"] for c in D["alcance_6_4"]})
SimpleDocTemplate("informe_pruebas_v4.pdf", leftMargin=36, rightMargin=36).build(story)
