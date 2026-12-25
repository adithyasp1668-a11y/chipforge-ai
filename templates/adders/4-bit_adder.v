module dut(
    input [3:0] a, input [3:0] b, input cin,
    output [4:0] q
);

assign q = a + b + cin;

endmodule
