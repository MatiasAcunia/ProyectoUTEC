from langdetect import detect, LangDetectException

def validar_tamanio(entrada):
    limpia = entrada.strip()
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
    VOCALES = set("aeiouáéíóúü")
    total_letras = 0
    total_vocales = 0

    for char in entrada.lower():
        if char.isalpha():
            total_letras += 1
            if char in VOCALES:
                total_vocales += 1

    if total_letras == 0:
        return False

    proporcion = total_vocales / total_letras
    return 0.30 <= proporcion <= 0.65

def caracteres_repetidos(entrada):
    VOCALES = set("aeiouáéíóúü")
    consonantes_seguidas = 0
    vocales_seguidas = 0
    letra_anterior = ""
    repeticiones = 0

    for char in entrada.lower():
        if not char.isalpha():
            consonantes_seguidas = 0
            vocales_seguidas = 0
            letra_anterior = ""
            repeticiones = 0
            continue

        if char == letra_anterior:
            repeticiones += 1
            if repeticiones > 3:
                return True
        else:
            letra_anterior = char
            repeticiones = 1

        if char in VOCALES:
            vocales_seguidas += 1
            consonantes_seguidas = 0
            if vocales_seguidas > 4:
                return True
        else:
            consonantes_seguidas += 1
            vocales_seguidas = 0
            if consonantes_seguidas > 4:
                return True

    return False

def ratio_alfanumerico(entrada):
    total_sin_espacios = 0
    alfanumericos = 0

    for char in entrada:
        if char.isspace():
            continue
            
        total_sin_espacios += 1
        if char.isalnum():
            alfanumericos += 1

    if total_sin_espacios == 0:
        return False

    return (alfanumericos / total_sin_espacios) >= 0.75

