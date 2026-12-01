
import json
from pathlib import pathlib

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

def mostrar_linea(numero_linea):
    archivo = Path(__file__).resolve().parent / "registro.json"
    
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    
    indice = numero_linea - 1
    
    if 0 <= indice < len(datos):
        return datos[indice]
    else:
        return f"Error: El JSON solo tiene {len(datos)} elementos."

    registro_4 = obtener_linea(4)
    print(registro_4)

def obtner_linea(numero_linea):
    archivo = Path(__file__).resolve().parent / "registro.json"
    
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    
    indice = numero_linea - 1
    
    if 0 <= indice < len(datos):
        return datos[indice]
    else:
        return f"Error: El JSON solo tiene {len(datos)} elementos."

    registro_4 = obtener_linea(4)
    return registro_4

