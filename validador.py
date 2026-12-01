from langdetect import detect, LangDetectException

def validar_tamanio(entrada):
    limpia = consulta.strip()
    return len(limpia) >= 15

def validar_idioma(texto, idioma_esperado="es"):
    try:
        idioma_detectado = detect(texto)
        return idioma_detectado == idioma_esperado

    except LangDetectException:
        return False

def validar_tipo(entrada):
    return isinstance(entrada, str)

def no_vacio(entrada):
    return bool(entrada.strip())

def proporcion_vocales(entrada):

def caracteres_repetidos(entrada):

def ratio_alfanumerico(entrada):
    

