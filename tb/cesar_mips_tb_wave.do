set tb cesar_mips_tb

add wave -divider "Reloj y estado de la prueba"
add wave /$tb/clk /$tb/reset
add wave -radix unsigned /$tb/cycle /$tb/output_writes /$tb/errors

add wave -divider "Fetch y decodificacion de instruccion"
add wave -radix hex /$tb/dut/pc_out /$tb/dut/instruction
add wave -radix hex /$tb/dut/pc_ID /$tb/dut/im_out_ID
add wave /$tb/dut/regDst /$tb/dut/aluSrc /$tb/dut/memToReg
add wave /$tb/dut/regWrite /$tb/dut/memRead /$tb/dut/memWrite
add wave /$tb/dut/branch /$tb/dut/jump
add wave -radix binary /$tb/dut/aluOp

add wave -divider "Ejecucion de la operacion Cesar"
add wave -label {$s0 puntero} -radix unsigned /$tb/dut/register_bank/mem(16)
add wave -label {$s1 fin} -radix unsigned /$tb/dut/register_bank/mem(17)
add wave -label {$s2 clave} -radix unsigned /$tb/dut/register_bank/mem(18)
add wave -label {$s3 mascara} -radix unsigned /$tb/dut/register_bank/mem(19)
add wave -label {$s5 constante_1} -radix unsigned /$tb/dut/register_bank/mem(21)
add wave -label {$s6 alfabeto_26} -radix unsigned /$tb/dut/register_bank/mem(22)
add wave -label {$s7 caracter_Z} -radix unsigned /$tb/dut/register_bank/mem(23)
add wave -label {$t0 caracter} -radix unsigned /$tb/dut/register_bank/mem(8)
add wave -label {$t1 mayuscula} -radix unsigned /$tb/dut/register_bank/mem(9)
add wave -label {$t2 comparacion} -radix unsigned /$tb/dut/register_bank/mem(10)
add wave -label {$t3 resultado} -radix unsigned /$tb/dut/register_bank/mem(11)
add wave -label {$t4 bit_mayuscula} -radix unsigned /$tb/dut/register_bank/mem(12)
add wave -radix unsigned /$tb/dut/read_data1_EX /$tb/dut/read_data2_EX
add wave -radix unsigned /$tb/dut/sign_ext_EX /$tb/dut/alu_input_b
add wave -radix binary /$tb/dut/alu_control_signal /$tb/dut/aluOp_EX
add wave -radix unsigned /$tb/dut/alu_result
add wave /$tb/dut/alu_zero_flag

add wave -divider "Escrituras de RAM"
add wave /$tb/dut/memWrite_MEM
add wave -radix unsigned /$tb/dut/alu_result_MEM
add wave -radix unsigned /$tb/dut/write_data_MEM
add wave -radix unsigned /$tb/dut/mem_read_data
add wave -radix unsigned /$tb/dut/data_memory/mem(63)

add wave -divider {Caracteres de entrada: RAM[0..9]}
add wave -radix unsigned \
    /$tb/dut/data_memory/mem(0) /$tb/dut/data_memory/mem(1) \
    /$tb/dut/data_memory/mem(2) /$tb/dut/data_memory/mem(3) \
    /$tb/dut/data_memory/mem(4) /$tb/dut/data_memory/mem(5) \
    /$tb/dut/data_memory/mem(6) /$tb/dut/data_memory/mem(7) \
    /$tb/dut/data_memory/mem(8) /$tb/dut/data_memory/mem(9)

add wave -divider {Resultado Cesar: RAM[18..27]}
add wave -radix unsigned \
    /$tb/dut/data_memory/mem(18) /$tb/dut/data_memory/mem(19) \
    /$tb/dut/data_memory/mem(20) /$tb/dut/data_memory/mem(21) \
    /$tb/dut/data_memory/mem(22) /$tb/dut/data_memory/mem(23) \
    /$tb/dut/data_memory/mem(24) /$tb/dut/data_memory/mem(25) \
    /$tb/dut/data_memory/mem(26) /$tb/dut/data_memory/mem(27)

add wave -divider "Texto esperado: ASCII"
add wave -radix unsigned \
    /$tb/expected(0) /$tb/expected(1) /$tb/expected(2) \
    /$tb/expected(3) /$tb/expected(4) /$tb/expected(5) \
    /$tb/expected(6) /$tb/expected(7) /$tb/expected(8) \
    /$tb/expected(9)
