module Concatenator(
	input clk,
	input reset,
	input [15:0] data_in,
	output reg [1507:0] data_out,//31:0
	output data_ready
);

reg [6:0] counter; //1:0

assign data_ready = (counter == 104);//2

always@(negedge clk, negedge reset)
begin
	if (~reset)
	begin
		data_out <= 0;
		counter <= 0;
	end
	else
	begin
		if (counter[1:0] == 2'b0) //divisible by 4
			data_out <= {data_out[1497:0], data_in[9:0]};	//15:0
		else
			data_out <= {data_out[1491:0], data_in};	//15:0
		counter <= counter + 1'b1;
		if(counter == 104)//2
			counter <= 1;
	end


end


endmodule
