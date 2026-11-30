module ClassCounter(
input wire [2:0] class_number1,
input wire [2:0] class_number2,
input wire [2:0] class_number3,
input wire [2:0] class_number4,
input wire [2:0] class_number5,
input wire [2:0] class_number6,
input wire [2:0] class_number7,
input wire [2:0] class_number8,
input wire [2:0] class_number9,
input wire [2:0] class_number10,
output wire [4:0] class_count
);
parameter CLASS_LABEL = 1;

wire tree1;
wire tree2;
wire tree3;
wire tree4;
wire tree5;
wire tree6;
wire tree7;
wire tree8;
wire tree9;
wire tree10;


assign tree1 = (class_number1 == CLASS_LABEL);
assign tree2 = (class_number2 == CLASS_LABEL);
assign tree3 = (class_number3 == CLASS_LABEL);
assign tree4 = (class_number4 == CLASS_LABEL);
assign tree5 = (class_number5 == CLASS_LABEL);
assign tree6 = (class_number6 == CLASS_LABEL);
assign tree7 = (class_number7 == CLASS_LABEL);
assign tree8 = (class_number8 == CLASS_LABEL);
assign tree9 = (class_number9 == CLASS_LABEL);
assign tree10 = (class_number10 == CLASS_LABEL);

assign class_count = tree1 + tree2 + tree3 + tree4 + tree5 + tree6 + tree7 + tree8 + tree9 + tree10;

endmodule
