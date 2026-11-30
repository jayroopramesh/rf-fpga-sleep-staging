module Tree(
								
	input [1507:0] Data,					//incoming data instance to be classified
												//58 bits per feature (30 integer + 28 fraction)
												//unsigned because all values are positive
												//58 bits * 26 features = 1508 bits per instance
	
	
	input clk,								//synchronizing clock
	
	input reset,							//asynchronous reset
	
//	output wire [9:0] effectiveAddress0,	
//	output wire [63:0] q_sig0,				
//	output wire [57:0] selectedFeature0,
//	output wire [57:0] threshold0,	
//	output wire 			agb_sig0,						
//	output wire [9:0] calculated_Next_Address0,	
//	output wire [9:0] output_Class0,
//	output wire [9:0] effectiveAddress1,
//	output wire [63:0] q_sig1,																
//	output wire [57:0] selectedFeature1,
//	output wire [57:0] threshold1,	
//	output wire 				agb_sig1,							
//	output wire [9:0] calculated_Next_Address1,	
//	output wire [9:0] output_Class1,
//	output wire [9:0] effectiveAddress2,	
//	output wire [63:0] q_sig2,				
//	output wire [57:0] selectedFeature2,
//	output wire [57:0] threshold2,	
//	output wire 			agb_sig2,							
//	output wire [9:0] calculated_Next_Address2,	
//	output wire [9:0] output_Class2,
//	output wire [9:0] effectiveAddress3,		
//	output wire [63:0] q_sig3,					
//	output wire [57:0] selectedFeature3,
//	output wire [57:0] threshold3,	
//	output wire 			agb_sig3,				
//	output wire [9:0] calculated_Next_Address3,
//	output wire [9:0] output_Class3,
//	output wire [9:0] effectiveAddress4,	
//	output wire [63:0] q_sig4,					
//	output wire [57:0] selectedFeature4,
//	output wire [57:0] threshold4,	
//	output wire 			agb_sig4,				
//	output wire [9:0] calculated_Next_Address4,
//	output wire [9:0] output_Class4,
//	output wire [9:0]  effectiveAddress5,		
//	output wire [63:0] q_sig5,	
//	output wire [57:0] selectedFeature5,	
//		output wire [57:0] threshold5,
//	output wire 		 	agb_sig5,	  
//	output wire [9:0] calculated_Next_Address5,
//	output wire [9:0] output_Class5,
//	output wire [9:0]  effectiveAddress6,		
//	output wire [63:0] q_sig6,	
//	output wire [57:0] selectedFeature6,	
//		output wire [57:0] threshold6,
//	output wire 		 	agb_sig6,	  
//	output wire [9:0] calculated_Next_Address6,
//	output wire [9:0] output_Class6,
//	output wire [9:0]  effectiveAddress7,		
//	output wire [63:0] q_sig7,	
//	output wire [57:0] selectedFeature7,	
//		output wire [57:0] threshold7,
//	output wire 		 	agb_sig7,	  
//	output wire [9:0] calculated_Next_Address7,
//	output wire [9:0] output_Class7,
//	output wire [9:0]  effectiveAddress8,		
//	output wire [63:0] q_sig8,	
//	output wire [57:0] selectedFeature8,
//	output wire [57:0] threshold8,	
//	output wire 		 	agb_sig8,	  
//	output wire [9:0] calculated_Next_Address8,
//	output wire [9:0] output_Class8,
//	output wire [9:0]  effectiveAddress9,		
//	output wire [63:0] q_sig9,	
//	output wire [57:0] selectedFeature9,	
//		output wire [57:0] threshold9,
//	output wire 		 	agb_sig9,	  
//	output wire [9:0] calculated_Next_Address9,
//	output wire [9:0] output_Class9,
//output wire [9:0] address_level0,
//output wire [9:0] address_level1,
//output wire [9:0] address_level2,
//output wire [9:0] address_level3,
//output wire [9:0] address_level4,
//output wire [9:0] address_level5,
//output wire [9:0] address_level6,
//output wire [9:0] address_level7,
//output wire [9:0] address_level8,
//output wire [9:0] address_level9,
//
//output wire [1507:0] data_level0,
//output wire [1507:0] data_level1,
//output wire [1507:0] data_level2,
//output wire [1507:0] data_level3,
//output wire [1507:0] data_level4,
//output wire [1507:0] data_level5,
//output wire [1507:0] data_level6,
//output wire [1507:0] data_level7,
//output wire [1507:0] data_level8,
//output wire [1507:0] data_level9,
// 
//output wire [2:0] class0,
//output wire [2:0] class1,
//output wire [2:0] class2,
//output wire [2:0] class3,
//output wire [2:0] class4,
//output wire [2:0] class5,
//output wire [2:0] class6,
//output wire [2:0] class7,
//output wire [2:0] class8,
	output wire [2:0] class_number				//class of data instance

);

parameter File0 = "Tree1_Level0_mem.mif";
parameter File1 = "Tree1_Level1_mem.mif";
parameter File2 = "Tree1_Level2_mem.mif";
parameter File3 = "Tree1_Level3_mem.mif";
parameter File4 = "Tree1_Level4_mem.mif";
parameter File5 = "Tree1_Level5_mem.mif";
parameter File6 = "Tree1_Level6_mem.mif";
parameter File7 = "Tree1_Level7_mem.mif";
parameter File8 = "Tree1_Level8_mem.mif";
parameter File9 = "Tree1_Level9_mem.mif";

wire [9:0] address_level0;
wire [9:0] address_level1;
wire [9:0] address_level2;
wire [9:0] address_level3;
wire [9:0] address_level4;
wire [9:0] address_level5;
wire [9:0] address_level6;
wire [9:0] address_level7;
wire [9:0] address_level8;
wire [9:0] address_level9;

wire [1507:0] data_level0;
wire [1507:0] data_level1;
wire [1507:0] data_level2;
wire [1507:0] data_level3;
wire [1507:0] data_level4;
wire [1507:0] data_level5;
wire [1507:0] data_level6;
wire [1507:0] data_level7;
wire [1507:0] data_level8;
wire [1507:0] data_level9;

wire [2:0] class0;
wire [2:0] class1;
wire [2:0] class2;
wire [2:0] class3;
wire [2:0] class4;
wire [2:0] class5;
wire [2:0] class6;
wire [2:0] class7;
wire [2:0] class8;

reg [1507:0] Current_Data;




//register the incoming inputs (Address, Data)
always@ (posedge clk, negedge reset)
begin
	if (~reset)							//falling edge asynchronous reset
	begin
		Current_Data <= 1508'b0;
	end
	else
	begin									//register at rising edge of the clock
		Current_Data <= Data;
	end
end

	
	
TreeLevel #(1,File0) level0(
	10'b0,					
	Current_Data,					
	clk,			
	reset,
//	effectiveAddress0,	
//	q_sig0,				
//	selectedFeature0,
//	threshold0,	
//	agb_sig0,						
//	calculated_Next_Address0,	
//	output_Class0,
	address_level0,
	data_level0,
	class0	
);


TreeLevel #(2,File1) level1(
	address_level0,					
	data_level0,					
	clk,								
	reset,
//	effectiveAddress1,	
//	q_sig1,				
//	selectedFeature1,		
//	threshold1,
//	agb_sig1,						
//	calculated_Next_Address1,	
//	output_Class1,
	address_level1,	
	data_level1,
	class1	
);

TreeLevel #(4,File2) level2(
	address_level1,
	data_level1,
	clk,								
	reset,
//	effectiveAddress2,	
//	q_sig2,				
//	selectedFeature2,		
//	threshold2,
//	agb_sig2,						
//	calculated_Next_Address2,	
//	output_Class2,
	address_level2,
	data_level2,
	class2
);

TreeLevel #(8,File3) level3(
	address_level2,
	data_level2,
	clk,								
	reset,
//	effectiveAddress3,	
//	q_sig3,				
//	selectedFeature3,	
//	threshold3,	
//	agb_sig3,						
//	calculated_Next_Address3,	
//	output_Class3,
	address_level3,
	data_level3,
	class3
);

TreeLevel #(16,File4) level4(
	address_level3,
	data_level3,
	clk,								
	reset,
//	effectiveAddress4,	
//	q_sig4,				
//	selectedFeature4,		
//	threshold4,
//	agb_sig4,						
//	calculated_Next_Address4,	
//	output_Class4,
	address_level4,
	data_level4,
	class4	
);

TreeLevel #(32,File5) level5(
	address_level4,
	data_level4,
	clk,								
	reset,
//	effectiveAddress5,	
//	q_sig5,				
//	selectedFeature5,		
//	threshold5,
//	agb_sig5,						
//	calculated_Next_Address5,	
//	output_Class5,
	address_level5,
	data_level5,
	class5	
);

TreeLevel #(64,File6) level6(
	address_level5,
	data_level5,
	clk,								
	reset,
//	effectiveAddress6,	
//	q_sig6,				
//	selectedFeature6,	
//	threshold6,	
//	agb_sig6,						
//	calculated_Next_Address6,	
//	output_Class6,
	address_level6,
	data_level6,
	class6
);

TreeLevel #(128,File7) level7(
	address_level6,
	data_level6,
	clk,								
	reset,
//	effectiveAddress7,	
//	q_sig7,				
//	selectedFeature7,
//	threshold7,		
//	agb_sig7,						
//	calculated_Next_Address7,	
//	output_Class7,
	address_level7,
	data_level7,
	class7	
);

TreeLevel #(256,File8) level8(
	address_level7,
	data_level7,
	clk,								
	reset,
//	effectiveAddress8,	
//	q_sig8,				
//	selectedFeature8,	
//	threshold8,	
//	agb_sig8,						
//	calculated_Next_Address8,	
//	output_Class8,
	address_level8,
	data_level8,
	class8
);

TreeLevel #(512,File9) level9(
	address_level8,
	data_level8,
	clk,								
	reset,
//	effectiveAddress9,	
//	q_sig9,				
//	selectedFeature9,	
//	threshold9,	
//	agb_sig9,						
//	calculated_Next_Address9,	
//	output_Class9,
	address_level9,
	data_level9,
	class_number
);



endmodule
