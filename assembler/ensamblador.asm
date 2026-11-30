# Carga de la frase en RAM (una palabra por caracter)
addi $t6, $zero, 67   # 'C'
sw $t6, 0($zero)
ori $t6, $zero, 65   # 'A'
sw $t6, 4($zero)
addiu $t6, $zero, 66   # 'B'
sw $t6, 8($zero)
addi $t6, $zero, 69   # 'E'
sw $t6, 12($zero)
ori $t6, $zero, 32   # ' '
sw $t6, 16($zero)
addiu $t6, $zero, 66   # 'B'
sw $t6, 20($zero)
addi $t6, $zero, 65   # 'A'
sw $t6, 24($zero)
ori $t6, $zero, 76   # 'L'
sw $t6, 28($zero)
addiu $t6, $zero, 76   # 'L'
sw $t6, 32($zero)
addi $t6, $zero, 79   # 'O'
sw $t6, 36($zero)
# Constantes y registros de control
lui   $s0, 0                  # puntero = 0
addi  $s1, $zero, 40          # fin = 4*n
addi  $s2, $zero, 4                  # clave k
ori   $t8, $zero, 32          # bit 5 (0x20)
nor   $s3, $t8, $zero         # mascara para convertir a mayuscula
xori  $s5, $zero, 1           # constante 1
addi  $s6, $zero, 26          # tamano del alfabeto
addi  $s7, $zero, 90          # caracter Z
# Bucle principal
ciclo: lw    $t0, 0($s0)       # caracter = RAM[puntero]
add   $t3, $t0, $zero
and   $t1, $t0, $s3           # convertir temporalmente a mayuscula
slti  $t2, $t1, 65            # caracter < 'A'?
beq   $t2, $s5, guardar
slt   $t2, $s7, $t1           # 'Z' < caracter?
beq   $t2, $s5, guardar
addu  $t3, $t1, $s2         # caracter + clave
slt   $t2, $s7, $t3         # comprobar si supera Z
beq   $t2, $zero, nowrap
sub   $t3, $t3, $s6         # volver al inicio del alfabeto
nowrap: xor   $t4, $t0, $t1
andi  $t4, $t4, 32            # conservar mayusculas/minusculas
or    $t3, $t3, $t4
guardar: sw   $t3, 72($s0)
addiu $s0, $s0, 4
beq   $s0, $s1, fin
j     ciclo
fin: addi $t9, $zero, 23130
sw   $t9, 252($zero)           # RAM[63] indica fin de programa
detener: j detener
