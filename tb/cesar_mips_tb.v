`timescale 1ns/1ps

// Testbench para probar el programa generado por assembler/ensamblador.py.
// Ejecutar ModelSim desde la carpeta raíz ArquitecturaMIPS, donde están:
// instrucciones.txt, memram.txt y registersData.txt.

module cesar_mips_tb;

    // BEGIN GENERATED CESAR LENGTH
    localparam integer LEN = 10;
    // END GENERATED CESAR LENGTH
    localparam integer OUTPUT_START_WORD = 18; // Dirección byte 72 / 4
    localparam [31:0] COMPLETION_MARKER = 32'h00005A5A;

    reg clk;
    reg reset;

    integer i;
    integer errors;
    integer output_writes;
    integer cycle;
    reg [7:0] expected [0:LEN-1];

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
        forever #5 clk = ~clk;
    end

    // Contar las escrituras en MEM, donde la RAM realmente recibe la dirección.
    always @(posedge clk) begin
        if (reset) begin
            cycle <= 0;
        end else begin
            cycle <= cycle + 1;
            if (dut.memWrite_MEM &&
                dut.alu_result_MEM[7:2] >= OUTPUT_START_WORD &&
                dut.alu_result_MEM[7:2] < OUTPUT_START_WORD + LEN)
                output_writes = output_writes + 1;
        end
    end

    task check_output;
        integer j;
        reg [31:0] actual;
        begin
            $display("");
            $display("========== RESULTADO DEL PROGRAMA CESAR ==========");

            for (j = 0; j < LEN; j = j + 1) begin
                actual = dut.data_memory.mem[OUTPUT_START_WORD + j];

                if (actual[7:0] !== expected[j]) begin
                    $display(
                        "FAIL RAM[%0d]: ASCII=%0d ('%c'), esperado ASCII=%0d ('%c')",
                        OUTPUT_START_WORD + j,
                        actual[7:0], actual[7:0],
                        expected[j], expected[j]
                    );
                    errors = errors + 1;
                end else begin
                    $display(
                        "PASS RAM[%0d]: ASCII=%0d ('%c')",
                        OUTPUT_START_WORD + j,
                        actual[7:0], actual[7:0]
                    );
                end
            end

            if (errors == 0)
                $display("PASS: el resultado en RAM coincide con el texto esperado.");
            else
                $display("FAIL: %0d caracter(es) no coinciden.", errors);

            $display("==================================================");
        end
    endtask

    initial begin
        errors = 0;
        output_writes = 0;
        cycle = 0;
        reset = 1'b1;

        // BEGIN GENERATED CESAR EXPECTED
        expected[0] = 8'd67;
        expected[1] = 8'd65;
        expected[2] = 8'd66;
        expected[3] = 8'd69;
        expected[4] = 8'd32;
        expected[5] = 8'd66;
        expected[6] = 8'd65;
        expected[7] = 8'd76;
        expected[8] = 8'd76;
        expected[9] = 8'd79;
        // END GENERATED CESAR EXPECTED

        // Esperar a que terminen los $readmemb iniciales de ROM/RAM/registros.
        #1;

        // Cargar explícitamente el archivo recién generado por Python.
        // Debe ejecutarse ModelSim desde la raíz del proyecto.
        $readmemb("instrucciones.txt", dut.instruction_memory.mem);

        // El programa generado carga su propia frase y sus constantes.
        // Por eso iniciamos limpios los registros y las 64 palabras de RAM.
        for (i = 0; i < 32; i = i + 1)
            dut.register_bank.mem[i] = 32'd0;

        for (i = 0; i < 64; i = i + 1)
            dut.data_memory.mem[i] = 32'd0;

        // Mantener reset activo y después comenzar ejecución.
        #11 reset = 1'b0;

        $display("Iniciando simulacion del programa Cesar...");
        $display("ROM: instrucciones.txt");
        $display("Se esperan %0d escrituras de salida desde RAM[%0d] y la marca de fin.",
                 LEN, OUTPUT_START_WORD);

        // El generador inserta los NOPs de datos y control; el marcador en RAM[63]
        // señala que el programa terminó de procesar toda la frase.
        i = 0;
        while (dut.data_memory.mem[63] !== COMPLETION_MARKER && i < 1000) begin
            @(posedge clk);
            #1;
            i = i + 1;
        end

        if (dut.data_memory.mem[63] !== COMPLETION_MARKER) begin
            $display("FAIL: tiempo agotado. Solo se detectaron %0d escrituras de salida.",
                     output_writes);
            $display("Revisa instrucciones.txt, sus NOPs de pipeline y el marcador en RAM[63].");
            errors = errors + 1;
        end else begin
            check_output();
            if (output_writes !== LEN) begin
                $display("FAIL: se detectaron %0d escrituras; se esperaban %0d.",
                         output_writes, LEN);
                errors = errors + 1;
            end else begin
                $display("PASS: se detectaron las %0d escrituras en la etapa MEM.", LEN);
            end
            $display("Ciclos observados despues de liberar reset: %0d", i);
            $display("PC al finalizar: %0d", dut.pc_out);
        end

        if (errors == 0)
            $display("PASS: el programa Cesar produjo el texto esperado.");
        else
            $display("FAIL: %0d verificaciones de Cesar fallaron.", errors);
        $finish;
    end

endmodule
