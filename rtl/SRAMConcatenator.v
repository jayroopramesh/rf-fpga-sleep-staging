module SRAMConcatenator(
	input	  clk,
	input reset,
	inout  wire [15:0] SRAM_DQ,       
	output wire [19:0] SRAM_ADDR,     
	output wire        SRAM_LB_N,      
	output wire        SRAM_UB_N,     
	output wire        SRAM_CE_N,     	
	output wire        SRAM_OE_N,     	
	output wire        SRAM_WE_N,
	output wire data_ready,
	output reg [1507:0] packet //31:0 //63:0
);

reg [1:0] counter;

wire addressClk;
reg [19:0]input_address;
wire [15:0] readdata;
wire [1507:0] data_out; //31:0 //63:0
wire valid;


always@(posedge clk, negedge reset)
begin
	if(~reset)
		counter <= 0;
	else if(counter == 2) //99999999
		counter <= 1;
	else
		counter <= counter + 2'b1;
end

assign addressClk = (counter == 2);// ~|counter;


always@(negedge addressClk, negedge reset)
begin
	if(~reset)
		input_address <= 0;
	else if (input_address == 1039999)
		input_address <= 0;
	else 
		input_address <= input_address + 20'b1;
end



SRAM memory(
		input_address,       //  avalon_sram_slave.address			//	
		2'b11,    //                   .byteenable		//
		1'b1,          //                   .read				//
		1'b0,         //                   .write				//
		16'b0,     //                   .writedata			//
		readdata,      // 
		valid, //                   .readdatavalid	//
		clk,           //                clk.clk					//clock
		SRAM_DQ,       // external_interface.DQ					//input output data
		SRAM_ADDR,     //                   .ADDR				//address bus 2MB
		SRAM_LB_N,     //                   .LB_N				//SRAM Low-byte Data Mask 
		SRAM_UB_N,     //                   .UB_N				//SRAM High-byte Data Mask
		SRAM_CE_N,     //                   .CE_N				//SRAM Chip chipselect		
		SRAM_OE_N,     //                   .OE_N				//SRAM Output chipselect	
		SRAM_WE_N,     //                   .WE_N				//SRAM Write chipselect	
		reset          //              reset.reset				//reset
	);
				
Concatenator c(
	addressClk,
	reset,
	{readdata[7:0], readdata[15:8]},
	data_out,
	data_ready
);
	
always @ (posedge data_ready, negedge reset)
begin
	if(~reset)
		packet <= 0;
	else
		packet <= data_out;
end



endmodule
