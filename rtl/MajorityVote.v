module MajorityVote(
input [4:0] class1_count,
input [4:0] class2_count,
input [4:0] class3_count,
input [4:0] class4_count,
input [4:0] class5_count,
output wire [2:0] class_label
);


wire [7:0] mux1;
wire [7:0] mux2;
wire [7:0] mux3;
wire [7:0] mux4;


	
assign mux1 = (class1_count[4:0] < class2_count[4:0])? {3'b010,class2_count} : {3'b001,class1_count};
	
assign mux2 = (mux1[4:0] < class3_count[4:0])? {3'b011,class3_count} : mux1;

assign mux3 = (mux2[4:0] < class4_count[4:0])? {3'b100,class4_count} : mux2;
	
assign mux4 = (mux3[4:0] < class5_count[4:0])? {3'b101,class5_count} : mux3;

assign class_label = mux4[7:5];

endmodule
