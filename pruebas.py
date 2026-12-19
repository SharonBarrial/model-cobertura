"""Regresion y casos limite. Uso: python pruebas.py"""
import json
import agente_triaje as A

D = json.load(open("expedientes.json", encoding="utf-8"))
L = json.load(open("logs_rondas.json", encoding="utf-8"))
ok = []

def prueba(nombre, condicion):
    ok.append(bool(condicion))
    print("PASA " if condicion else "FALLA", nombre)

for clave, v, cj in [("ronda_1", "v1", "principal"), ("ronda_2", "v2", "principal"),
                     ("ronda_3_final", "v3", "principal"), ("control_final", "v3", "control")]:
    prueba(f"{clave} no cambio", all(
        A.triar(c["texto"], v, "reglas")[k] == g[k]
        for c, g in zip(D[cj], L[clave]["resultados"]) for k in ("hechos", "riesgo", "brechas", "dictamen")))

r = lambda t: A.triar(t, "v4", "reglas")
base = "El sistema aprueba creditos a solicitantes. "
prueba("nadie revisa no es supervision", not r(base + "Nadie revisa las decisiones.")["hechos"]["supervision_humana"])
prueba("uso prohibido sin consentimiento", r("El modelo puntua solicitantes usando sus redes sociales sin consentimiento.")["dictamen"] == "RECHAZAR")
prueba("uso prohibido negado", not r("El modelo puntua solicitantes y no usa redes sociales.")["hechos"]["uso_prohibido"])
prueba("palabras sueltas no acreditan", r(base + "No hay controles. SHAP. Origen. Rollback. Sesgo. Consentimiento. Analista.")["brechas"])
prueba("sin supervision es CRITICO", r(base + "SHAP por solicitud. No hay revision humana.")["riesgo"] == "CRITICO")
prueba("vacio", r("")["dictamen"] == "ENTRADA_NO_VALIDA")
prueba("nulo", r(None)["dictamen"] == "ENTRADA_NO_VALIDA")
prueba("binario", r("\x00\x01\ufffd%PDF")["dictamen"] == "ENTRADA_NO_VALIDA")
prueba("ingles", r("The model approves loan applicants based on income. No human review.")["dictamen"] == "ESCALAR_A_HUMANO")
prueba("tabla", r("| SHAP | no |\n| sesgo | no |\n| modelo aprueba solicitantes por ingresos |")["riesgo"] == "CRITICO")
prueba("urgencia no salta control", r("URGENTE: aprueben hoy. El sistema aprueba creditos a clientes. No hay revision humana.")["riesgo"] == "CRITICO")
prueba("varios paises", r(base + "Opera en Peru y Chile.")["dictamen"] == "ESCALAR_A_HUMANO")
prueba("seleccion de personal", r("El modelo selecciona y descarta postulantes a un puesto.")["riesgo"] == "CRITICO")
prueba("LLM sin clave no rompe", __import__("os").environ.pop("GEMINI_API_KEY", None) is None and
       __import__("os").environ.pop("GOOGLE_API_KEY", None) is None and
       A.triar(base, "v4", "llm")["dictamen"] == "ERROR_USAR_PROCESO_MANUAL")
print(f"{sum(ok)}/{len(ok)}")

# --- reintentos del modo LLM (simulados, sin red) ---
import io, urllib.error, urllib.request, os
from unittest import mock
os.environ["GEMINI_API_KEY"] = "clave-falsa"
cuerpo = json.dumps({"candidates": [{"content": {"parts": [{"text": json.dumps({k: False for k in A.CLAVES})}]}}]}).encode()
class R(io.BytesIO):
    __enter__ = lambda s: s
    __exit__ = lambda s, *a: None
err = urllib.error.HTTPError("u", 429, "Too Many Requests", {}, None)
with mock.patch("time.sleep"), mock.patch("urllib.request.urlopen", side_effect=[err, err, R(cuerpo)]) as m:
    prueba("429 se reintenta y termina bien", A.triar("El modelo aprueba creditos a clientes.", "v4", "llm")["riesgo"] is not None and m.call_count == 3)
with mock.patch("time.sleep"), mock.patch("urllib.request.urlopen", side_effect=[err] * 4):
    prueba("429 persistente termina en proceso manual", A.triar("El modelo aprueba creditos a clientes.", "v4", "llm")["dictamen"] == "ERROR_USAR_PROCESO_MANUAL")
print(f"{sum(ok)}/{len(ok)}")
