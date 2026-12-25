module dut(
    input [3:0] a, input [3:0] b, input [1:0] op,
    output [3:0] q
);

assign q = op == 0 ? a + b :
           op == 1 ? a - b :
           op == 2 ? a & b : a | b;

endmodule
