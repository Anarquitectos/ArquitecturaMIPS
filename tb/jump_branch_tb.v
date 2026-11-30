`timescale 1ns/1ps

module jump_branch_tb;
    reg clk;
    reg reset;
    integer errors;
    integer i;

    PROCESSOR_MIPS dut (
        .clk(clk),
        .reset(reset),
        .debug_reg_addr(5'd0),
        .debug_pc(),
        .debug_inst(),
        .debug_alu(),
        .debug_reg_data()
    );

    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk; // Periodo = 10 ns (flancos positivos en 5, 15, 25...)
    end

    task check_register;
        input [4:0]  register_number;
        input [31:0] expected_value;
        begin
            if (dut.register_bank.mem[register_number] !== expected_value) begin
                $display("ERROR: R%0d = %h, expected %h",
                         register_number,
                         dut.register_bank.mem[register_number],
                         expected_value);
                errors = errors + 1;
            end else begin
                $display("OK:    R%0d = %h",
                         register_number,
                         dut.register_bank.mem[register_number]);
            end
        end
    endtask

    task display_stage;
        input [8*12-1:0] stage_label;
        begin
            $display("%s: PC=%0d IR_ID=%h Jump=%b JumpAddr=%0d | Branch_MEM=%b Zero_MEM=%b BranchAND=%b BranchTarget=%0d",
                     stage_label,
                     dut.pc_out,
                     dut.im_out_ID,
                     dut.jump,
                     dut.jump_address,
                     dut.branch_MEM,
                     dut.Zero_MEM,
                     dut.branch_AND,
                     dut.branch_target_MEM);
        end
    endtask

    initial begin
        errors = 0;
        reset  = 1'b1;

        #1; // Deja que terminen los $readmemb iniciales de los modulos
        $readmemb("instrucciones_jump_branch.txt", dut.instruction_memory.mem);
        for (i = 0; i < 32; i = i + 1) dut.register_bank.mem[i] = 32'd0;
        for (i = 0; i < 64; i = i + 1) dut.data_memory.mem[i]   = 32'd0;

        #11 reset = 1'b0; // Flanco en t=5ns limpia registros; en t=12ns soltamos reset

        // Ciclos 1 a 5: ADDI R1=5 y ADDI R2=5 avanzan hasta WB (ciclo 5 -> 55ns)
        repeat (5) @(posedge clk); #1;
        display_stage("WB_R1");
        check_register(5'd1, 32'd5);

        // Ciclo 6 (65 ns): ADDI R2=5 completa WB | BEQ (dir 8) en MEM toma salto a PC=16
        @(posedge clk); #1;
        display_stage("BEQ_TOMADO");
        check_register(5'd2, 32'd5);

        // Ciclos 7 a 10: PC=16 (addi R4=7) entra y llega a WB en ciclo 10 (105 ns)
        repeat (4) @(posedge clk); #1;
        display_stage("WB_R4");
        check_register(5'd3, 32'd9); // En pipeline sin flush, dir 12 entro antes del salto
        check_register(5'd4, 32'd7); // Destino del beq tomado (dir 16)

        // Ciclos 11 a 13: BEQ no tomado (dir 20) en MEM + J 10 (dir 28) en ID salta a PC=40
        repeat (3) @(posedge clk); #1;
        display_stage("JUMP_TOMADO");

        // Ciclos 14 a 18: ADDI R5=3 (dir 24) y destino del Jump ADDI R6=4 (dir 40) completan WB
        repeat (5) @(posedge clk); #1;
        display_stage("WB_FINAL");
        check_register(5'd5, 32'd3); // BEQ no tomado, sigue flujo normal
        check_register(5'd7, 32'd9); // Delay slot de 1 ciclo de J en etapa ID (dir 32)
        check_register(5'd8, 32'd0); // Saltada por J (dir 36 no se ejecuta)
        check_register(5'd6, 32'd4); // Destino del J (dir 40)

        if (errors == 0)
            $display("PASS: j y beq (salta y no salta) correctos en pipeline.");
        else
            $display("FAIL: %0d verificaciones fallaron.", errors);

        $stop;
    end
endmodule