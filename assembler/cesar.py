#!/usr/bin/env python3
"""Cifra o descifra texto César y genera su programa fuente MIPS."""

import argparse
import sys
from pathlib import Path

MAX_CHARS = 17
OUT_OFFSET = 72
COMPLETION_MARKER = 0x5A5A
ASM_FILE = Path(__file__).with_name("ensamblador.asm")


def generar_asm(frase, clave, modo):
    """Construye las instrucciones MIPS para cifrar o descifrar una frase."""
    instrucciones = []
    cargar_ops = ["addi", "ori", "addiu"]
    instrucciones.append("# Carga de la frase en RAM (una palabra por caracter)")

    for i, caracter in enumerate(frase):
        operacion = cargar_ops[i % 3]
        instrucciones.append(
            f"{operacion} $t6, $zero, {ord(caracter)}   # '{caracter}'"
        )
        instrucciones.append(f"sw $t6, {4 * i}($zero)")

    instrucciones += [
        "# Constantes y registros de control",
        "lui   $s0, 0                  # puntero = 0",
        f"addi  $s1, $zero, {4 * len(frase)}          # fin = 4*n",
        f"addi  $s2, $zero, {clave}                  # clave k",
        "ori   $t8, $zero, 32          # bit 5 (0x20)",
        "nor   $s3, $t8, $zero         # mascara para convertir a mayuscula",
        "xori  $s5, $zero, 1           # constante 1",
        "addi  $s6, $zero, 26          # tamano del alfabeto",
        "addi  $s7, $zero, 90          # caracter Z",
        "# Bucle principal",
        "ciclo: lw    $t0, 0($s0)       # caracter = RAM[puntero]",
        f"{'add' if modo == 'cifrar' else 'or '}   $t3, $t0, $zero",
        "and   $t1, $t0, $s3           # convertir temporalmente a mayuscula",
        "slti  $t2, $t1, 65            # caracter < 'A'?",
        "beq   $t2, $s5, guardar",
        "slt   $t2, $s7, $t1           # 'Z' < caracter?",
        "beq   $t2, $s5, guardar",
    ]

    if modo == "cifrar":
        instrucciones += [
            "addu  $t3, $t1, $s2         # caracter + clave",
            "slt   $t2, $s7, $t3         # comprobar si supera Z",
            "beq   $t2, $zero, nowrap",
            "sub   $t3, $t3, $s6         # volver al inicio del alfabeto",
        ]
    else:
        instrucciones += [
            "subu  $t3, $t1, $s2         # caracter - clave",
            "slti  $t2, $t3, 65          # comprobar si queda antes de A",
            "beq   $t2, $zero, nowrap",
            "add   $t3, $t3, $s6         # volver al final del alfabeto",
        ]

    instrucciones += [
        "nowrap: xor   $t4, $t0, $t1",
        "andi  $t4, $t4, 32            # conservar mayusculas/minusculas",
        "or    $t3, $t3, $t4",
        f"guardar: sw   $t3, {OUT_OFFSET}($s0)",
        "addiu $s0, $s0, 4",
    ]

    if modo == "cifrar":
        instrucciones.append("beq   $s0, $s1, fin")
    else:
        instrucciones += [
            "sub   $t9, $s0, $s1",
            "beq   $t9, $zero, fin",
        ]

    instrucciones += [
        "j     ciclo",
        f"fin: addi $t9, $zero, {COMPLETION_MARKER}",
        "sw   $t9, 252($zero)           # RAM[63] indica fin de programa",
        "detener: j detener",
    ]
    return instrucciones


def cesar_py(texto, clave, modo):
    """Calcula el resultado César esperado en Python."""
    if modo == "descifrar":
        clave = -clave

    resultado = ""
    for caracter in texto:
        if caracter.isalpha():
            base = 65 if caracter.isupper() else 97
            nuevo_codigo = (ord(caracter) - base + clave) % 26 + base
            resultado += chr(nuevo_codigo)
        else:
            resultado += caracter
    return resultado


def decodificar_salida_fpga(texto):
    """Convierte una salida binaria ASCII de la FPGA a caracteres."""
    bits = "".join(texto.split())
    if not bits or any(bit not in "01" for bit in bits):
        return texto, False

    if len(bits) % 8 != 0:
        raise ValueError(
            "La salida binaria debe contener grupos completos de 8 bits."
        )

    caracteres = []
    for inicio in range(0, len(bits), 8):
        byte = bits[inicio:inicio + 8]
        codigo = int(byte, 2)
        if codigo > 127:
            raise ValueError(
                f"El byte {byte} no representa un caracter ASCII valido."
            )
        caracteres.append(chr(codigo))

    return "".join(caracteres), True


def guardar_asm(instrucciones, ruta=ASM_FILE):
    """Escribe las instrucciones MIPS generadas en un archivo ASM."""
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta, "w", encoding="ascii", newline="\n") as archivo:
        archivo.write("\n".join(instrucciones))
        archivo.write("\n")
    return ruta


def obtener_argumentos():
    """Lee el modo, la frase y la clave."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-m", "--modo", choices=["cifrar", "descifrar"])
    parser.add_argument("-f", "--frase")
    parser.add_argument("-k", "--clave", type=int)
    return parser.parse_args()


def obtener_datos(args):
    """Obtiene el modo, la frase y la clave desde argumentos o preguntas."""
    if args.modo:
        modo = args.modo
    else:
        respuesta = input("Modo [1=cifrar, 2=descifrar]: ").strip()
        modo = "descifrar" if respuesta == "2" else "cifrar"

    if args.frase is not None:
        frase = args.frase
    elif modo == "cifrar":
        frase = input("Frase a cifrar: ")
    else:
        frase = input("Texto cifrado (salida de la FPGA): ")

    if args.clave is not None:
        clave = args.clave
    else:
        clave = int(input("Clave (1-25): "))

    if modo == "descifrar":
        try:
            frase, era_binario = decodificar_salida_fpga(frase)
        except ValueError as error:
            sys.exit(f"Error en la salida de la FPGA: {error}")
        if era_binario:
            print("\nSalida binaria de la FPGA detectada.")
            print("Texto ASCII recibido:", repr(frase))

    return modo, frase, clave


def validar_datos(frase, clave):
    """Comprueba que la frase y la clave cumplan las restricciones."""
    if not 0 < len(frase) <= MAX_CHARS:
        sys.exit(
            f"Error: la frase debe tener entre 1 y {MAX_CHARS} caracteres."
        )
    if any(ord(caracter) > 127 for caracter in frase):
        sys.exit("Error: solo caracteres ASCII (sin acentos ni enie).")
    if not 0 <= clave <= 25:
        sys.exit("Error: la clave debe estar entre 0 y 25.")


def main():
    """Genera el ASM para la frase solicitada."""
    args = obtener_argumentos()
    modo, frase, clave = obtener_datos(args)
    validar_datos(frase, clave)

    print("ASCII:", " ".join(str(ord(caracter)) for caracter in frase))
    print("Resultado esperado:", repr(cesar_py(frase, clave, modo)))

    ruta_asm = guardar_asm(generar_asm(frase, clave, modo))
    print(f"Archivo ensamblador generado: {ruta_asm}")
    print("Siguiente paso: python assembler/ensamblador.py")


if __name__ == "__main__":
    main()
