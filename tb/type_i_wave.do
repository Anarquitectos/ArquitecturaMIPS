set tb type_i_monocycle_tb

add wave -divider "Ciclo"
add wave /$tb/clk /$tb/reset

add wave -divider "IF / ID"
add wave -radix unsigned /$tb/dut/pc_out
add wave -radix hex /$tb/dut/instruction /$tb/dut/im_out_ID

add wave -divider "EX: ejecucion"
add wave /$tb/dut/aluSrc_EX
add wave -radix binary /$tb/dut/aluOp_EX /$tb/dut/alu_control_signal
add wave -radix hex /$tb/dut/read_data1_EX /$tb/dut/sign_ext_EX /$tb/dut/alu_input_b
add wave -radix hex /$tb/dut/alu_result

add wave -divider "MEM: acceso a RAM"
add wave /$tb/dut/memWrite_MEM /$tb/dut/memRead_MEM
add wave -radix unsigned /$tb/dut/alu_result_MEM
add wave -radix hex /$tb/dut/write_data_MEM /$tb/dut/mem_read_data

add wave -divider "WB: escritura de resultado"
add wave /$tb/dut/regWrite_WB /$tb/dut/memToReg_WB
add wave -radix unsigned /$tb/dut/write_reg_WB
add wave -radix hex /$tb/dut/write_back_data

add wave -divider "Resultados finales"
add wave -radix hex /$tb/dut/register_bank/mem(1) /$tb/dut/register_bank/mem(2)
add wave -radix hex /$tb/dut/register_bank/mem(3) /$tb/dut/register_bank/mem(4)
add wave -radix hex /$tb/dut/register_bank/mem(5) /$tb/dut/register_bank/mem(6)
add wave -radix hex /$tb/dut/register_bank/mem(7) /$tb/dut/data_memory/mem(1)

add wave -radix unsigned /$tb/errors
