module dut(
    input a, input b, input cin,
    output [1:0] q
);

assign q = a + b + cin;

endmodule
