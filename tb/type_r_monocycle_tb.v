`timescale 1ns/1ps

module type_r_monocycle_tb;
    reg clk;
    reg reset;
    integer errors;

    PROCESSOR_MIPS dut (
        .clk(clk),
        .reset(reset),
        .debug_reg_addr(5'd0),
        .debug_mem_addr(6'd0),
        .debug_pc(),
        .debug_inst(),
        .debug_alu(),
        .debug_reg_data(),
        .debug_mem_data()
    );

    initial begin
        clk = 1'b0;
        forever #5 clk = ~clk; // Periodo = 10 ns (flancos positivos en 5, 15, 25...)
    end

    task check_register;
        input [4:0] register_number;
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

    task display_alu;
        input [8*4-1:0] operation;
        begin
            $display("%s (EX): A=%0d B=%0d ALUctl=%b ALUOut=%0d Zero=%b",
                     operation, dut.alu.A, dut.alu.B,
                     dut.alu_control_signal, dut.alu_result,
                     dut.alu_zero_flag);
        end
    endtask

    initial begin
        errors = 0;
        reset = 1'b1;
        #12 reset = 1'b0; // El flanco en t=5ns limpia los registros; en t=12ns soltamos reset

        // Recarga registersData.txt después del reset para conservar R1=10 y R2=3
        $readmemb("registersData.txt", dut.register_bank.mem);

        // Ciclos 1 y 2: ADD avanza por IF/ID e ID/EX
        repeat (2) @(posedge clk);

        // Ciclo 3 (35 ns): ADD está en etapa EX
        @(posedge clk); #1;
        display_alu("ADD");

        // Ciclo 4 (45 ns): ADD en MEM
        @(posedge clk); #1;

        // Ciclo 5 (55 ns): ADD completa WB -> R3 = 13
        @(posedge clk); #1;
        check_register(5'd3, 32'd13);

        // Ciclo 6 (65 ns): SUB en ID/EX
        @(posedge clk); #1;

        // Ciclo 7 (75 ns): SUB está en etapa EX
        @(posedge clk); #1;
        display_alu("SUB");

        // Ciclo 8 (85 ns): SUB en MEM
        @(posedge clk); #1;

        // Ciclo 9 (95 ns): SUB completa WB -> R4 = 10
        @(posedge clk); #1;
        check_register(5'd4, 32'd10);

        // Ciclo 10 (105 ns): AND en ID/EX
        @(posedge clk); #1;

        // Ciclo 11 (115 ns): AND está en etapa EX
        @(posedge clk); #1;
        display_alu("AND");

        // Ciclo 12 (125 ns): OR está en etapa EX
        @(posedge clk); #1;
        display_alu("OR");

        // Ciclo 13 (135 ns): SLT está en etapa EX | AND completa WB -> R5 = 8
        @(posedge clk); #1;
        display_alu("SLT");
        check_register(5'd5, 32'd8);

        // Ciclo 14 (145 ns): OR completa WB -> R6 = 15
        @(posedge clk); #1;
        check_register(5'd6, 32'd15);

        // Ciclo 15 (155 ns): SLT completa WB -> R7 = 1
        @(posedge clk); #1;
        check_register(5'd7, 32'd1);

        if (errors == 0)
            $display("PASS: type-R instructions executed correctly in pipeline.");
        else
            $display("FAIL: %0d type-R checks failed.", errors);

        $stop;
    end
endmodule