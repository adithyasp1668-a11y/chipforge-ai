module dut(
    input [3:0] data, input [1:0] sel,
    output q
);

assign q = data[sel];

endmodule
