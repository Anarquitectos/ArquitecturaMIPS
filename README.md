# Microprocesador Pipelined de 32 bits (Estilo MIPS) - Verilog

Proyecto de arquitectura de computadoras para la implementación de un microprocesador RISC de 32 bits en Verilog HDL, que incluye ejecución segmentada en 5 etapas (Pipeline), decodificador de instrucciones ensamblador en Python y despliegue en la placa **DE10-Lite**.

---

## 📁 Estructura del Repositorio

```text
├── src/            # Código fuente en Verilog (.v)
│   ├── datapath/   # Módulos: ALU, ROM, RAM, Banco de Registros, PC, Sign_Extend
│   ├── control/    # Unidad de Control Central, Control ALU
│   ├── pipeline/   # Registros de segmento (IF/ID, ID/EX, EX/MEM, MEM/WB), Hazard Unit, Forwarding
│   └── processor_top.v  # Módulo principal Top-Level
├── tb/             # Testbenches para simulación
├── assembler/      # Decodificador de Ensamblador a Binario en Python (.py)
├── quartus/        # Proyecto de Intel Quartus Prime para la tarjeta DE10-Lite
└── README.md
```

## Simulacion de instrucciones tipo R

El banco de pruebas tb/type_r_monocycle_tb.v fue adaptado a la latencia del pipeline de 5 etapas (15 ciclos de reloj para completar las etapas EX y WB de todas las operaciones) y ejecuta add, sub, and, or y slt.

Requisitos de archivos en la raíz del proyecto:

registersData.txt: 32 líneas de 32 bits en binario con los operandos iniciales R1 = 10 (00000000000000000000000000001010) y R2 = 3 (00000000000000000000000000000011). El testbench recarga este archivo inmediatamente después de soltar el reset.

instrucciones.txt: 1024 líneas de 8 bits (Little-Endian) que incluyen 3 NOPs después de ADD y 3 NOPs después de SUB para evitar riesgos de datos (RAW hazards) antes de llegar a Write-Back.

ModelSim debe iniciarse desde la raíz del proyecto:

```text
vlib work
vlog -work work src/datapath/*.v src/control/*.v src/pipeline/*.v src/processor_top.v tb/type_r_monocycle_tb.v
vsim -c -lib work type_r_monocycle_tb -do "run -all; quit -f"
```

Para abrir las señales de la ALU en el Wave de ModelSim:

```text
vsim -lib work type_r_monocycle_tb
do {tb/type_r_wave.do}
```

## Prueba completa de instrucciones

El banco de pruebas tb/all_instructions_tb.v fue adaptado al pipeline ampliando la ventana de simulación a 45 ciclos de reloj y limpiando la ROM a cero antes de cargar el programa. Verifica todas las instrucciones implementadas: operaciones tipo R (ADD, ADDU, SUB, SUBU, AND, OR, XOR, NOR, SLT), operaciones tipo I (ADDI, ADDIU, SLTI, ANDI, ORI, XORI, LUI), BEQ, J, LW y SW.

El programa de prueba se carga desde instrucciones_completas.txt (160 bytes / 40 instrucciones que incluyen el espaciado de NOPs para hazards RAW, 3 delay slots tras BEQ, 1 delay slot tras J y un bucle final de detención). Para ejecutar la prueba desde el directorio raíz del proyecto:

```text
vlib work
vlog -work work src/datapath/*.v src/control/*.v src/pipeline/*.v src/processor_top.v tb/all_instructions_tb.v
vsim -c -lib work all_instructions_tb -do "run -all; quit -f"
```

La salida de consola muestra el estado de cada ciclo (PC, IF_IR, ID_IR, EX_ALU) y una línea PASS o FAIL por verificación, finalizando con "PASS: todas las instrucciones implementadas fueron probadas en pipeline.".

Para visualizar las instrucciones y los datos internos en el Wave de
ModelSim:

```text
vsim -lib work all_instructions_tb
do {tb/all_instructions_wave.do}
run 460 ns
```

## Prueba del pipeline de cinco etapas

tb/pipeline_full_tb.v carga un programa autocontenido directamente en la ROM de la simulación mediante load_instruction y verifica las nueve operaciones tipo R, las siete tipo I, LW, SW, BEQ tomado/no tomado y J. Comprueba resultados del banco de registros y RAM, instrucciones que deben omitirse, y cuenta ciclos donde hay actividad simultánea en IF, ID, EX, MEM y WB.

(Nota: Asegúrate de tener un archivo instrucciones.txt de 1024 líneas en ceros en la raíz para evitar advertencias iniciales de $readmemb antes de que el testbench inyecte las instrucciones).

Ejecutar desde la raíz con ModelSim:

```text
vlib work
vlog -work work src/datapath/*.v src/control/*.v src/pipeline/*.v src/processor_top.v tb/pipeline_full_tb.v
vsim -c -lib work pipeline_full_tb -do "run -all; quit -f"
```

El testbench tambien ejecuta una secuencia con tres NOP entre productor y
consumidor, y comprueba que el resultado de la dependencia RAW sea correcto.
El procesador no implementa forwarding ni interlocks/stalls; sin esos NOPs,
un consumidor puede leer un valor antiguo antes de que su productor llegue a
WB. `LW` seguido de una instruccion que use su destino requiere el mismo
espaciado.

## Simulacion del programa Cesar

`tb/cesar_mips_tb.do` compila y ejecuta el testbench de Cesar. Antes de
ejecutarlo, cambia el directorio de trabajo de ModelSim a la raiz del
proyecto, donde `instrucciones.txt`, `registersData.txt` y `memram.txt` se
leen mediante `$readmemb`:

```text
cd {C:/ruta/al/proyecto}
do {tb/cesar_mips_tb.do}
```

Tambien puedes abrir el archivo `.do` desde la interfaz de ModelSim despues
de cambiar el directorio de trabajo a la raiz del proyecto.

Al ejecutar `python assembler/ensamblador.py` despues de generar un programa
Cesar con `assembler/cesar.py`, el ensamblador actualiza en
`tb/cesar_mips_tb.v` la longitud y los caracteres esperados segun la simulacion
del programa.

Los saltos tambien requieren cuidado: `BEQ` se resuelve en MEM y no se anulan
las instrucciones que ya entraron al pipeline; en esta implementacion se
ejecutan tres instrucciones posteriores como delay slots. `J` se selecciona
desde ID y deja una instruccion posterior en vuelo. La prueba coloca
instrucciones deliberadas en esos slots y verifica que las siguientes del
camino secuencial se omitan.

## NOPs y capacidad de instrucciones

assembler/code.py inserta automáticamente los NOPs para dependencias RAW, tres NOPs después de cada BEQ, uno después de cada J y tres NOPs al inicio de cada destino J para proteger dependencias que cruzan el salto. Al finalizar escribe la marca 0x5A5A en RAM[63]; el wrapper la detecta, captura el texto y enciende LEDR8. Genera instrucciones.txt para simulación y quartus/instrucciones.mif para inicializar la ROM en Quartus, recalculando etiquetas y offsets.

La ROM de instrucciones admite 256 palabras (1024 bytes), igual que el límite MAX_INSTR del ensamblador.

## Mostrar el resultado en la DE10-Lite

Al terminar un programa generado por `assembler/code.py`, el wrapper detecta
el bucle final, lee el texto de salida desde RAM[18..34] y lo conserva para
mostrarlo. Selecciona `SW[3:1] = 101` para ver el resultado en HEX5..HEX0; el
texto se desplaza automaticamente cada medio segundo. Los otros valores de
`SW[3:1]` conservan las vistas de depuracion existentes.

El reloj del procesador es automatico y lento: coloca `SW0` en ON para
ejecutar y en OFF para pausar. El divisor por defecto cambia el nivel del reloj
cada 5 ms, asi que produce un flanco ascendente cada 10 ms (aproximadamente
100 instrucciones por segundo). Se puede ajustar con el parametro
`CLOCK_DIVIDER_COUNT` del wrapper. `SW9` funciona como `reset` síncrono/asíncrono limpiando el PC, el Banco de Registros, la RAM y la captura de texto; `LEDR8` se enciende cuando termina el programa y el resultado está listo en los displays.

El mismo display muestra la salida de cifrado o descifrado: genera y carga el
programa de cifrado para ver el texto cifrado; despues genera/carga el programa
de descifrado con ese texto como entrada, reinicia y ejecuta para ver el texto
recuperado. Cada ejecucion muestra su propio resultado; al reiniciar, la RAM
se limpia, por lo que el display no conserva ambos textos simultaneamente. La
DE10-Lite solo puede mostrar seis caracteres a la vez y el alfabeto de 7
segmentos representa algunas letras de forma aproximada.

Simulación del Wrapper de Display
El testbench tb/de10_lite_display_tb.v verifica la pausa/reanudación del reloj con SW0, la detección de la marca de término 32'h00005A5A en RAM[63], la captura de la cadena "HOLA" desde RAM[18..21] (cargada después de desactivar el reset) y su decodificación en 7 segmentos sobre HEX5..HEX2. Puede ejecutarse desde la raíz con:

```text
vlib work
vlog -work work src/datapath/*.v src/control/*.v src/pipeline/*.v src/processor_top.v src/de10_lite_top.v tb/de10_lite_display_tb.v
vsim -c -lib work de10_lite_display_tb -do "run -all; quit -f"
```