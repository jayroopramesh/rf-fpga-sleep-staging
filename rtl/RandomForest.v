module RandomForest(
input [1507:0] Data,
input clk,
input reset,
output reg [2:0] class_label
);


wire [4:0] class1_count;
wire [4:0] class2_count;
wire [4:0] class3_count;
wire [4:0] class4_count;
wire [4:0] class5_count;

wire [2:0] next_class_label;

wire [2:0] class_number1;
wire [2:0] class_number2;
wire [2:0] class_number3;
wire [2:0] class_number4;
wire [2:0] class_number5;
wire [2:0] class_number6;
wire [2:0] class_number7;
wire [2:0] class_number8;
wire [2:0] class_number9;
wire [2:0] class_number10;

Tree #("Tree1_Level0_mem.mif", "Tree1_Level1_mem.mif", "Tree1_Level2_mem.mif", "Tree1_Level3_mem.mif", "Tree1_Level4_mem.mif", "Tree1_Level5_mem.mif", "Tree1_Level6_mem.mif", "Tree1_Level7_mem.mif", "Tree1_Level8_mem.mif", "Tree1_Level9_mem.mif")
	Tree1(
			Data,
			clk,
			reset,
			class_number1
);

Tree #("Tree2_Level0_mem.mif", "Tree2_Level1_mem.mif", "Tree2_Level2_mem.mif", "Tree2_Level3_mem.mif", "Tree2_Level4_mem.mif", "Tree2_Level5_mem.mif", "Tree2_Level6_mem.mif", "Tree2_Level7_mem.mif", "Tree2_Level8_mem.mif", "Tree2_Level9_mem.mif")
	Tree2(
			Data,
			clk,
			reset,
			class_number2
);

Tree #("Tree3_Level0_mem.mif", "Tree3_Level1_mem.mif", "Tree3_Level2_mem.mif", "Tree3_Level3_mem.mif", "Tree3_Level4_mem.mif", "Tree3_Level5_mem.mif", "Tree3_Level6_mem.mif", "Tree3_Level7_mem.mif", "Tree3_Level8_mem.mif", "Tree3_Level9_mem.mif")
	Tree3(
			Data,
			clk,
			reset,
			class_number3
);

Tree #("Tree4_Level0_mem.mif", "Tree4_Level1_mem.mif", "Tree4_Level2_mem.mif", "Tree4_Level3_mem.mif", "Tree4_Level4_mem.mif", "Tree4_Level5_mem.mif", "Tree4_Level6_mem.mif", "Tree4_Level7_mem.mif", "Tree4_Level8_mem.mif", "Tree4_Level9_mem.mif")
	Tree4(
			Data,
			clk,
			reset,
			class_number4
);

Tree #("Tree5_Level0_mem.mif", "Tree5_Level1_mem.mif", "Tree5_Level2_mem.mif", "Tree5_Level3_mem.mif", "Tree5_Level4_mem.mif", "Tree5_Level5_mem.mif", "Tree5_Level6_mem.mif", "Tree5_Level7_mem.mif", "Tree5_Level8_mem.mif", "Tree5_Level9_mem.mif")
	Tree5(
			Data,
			clk,
			reset,
			class_number5
);

Tree #("Tree6_Level0_mem.mif", "Tree6_Level1_mem.mif", "Tree6_Level2_mem.mif", "Tree6_Level3_mem.mif", "Tree6_Level4_mem.mif", "Tree6_Level5_mem.mif", "Tree6_Level6_mem.mif", "Tree6_Level7_mem.mif", "Tree6_Level8_mem.mif", "Tree6_Level9_mem.mif")
	Tree6(
			Data,
			clk,
			reset,
			class_number6
);

Tree #("Tree7_Level0_mem.mif", "Tree7_Level1_mem.mif", "Tree7_Level2_mem.mif", "Tree7_Level3_mem.mif", "Tree7_Level4_mem.mif", "Tree7_Level5_mem.mif", "Tree7_Level6_mem.mif", "Tree7_Level7_mem.mif", "Tree7_Level8_mem.mif", "Tree7_Level9_mem.mif")
	Tree7(
			Data,
			clk,
			reset,
			class_number7
);

Tree #("Tree8_Level0_mem.mif", "Tree8_Level1_mem.mif", "Tree8_Level2_mem.mif", "Tree8_Level3_mem.mif", "Tree8_Level4_mem.mif", "Tree8_Level5_mem.mif", "Tree8_Level6_mem.mif", "Tree8_Level7_mem.mif", "Tree8_Level8_mem.mif", "Tree8_Level9_mem.mif")
	Tree8(
			Data,
			clk,
			reset,
			class_number8
);

Tree #("Tree9_Level0_mem.mif", "Tree9_Level1_mem.mif", "Tree9_Level2_mem.mif", "Tree9_Level3_mem.mif", "Tree9_Level4_mem.mif", "Tree9_Level5_mem.mif", "Tree9_Level6_mem.mif", "Tree9_Level7_mem.mif", "Tree9_Level8_mem.mif", "Tree9_Level9_mem.mif")
	Tree9(
			Data,
			clk,
			reset,
			class_number9
);

Tree #("Tree10_Level0_mem.mif", "Tree10_Level1_mem.mif", "Tree10_Level2_mem.mif", "Tree10_Level3_mem.mif", "Tree10_Level4_mem.mif", "Tree10_Level5_mem.mif", "Tree10_Level6_mem.mif", "Tree10_Level7_mem.mif", "Tree10_Level8_mem.mif", "Tree10_Level9_mem.mif")
	Tree10(
			Data,
			clk,
			reset,
			class_number10
);


ClassCounter #(1) counter1(
									class_number1,
									class_number2,
									class_number3,
									class_number4,
									class_number5,
									class_number6,
									class_number7,
									class_number8,
									class_number9,
									class_number10,
									class1_count
);

ClassCounter #(2) counter2(
									class_number1,
									class_number2,
									class_number3,
									class_number4,
									class_number5,
									class_number6,
									class_number7,
									class_number8,
									class_number9,
									class_number10,
									class2_count
);

ClassCounter #(3) counter3(
									class_number1,
									class_number2,
									class_number3,
									class_number4,
									class_number5,
									class_number6,
									class_number7,
									class_number8,
									class_number9,
									class_number10,
									class3_count
);

ClassCounter #(4) counter4(
									class_number1,
									class_number2,
									class_number3,
									class_number4,
									class_number5,
									class_number6,
									class_number7,
									class_number8,
									class_number9,
									class_number10,
									class4_count
);

ClassCounter #(5) counter5(
									class_number1,
									class_number2,
									class_number3,
									class_number4,
									class_number5,
									class_number6,
									class_number7,
									class_number8,
									class_number9,
									class_number10,
									class5_count
);


MajorityVote Voter(
							class1_count,
							class2_count,
							class3_count,
							class4_count,
							class5_count,
							next_class_label
);

//register the resulting outputs (class label)
always@ (posedge clk, negedge reset)
begin
	if (~reset)							//falling edge asynchronous reset
	begin
		class_label <= 3'b000;
	end
	else
	begin									//register at rising edge of the clock
		class_label <= next_class_label;
	end
end



endmodule 