#!/usr/bin/env python3
"""Ensamblador MIPS del proyecto: lee ASM y genera imagenes para la ROM."""

import argparse
import re
from pathlib import Path

MAX_INSTR = 256
CESAR_OUTPUT_START_WORD = 18
CESAR_COMPLETION_MARKER = 0x5A5A
NOP_HAZARD_COUNT = 3
BRANCH_DELAY_SLOTS = 3
JUMP_DELAY_SLOTS = 1
JUMP_TARGET_GUARD_NOPS = 3

REGS = {"$zero": 0}
for i in range(8):
    REGS[f"$t{i}"] = 8 + i
    REGS[f"$s{i}"] = 16 + i
REGS["$t8"] = 24
REGS["$t9"] = 25

R_FUNCT = {
    "add": 0x20,
    "addu": 0x21,
    "sub": 0x22,
    "subu": 0x23,
    "and": 0x24,
    "or": 0x25,
    "xor": 0x26,
    "nor": 0x27,
    "slt": 0x2A,
}

I_OP = {
    "addi": 0x08,
    "addiu": 0x09,
    "slti": 0x0A,
    "andi": 0x0C,
    "ori": 0x0D,
    "xori": 0x0E,
    "lui": 0x0F,
    "lw": 0x23,
    "sw": 0x2B,
    "beq": 0x04,
}

J_OP = {"j": 0x02}


def registros_usados(linea):
    """Regresa los registros leidos y escritos por una instruccion."""
    partes = linea.replace(",", " ").split()
    mnemonico = partes[0]
    operandos = partes[1:]

    if mnemonico in R_FUNCT:
        return operandos[1:3], operandos[0]

    if mnemonico == "lui":
        return [], operandos[0]

    if mnemonico in ("lw", "sw"):
        registro_base = operandos[1].rstrip(")").split("(")[1]
        if mnemonico == "lw":
            return [registro_base], operandos[0]
        return [operandos[0], registro_base], None

    if mnemonico == "beq":
        return operandos[0:2], None

    if mnemonico in I_OP:
        return [operandos[1]], operandos[0]

    if mnemonico in J_OP or mnemonico == "nop":
        return [], None

    raise ValueError(f"Instruccion no soportada: {linea}")


def insertar_nops_hazards(instrucciones, etiquetas_originales):
    """Inserta NOPs de datos y control, y ajusta las direcciones de etiquetas."""
    instrucciones_ajustadas = []
    indice_ajustado = []
    ultima_escritura = {}
    destinos_jump = {
        etiquetas_originales[linea.split()[1]]
        for linea in instrucciones
        if linea.split()[0] in J_OP
    }

    for indice, linea in enumerate(instrucciones):
        indice_ajustado.append(len(instrucciones_ajustadas))
        if indice in destinos_jump:
            instrucciones_ajustadas.extend(
                ["nop"] * JUMP_TARGET_GUARD_NOPS
            )

        registros_leidos, registro_escrito = registros_usados(linea)
        nops_necesarios = 0

        for registro in registros_leidos:
            if registro == "$zero" or registro not in ultima_escritura:
                continue

            instrucciones_intermedias = (
                len(instrucciones_ajustadas) - ultima_escritura[registro] - 1
            )
            nops_necesarios = max(
                nops_necesarios,
                NOP_HAZARD_COUNT - instrucciones_intermedias
            )

        instrucciones_ajustadas.extend(
            ["nop"] * max(0, nops_necesarios)
        )
        instrucciones_ajustadas.append(linea)

        if registro_escrito and registro_escrito != "$zero":
            ultima_escritura[registro_escrito] = len(instrucciones_ajustadas) - 1

        mnemonico = linea.split()[0]
        if mnemonico == "beq":
            instrucciones_ajustadas.extend(["nop"] * BRANCH_DELAY_SLOTS)
        elif mnemonico in J_OP:
            instrucciones_ajustadas.extend(["nop"] * JUMP_DELAY_SLOTS)

    indice_ajustado.append(len(instrucciones_ajustadas))
    etiquetas_ajustadas = {
        etiqueta: indice_ajustado[indice]
        for etiqueta, indice in etiquetas_originales.items()
    }

    return instrucciones_ajustadas, etiquetas_ajustadas


def ensamblar(lineas):
    """
    Convierte instrucciones MIPS a palabras de 32 bits.

    Regresa tuplas con direccion, instruccion y palabra de codigo maquina.
    """
    instrucciones_limpias = []
    etiquetas_originales = {}

    for linea in lineas:
        linea = linea.split("#")[0].strip()

        if not linea:
            continue

        while ":" in linea:
            etiqueta, linea = linea.split(":", 1)
            etiquetas_originales[etiqueta.strip()] = len(instrucciones_limpias)
            linea = linea.strip()

        if linea:
            instrucciones_limpias.append(linea)

    instrucciones_limpias, etiquetas = insertar_nops_hazards(
        instrucciones_limpias, etiquetas_originales
    )

    programa = []

    for indice, linea in enumerate(instrucciones_limpias):
        mnemonico, _, operandos_texto = linea.partition(" ")
        if operandos_texto.strip():
            operandos = [op.strip() for op in operandos_texto.split(",")]
        else:
            operandos = []

        if mnemonico == "nop":
            palabra = 0
        elif mnemonico in R_FUNCT:
            rd, rs, rt = (REGS[op] for op in operandos)
            palabra = (
                (rs << 21)
                | (rt << 16)
                | (rd << 11)
                | R_FUNCT[mnemonico]
            )
        elif mnemonico == "lui":
            palabra = (
                (I_OP[mnemonico] << 26)
                | (REGS[operandos[0]] << 16)
                | (int(operandos[1], 0) & 0xFFFF)
            )
        elif mnemonico in ("lw", "sw"):
            desplazamiento, registro_base = operandos[1].rstrip(")").split("(")
            palabra = (
                (I_OP[mnemonico] << 26)
                | (REGS[registro_base] << 21)
                | (REGS[operandos[0]] << 16)
                | (int(desplazamiento, 0) & 0xFFFF)
            )
        elif mnemonico == "beq":
            rs = REGS[operandos[0]]
            rt = REGS[operandos[1]]
            desplazamiento = etiquetas[operandos[2]] - (indice + 1)
            palabra = (
                (I_OP[mnemonico] << 26)
                | (rs << 21)
                | (rt << 16)
                | (desplazamiento & 0xFFFF)
            )
        elif mnemonico in I_OP:
            rt = REGS[operandos[0]]
            rs = REGS[operandos[1]]
            inmediato = int(operandos[2], 0)
            palabra = (
                (I_OP[mnemonico] << 26)
                | (rs << 21)
                | (rt << 16)
                | (inmediato & 0xFFFF)
            )
        elif mnemonico in J_OP:
            palabra = (J_OP[mnemonico] << 26) | etiquetas[operandos[0]]
        else:
            raise ValueError(f"Instruccion no soportada: {linea}")

        programa.append((indice * 4, linea, palabra & 0xFFFFFFFF))

    return programa


def leer_asm(ruta):
    """Lee un archivo ASM y regresa sus lineas."""
    return Path(ruta).read_text(encoding="utf-8").splitlines()


def ensamblar_archivo(ruta):
    """Lee un archivo ASM y ensambla sus instrucciones."""
    return ensamblar(leer_asm(ruta))


def simular(palabras, max_pasos=5000):
    """Simula las instrucciones y regresa las 64 palabras de RAM."""
    registros = [0] * 32
    ram = [0] * 64
    pc = 0
    mascara_32 = 0xFFFFFFFF
    estados_vistos = set()

    def con_signo_32(numero):
        if numero & 0x80000000:
            return numero - (1 << 32)
        return numero

    def con_signo_16(numero):
        if numero & 0x8000:
            return numero - 0x10000
        return numero

    for _ in range(max_pasos):
        estado = (pc, tuple(registros), tuple(ram))
        if estado in estados_vistos:
            return ram
        estados_vistos.add(estado)

        palabra = palabras[pc // 4]
        opcode = palabra >> 26
        rs = (palabra >> 21) & 31
        rt = (palabra >> 16) & 31
        rd = (palabra >> 11) & 31
        funcion = palabra & 63
        inmediato = palabra & 0xFFFF
        A = registros[rs]
        B = registros[rt]
        siguiente_pc = pc + 4

        if palabra == 0:
            pass
        elif opcode == 0:
            operaciones = {
                0x20: A + B,
                0x21: A + B,
                0x22: A - B,
                0x23: A - B,
                0x24: A & B,
                0x25: A | B,
                0x26: A ^ B,
                0x27: ~(A | B),
                0x2A: int(con_signo_32(A) < con_signo_32(B)),
            }
            resultado = operaciones[funcion] & mascara_32
            if rd != 0:
                registros[rd] = resultado
        elif opcode in (0x08, 0x09):
            if rt != 0:
                registros[rt] = (A + con_signo_16(inmediato)) & mascara_32
        elif opcode == 0x0A:
            if rt != 0:
                registros[rt] = int(
                    con_signo_32(A) < con_signo_16(inmediato)
                )
        elif opcode == 0x0C:
            if rt != 0:
                registros[rt] = A & inmediato
        elif opcode == 0x0D:
            if rt != 0:
                registros[rt] = A | inmediato
        elif opcode == 0x0E:
            if rt != 0:
                registros[rt] = A ^ inmediato
        elif opcode == 0x0F:
            if rt != 0:
                registros[rt] = (inmediato << 16) & mascara_32
        elif opcode == 0x23:
            if rt != 0:
                direccion = (A + con_signo_16(inmediato)) & mascara_32
                registros[rt] = ram[(direccion >> 2) & 63]
        elif opcode == 0x2B:
            direccion = (A + con_signo_16(inmediato)) & mascara_32
            ram[(direccion >> 2) & 63] = B
        elif opcode == 0x04:
            if A == B:
                siguiente_pc = pc + 4 + (con_signo_16(inmediato) << 2)
        elif opcode == 0x02:
            siguiente_pc = (palabra & 0x3FFFFFF) << 2
            if siguiente_pc == pc:
                return ram
        else:
            raise RuntimeError(f"opcode no soportado {opcode:#x}")

        pc = siguiente_pc

    raise RuntimeError("el programa no termino")


def obtener_longitud_frase(lineas):
    """Identifica la carga inicial de frase que genera cesar.py."""
    leyendo_frase = False
    offsets = []

    for linea in lineas:
        linea_limpia = linea.strip()
        if linea_limpia.startswith("# Carga de la frase en RAM"):
            leyendo_frase = True
            continue
        if leyendo_frase and linea_limpia.startswith("# Constantes"):
            break
        if not leyendo_frase:
            continue

        instruccion = linea.split("#", 1)[0].strip()
        coincidencia = re.fullmatch(
            r"sw\s+\$t6,\s*(\d+)\(\$zero\)", instruccion
        )
        if coincidencia:
            offsets.append(int(coincidencia.group(1)))

    if not offsets or offsets != [4 * indice for indice in range(len(offsets))]:
        return None
    return len(offsets)


def actualizar_testbench(esperado, ruta):
    """Actualiza longitud y bytes esperados del testbench de Cesar."""
    ruta = Path(ruta)
    contenido = ruta.read_text(encoding="utf-8")

    bloques = (
        (
            "    // BEGIN GENERATED CESAR LENGTH\n",
            "    // END GENERATED CESAR LENGTH\n",
            f"    localparam integer LEN = {len(esperado)};\n",
        ),
        (
            "        // BEGIN GENERATED CESAR EXPECTED\n",
            "        // END GENERATED CESAR EXPECTED\n",
            "".join(
                f"        expected[{indice}] = 8'd{byte};\n"
                for indice, byte in enumerate(esperado)
            ),
        ),
    )

    for inicio, fin, reemplazo in bloques:
        inicio_indice = contenido.index(inicio) + len(inicio)
        fin_indice = contenido.index(fin, inicio_indice)
        contenido = (
            contenido[:inicio_indice]
            + reemplazo
            + contenido[fin_indice:]
        )

    with open(ruta, "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(contenido)


def sincronizar_testbench(ram, lineas_asm, destinos):
    """Sincroniza el testbench si la salida generada es la ROM del proyecto."""
    raiz = Path(__file__).resolve().parent.parent
    ruta_rom = (raiz / "instrucciones.txt").resolve()
    if ruta_rom not in [Path(destino).resolve() for destino in destinos]:
        return

    longitud = obtener_longitud_frase(lineas_asm)
    if longitud is None:
        print("Testbench Cesar sin cambios: el ASM no contiene una frase Cesar.")
        return
    if ram[63] != CESAR_COMPLETION_MARKER:
        raise RuntimeError(
            "El programa Cesar no escribio la marca de fin en RAM[63]."
        )

    esperado = [
        ram[CESAR_OUTPUT_START_WORD + indice] & 0xFF
        for indice in range(longitud)
    ]
    ruta_testbench = raiz / "tb" / "cesar_mips_tb.v"
    actualizar_testbench(esperado, ruta_testbench)
    print(
        f"Testbench Cesar actualizado: {ruta_testbench} "
        f"({longitud} caracteres)"
    )


def escribir_txt(palabras, ruta):
    """Escribe bytes little-endian y rellena la ROM hasta 1024 bytes."""
    if len(palabras) > MAX_INSTR:
        raise ValueError(f"La ROM solo admite {MAX_INSTR} instrucciones.")

    with open(ruta, "w", encoding="ascii", newline="\n") as archivo:
        for palabra in palabras:
            for byte in range(4):
                valor_byte = (palabra >> (8 * byte)) & 0xFF
                archivo.write(f"{valor_byte:08b}\n")
        for _ in range(MAX_INSTR * 4 - len(palabras) * 4):
            archivo.write("00000000\n")


def escribir_mif(palabras, ruta):
    """Escribe una imagen MIF de bytes para inicializar la ROM en Quartus."""
    if len(palabras) > MAX_INSTR:
        raise ValueError(f"La ROM solo admite {MAX_INSTR} instrucciones.")

    datos = [
        (palabra >> (8 * byte)) & 0xFF
        for palabra in palabras
        for byte in range(4)
    ]
    datos.extend([0] * (MAX_INSTR * 4 - len(datos)))

    with open(ruta, "w", encoding="ascii", newline="\n") as archivo:
        archivo.write(
            "WIDTH=8;\n"
            f"DEPTH={MAX_INSTR * 4};\n"
            "ADDRESS_RADIX=UNS;\n"
            "DATA_RADIX=BIN;\n"
            "CONTENT BEGIN\n"
        )
        for direccion, valor in enumerate(datos):
            archivo.write(f"    {direccion} : {valor:08b};\n")
        archivo.write("END;\n")


def obtener_destinos(salida=None, copiar_quartus=False):
    """Calcula los destinos de las imagenes de instrucciones."""
    raiz = Path(__file__).resolve().parent.parent
    destinos = [Path(salida) if salida else raiz / "instrucciones.txt"]
    if copiar_quartus:
        destinos.append(raiz / "quartus" / "instrucciones.txt")
    return destinos


def guardar_archivos(palabras, destinos):
    """Genera los archivos .txt y .mif a partir del programa ensamblado."""
    for destino in destinos:
        destino = Path(destino)
        destino.parent.mkdir(parents=True, exist_ok=True)
        ya_existia = destino.exists()
        escribir_txt(palabras, destino)
        estado = "Actualizado" if ya_existia else "Creado"
        print(f"{estado}: {destino} ({len(palabras) * 4} bytes)")

        ruta_mif = destino.parent / "instrucciones.mif"
        mif_existia = ruta_mif.exists()
        escribir_mif(palabras, ruta_mif)
        estado_mif = "Actualizado" if mif_existia else "Creado"
        print(f"{estado_mif}: {ruta_mif}")


def obtener_argumentos():
    """Lee los parametros del ensamblador."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "archivo_asm",
        nargs="?",
        type=Path,
        default=Path(__file__).with_name("ensamblador.asm"),
        help="archivo fuente ASM (por defecto assembler/ensamblador.asm)",
    )
    parser.add_argument(
        "-o",
        "--salida",
        help="ruta alternativa para instrucciones.txt",
    )
    parser.add_argument(
        "--quartus",
        action="store_true",
        help="actualizar tambien quartus/instrucciones.txt y su MIF",
    )
    return parser.parse_args()


def main():
    args = obtener_argumentos()
    lineas_asm = leer_asm(args.archivo_asm)
    programa = ensamblar(lineas_asm)
    if len(programa) > MAX_INSTR:
        raise ValueError(
            f"{len(programa)} instrucciones; la ROM solo admite {MAX_INSTR}."
        )

    print(f"ASM: {args.archivo_asm}")
    print(f"Instrucciones ensambladas: {len(programa)}/{MAX_INSTR}")
    for direccion, instruccion, palabra in programa:
        print(f"{direccion:03d}: {palabra:032b}  {palabra:08X}  {instruccion}")

    palabras = [palabra for _, _, palabra in programa]
    ram = simular(palabras)
    print(f"RAM[63] simulada: {ram[63]:08X}")
    destinos = obtener_destinos(args.salida, args.quartus)
    guardar_archivos(palabras, destinos)
    sincronizar_testbench(ram, lineas_asm, destinos)


if __name__ == "__main__":
    main()
