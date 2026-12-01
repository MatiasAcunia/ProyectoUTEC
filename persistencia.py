
import json
from pathlib import pathlib

def aplanar_json(entrada):

    if isinstance(entrada, str):
        entrada = json.loads(entrada)

    return json.dumps(entrada, ensure_ascii=False, separators=(",", ":"))

def cargar_respuesta(respuesta):
    archivo = Path(__file__).resolve().parent / "registro.json"
    datos = {
    "respuesta": f"{respuesta}\nrespuesta\n"
    }
    json_string = json.dumps(datos, ensure_ascii=False)

def mostrar_respuestas():
    archivo = Path(__file__).resolve().parent / "registro.json"
    
    if not archivo.exists():
        print(f"No se encontró el archivo en: {archivo}")
        return {}

    
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)

    print(json.dumps(datos, indent=4, ensure_ascii=False))


def obtener_respuestas():
    archivo = Path(__file__).resolve().parent / "registro.json"

    if not archivo.exists():
        print(f"No se encontró el archivo en: {archivo}")
        return {}


    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)

    return datos

def mostrar_linea(numero_linea: int):
    archivo = Path(__file__).resolve().parent / "registro.json"

    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)

    if not isinstance(datos, list):
        return "Error: El JSON no contiene una lista."

    indice = numero_linea - 1

    if 0 <= indice < len(datos):
        print(datos[indice])

    return f"Error: El JSON solo tiene {len(datos)} elementos."

def obtener_linea(numero_linea: int):
    archivo = Path(__file__).resolve().parent / "registro.json"

    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)

    if not isinstance(datos, list):
        return "Error: El JSON no contiene una lista."

    indice = numero_linea - 1

    if 0 <= indice < len(datos):
        return datos[indice]

    return f"Error: El JSON solo tiene {len(datos)} elementos."