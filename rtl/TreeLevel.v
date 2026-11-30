module TreeLevel(
	input [9:0] Address,					//address of current decision tree node
												//10 levels in decision tree = 1024 nodes
												//1024 nodes require 10 bits for address
												
	input [1507:0] Data,					//incoming data instance to be classified
												//58 bits per feature (30 integer + 28 fraction)
												//unsigned because all values are positive
												//58 bits * 26 features = 1508 bits per instance
	
	
	input clk,								//synchronizing clock
	
	input reset,							//asynchronous reset
	
//	output wire [9:0] effectiveAddress,		//effective address
//
//	output wire [63:0] q_sig,					//node details
//												//bit 63 - classification done (1)/not done(0)
//												
//												//case bit 63 == not done (0)
//												//bits 62:58 -  feature index to select one of 26 features
//												//bits 57:0 - feature threshold of node
//												
//												//case bit 63 == done (1)
//												//bits 62:60 - class number (1 to 5)
//												
//	output wire [57:0] selectedFeature,		//value of selected feature for this data instance
//	output wire [57:0] threshold,
//	output wire agb_sig,							//selectedFeature <= threshold - no (0)/yes (1)
//	output wire [9:0] calculated_Next_Address,	//address of next node
//	
	output reg [9:0] Next_Address,	//address of next decision tree node
	
	output reg [1507:0] Next_Data,		//pass data instance to next decision tree level
	output reg [2:0] Next_Class
);

	parameter Num_Words = 1;			//number of words in memory = 2^m 
												//where m is decitsion tree level
												
	parameter Init_File = "Tree1_Level0_mem.mif";	//memory initialization file
	
	wire [8:0] effectiveAddress;		//effective address

	wire [63:0] q_sig;					//node details
												//bit 63 - classification done (1)/not done(0)
												
												//case bit 63 == not done (0)
												//bits 62:58 -  feature index to select one of 26 features
												//bits 57:0 - feature threshold of node
												
												//case bit 63 == done (1)
												//bits 62:60 - class number (1 to 5)
												
	wire [57:0] selectedFeature;		//value of selected feature for this data instance
	wire agb_sig;							//selectedFeature <= threshold - no (0)/yes (1)
	wire [9:0] calculated_Next_Address;	//address of next node
//	wire [2:0] output_Class;
	
	





//effective Address = Address - 2^m + 1	(m = 0, 1, 2, ...)
assign effectiveAddress = Address - Num_Words + 10'h1;

						
Memory #(Num_Words, Init_File)	Memory_init	(			
															.address ( effectiveAddress ),
															.clock ( ~clk ),
															.data ( 64'b0 ),
															.wren ( 1'b0 ),
															.q ( q_sig )
															);

//route the value of only one feature to be compared to its threshold														
assign selectedFeature = (q_sig[62:58] == 0)? Data[1507:1450] : (q_sig[62:58] == 1)? Data[1449:1392] : (q_sig[62:58] == 2)? Data[1391:1334] : (q_sig[62:58] == 3)? Data[1333:1276] : (q_sig[62:58] == 4)? Data[1275:1218] : (q_sig[62:58] == 5)? Data[1217:1160] : (q_sig[62:58] == 6)? Data[1159:1102] : (q_sig[62:58] == 7)? Data[1101:1044] : (q_sig[62:58] == 8)? Data[1043:986] : (q_sig[62:58] == 9)? Data[985:928] : (q_sig[62:58] == 10)? Data[927:870] : (q_sig[62:58] == 11)? Data[869:812] : (q_sig[62:58] == 12)? Data[811:754] : (q_sig[62:58] == 13)? Data[753:696] : (q_sig[62:58] == 14)? Data[695:638] : (q_sig[62:58] == 15)? Data[637:580] : (q_sig[62:58] == 16)? Data[579:522] : (q_sig[62:58] == 17)? Data[521:464] : (q_sig[62:58] == 18)? Data[463:406] : (q_sig[62:58] == 19)? Data[405:348] : (q_sig[62:58] == 20)? Data[347:290] : (q_sig[62:58] == 21)? Data[289:232] : (q_sig[62:58] == 22)? Data[231:174] : (q_sig[62:58] == 23)? Data[173:116] : (q_sig[62:58] == 24)? Data[115:58] : (q_sig[62:58] == 25)? Data[57:0] : 58'b1111111111111111111111111111111111111111111111111111111111;

	
//selectedFeature > threshold - no (0)/yes (1)
assign agb_sig = (selectedFeature[57:0] > q_sig[57:0]);


//next address = 2*current address + a less than b + 1	
assign calculated_Next_Address = {Address[8:0], 1'b0} + agb_sig + 10'h1;						


//assign output_Class = (q_sig[63]) ?	q_sig[62:60] : 3'b0;

//register the resulting outputs (Next Address, Next Data)
always@ (posedge clk, negedge reset)
begin
	if (~reset)							//falling edge asynchronous reset
	begin
		Next_Address <= 10'b0;
		Next_Data <= 1508'b0;
		Next_Class <= 3'b0;
	end
	else
	begin									//register at rising edge of the clock
		Next_Address <= calculated_Next_Address;																			
		Next_Data <= Data;		//pass data instance to next level of decision tree
		Next_Class <= q_sig[62:60];
	end
end


endmodule 