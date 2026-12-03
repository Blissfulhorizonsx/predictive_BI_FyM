from datetime import datetime


def pedir_texto(mensaje, min_largo=1):
    while True:
        valor = input(mensaje).strip()
        if len(valor) >= min_largo:
            return valor
        print(f"Error: debe ingresar al menos {min_largo} caracter(es).")


def pedir_entero(mensaje, minimo=None, maximo=None):
    while True:
        try:
            valor = int(input(mensaje).strip())
            if minimo is not None and valor < minimo:
                print(f"Error: el valor mínimo permitido es {minimo}.")
                continue
            if maximo is not None and valor > maximo:
                print(f"Error: el valor máximo permitido es {maximo}.")
                continue
            return valor
        except ValueError:
            print("Error: debe ingresar un número entero válido.")


def pedir_decimal(mensaje, minimo=0.01):
    while True:
        try:
            valor = float(input(mensaje).strip().replace(",", "."))
            if valor < minimo:
                print(f"Error: el monto debe ser mayor o igual a {minimo}.")
                continue
            return round(valor, 2)
        except ValueError:
            print("Error: debe ingresar un monto numérico válido.")


def pedir_fecha(mensaje="Fecha (AAAA-MM-DD): "):
    while True:
        texto = input(mensaje).strip()
        try:
            datetime.strptime(texto, "%Y-%m-%d")
            return texto
        except ValueError:
            print("Error: formato inválido. Use AAAA-MM-DD (ejemplo: 2026-11-15).")


def pedir_opcion(mensaje, opciones_validas):
    opciones_upper = [op.upper() for op in opciones_validas]
    while True:
        valor = input(mensaje).strip().upper()
        if valor in opciones_upper:
            return valor
        print(f"Error: elija una opción válida ({', '.join(opciones_validas)}).")