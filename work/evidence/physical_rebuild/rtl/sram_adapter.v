// Sky130 physical adapter for the 32x1024 word CPU SRAM logical interface.
// Uses ORFS sky130_sram_1rw1r_128x256_8 (256 rows x 128 bits, byte write):
// four 32-bit lanes share one row; addr[9:8] selects the lane.
module vortex_sp_32x1024_w4 (
    input  wire        clk0,
    input  wire        csb0,
    input  wire [3:0]  wmask0,
    input  wire [9:0]  addr0,
    input  wire [31:0] din0,
    input  wire        clk1,
    input  wire        csb1,
    input  wire [9:0]  addr1,
    output wire [31:0] dout1
);
  wire [1:0] wlane = addr0[9:8];
  reg  [1:0] rlane_q;
  always @(posedge clk1) rlane_q <= addr1[9:8];

  wire [15:0] macro_wmask = {12'b0, wmask0} << {wlane, 2'b00};
  wire        macro_web   = ~(|wmask0);
  wire [127:0] macro_din  = {4{din0}};
  wire [127:0] macro_dout;
  wire [127:0] macro_dout0_unused;

  sky130_sram_1rw1r_128x256_8 storage (
    .clk0(clk0), .csb0(csb0), .web0(macro_web), .wmask0(macro_wmask),
    .addr0(addr0[7:0]), .din0(macro_din), .dout0(macro_dout0_unused),
    .clk1(clk1), .csb1(csb1), .addr1(addr1[7:0]), .dout1(macro_dout)
  );

  wire [31:0] lane0 = macro_dout[31:0];
  wire [31:0] lane1 = macro_dout[63:32];
  wire [31:0] lane2 = macro_dout[95:64];
  wire [31:0] lane3 = macro_dout[127:96];
  assign dout1 = (rlane_q == 2'd0) ? lane0 :
                 (rlane_q == 2'd1) ? lane1 :
                 (rlane_q == 2'd2) ? lane2 : lane3;
endmodule
