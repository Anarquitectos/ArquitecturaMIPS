foreach required_file {instrucciones.txt instrucciones_tipoI.txt registersData.txt memram.txt} {
    if {![file exists $required_file]} {
        error "No se encontro $required_file en [pwd]."
    }
}

if {![file isdirectory work]} {
    vlib work
}

vlog -work work \
    src/datapath/adder.v \
    src/datapath/alu.v \
    src/datapath/mux.v \
    src/datapath/pc.v \
    src/datapath/ram.v \
    src/datapath/register_bank.v \
    src/datapath/rom.v \
    src/datapath/shiftLeft.v \
    src/datapath/signExt.v \
    src/control/alu_control.v \
    src/control/control_unit.v \
    src/pipeline/if_id.v \
    src/pipeline/id_ex.v \
    src/pipeline/ex_mem.v \
    src/pipeline/mem_wb.v \
    src/processor_top.v \
    tb/type_i_monocycle_tb.v

vsim -lib work type_i_monocycle_tb
do {tb/type_i_wave.do}
run -all
