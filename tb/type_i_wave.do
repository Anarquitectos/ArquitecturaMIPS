set tb type_i_monocycle_tb

add wave -divider "Reloj y reset"
add wave /$tb/clk /$tb/reset

add wave -divider "Fetch y decodificacion"
add wave -radix hex /$tb/dut/pc_out /$tb/dut/instruction /$tb/dut/im_out_ID

add wave -divider "Control tipo I"
add wave /$tb/dut/aluSrc /$tb/dut/regWrite /$tb/dut/memToReg
add wave /$tb/dut/memRead /$tb/dut/memWrite /$tb/dut/extOp
add wave -radix binary /$tb/dut/aluOp

add wave -divider "Operandos e inmediato"
add wave -radix hex /$tb/dut/read_data1 /$tb/dut/read_data2
add wave -radix hex /$tb/dut/sign_ext /$tb/dut/read_data1_EX
add wave -radix hex /$tb/dut/sign_ext_EX /$tb/dut/alu_input_b

add wave -divider "ALU y resultado"
add wave -radix binary /$tb/dut/alu_control_signal
add wave -radix hex /$tb/dut/alu_result /$tb/dut/alu_result_MEM
add wave /$tb/dut/alu_zero_flag

add wave -divider "Memoria y write back"
add wave /$tb/dut/memWrite_MEM /$tb/dut/memRead_MEM
add wave -radix unsigned /$tb/dut/write_reg /$tb/dut/write_reg_WB
add wave -radix hex /$tb/dut/write_back_data /$tb/dut/mem_read_data
add wave -radix hex /$tb/dut/register_bank/mem(1) /$tb/dut/register_bank/mem(2)
add wave -radix hex /$tb/dut/register_bank/mem(3) /$tb/dut/register_bank/mem(4)
add wave -radix hex /$tb/dut/register_bank/mem(5) /$tb/dut/register_bank/mem(6)
add wave -radix hex /$tb/dut/register_bank/mem(7) /$tb/dut/data_memory/mem(1)

add wave -divider "Resultado del testbench"
add wave -radix unsigned /$tb/errors
