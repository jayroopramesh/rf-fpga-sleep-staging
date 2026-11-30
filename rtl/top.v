module top(
				input clk,
				input reset,
				inout  wire [15:0] SRAM_DQ,       
				output wire [19:0] SRAM_ADDR,     
				output wire        SRAM_LB_N,      
				output wire        SRAM_UB_N,     
				output wire        SRAM_CE_N,     	
				output wire        SRAM_OE_N,     	
				output wire        SRAM_WE_N,
				output wire data_ready,
				output [6:0] hex
);


//	wire data_ready;
	wire [1507:0] packet; //31:0 //63:0



wire [2:0] class_label;
reg [1507:0] data;

reg [31:0] counter;
reg systemClk;
wire 	toggle;  



assign toggle = (counter == 120192);


// Tff 
always@(negedge clk or negedge reset)
	if (~reset) 			systemClk = 0; 
	else if (toggle)		systemClk = ~systemClk; 




// counter prescaler 
always@(posedge clk or negedge reset)
	if(~reset) 
						counter <= 0;
	else
		if 	(toggle) 	
						counter <= 0;
		else  		counter <= counter+1;


SRAMConcatenator SRAM(
								systemClk,
								reset,
								SRAM_DQ,       
								SRAM_ADDR,     
								SRAM_LB_N,      
								SRAM_UB_N,     
								SRAM_CE_N,     	
								SRAM_OE_N,     	
								SRAM_WE_N,
								data_ready,
								packet
);

always @ (negedge data_ready, negedge reset)
begin
	if(~reset)
		data <= 0;
	else
		data <= packet;
end

RandomForest RF(
						data,
						data_ready,
						reset,
						class_label
);

SevenSegmentDecoder sevseg(hex, {1'b0, class_label}); 

endmodule
