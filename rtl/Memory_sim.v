module Memory #(parameter Num_Words = 512, parameter Init_File = "x.mif")
  (input [8:0] address, input clock, input [63:0] data, input wren, output reg [63:0] q);
  reg [63:0] mem [0:Num_Words-1];
  initial $readmemh(Init_File, mem);
  always @(posedge clock) q <= mem[address];
endmodule
