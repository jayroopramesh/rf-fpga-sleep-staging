module SevenSegmentDecoder (hex, in); 
input [3:0] in; 
output reg [6:0] hex; 
always @(in) 
case (in)//b6543210 
0:hex = 7'b1000000; 	//7'h40
1:hex = 7'b1111001; 	//7'h79
2:hex = 7'b0100100; 	//7'h24
3:hex = 7'b0110000; 	//7'h30
4:hex = 7'b0011001; 	//7'h19
5:hex = 7'b0010010; 	//7'h12
6:hex = 7'b0000010; 	//7'h02
7:hex = 7'b1111000; 	//7'h78
8:hex = 7'b0000000; 	//7'h00
9:hex = 7'b0010000; 	//7'h10
10:hex = 7'b0001000; //7'h08
11:hex = 7'b0000011; //7'h03
12:hex = 7'b1000110; //7'h46
13:hex = 7'b0100001; //7'h21
14:hex = 7'b0000110; //7'h06
15:hex = 7'b0001110; //7'h0E
default:hex = 7'bx; 	//7'hx
endcase 
endmodule