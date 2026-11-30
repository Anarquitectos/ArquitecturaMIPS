set tb jump_branch_tb
add wave -divider Reloj
add wave /$tb/clk /$tb/reset
add wave -divider Fetch
add wave -radix unsigned /$tb/dut/pc_out /$tb/dut/pc_in
add wave -radix hex /$tb/dut/instruction /$tb/dut/im_out_ID
add wave -divider Control_Jump_Branch
add wave /$tb/dut/jump /$tb/dut/branch /$tb/dut/branch_MEM /$tb/dut/Zero_MEM /$tb/dut/branch_AND
add wave -radix unsigned /$tb/dut/jump_address /$tb/dut/branch_target_MEM
add wave -divider Datos_y_Buffers
add wave -radix hex /$tb/dut/read_data1 /$tb/dut/read_data2 /$tb/dut/sign_ext /$tb/dut/alu_input_b
add wave -radix binary /$tb/dut/alu_control_signal
add wave -radix hex /$tb/dut/alu_result
add wave /$tb/dut/alu_zero_flag
add wave -radix unsigned /$tb/dut/write_reg_WB
add wave -radix hex /$tb/dut/write_back_data
add wave -radix hex /$tb/dut/register_bank/mem