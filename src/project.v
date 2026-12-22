/*
 * Copyright (c) 2026 GuideSomkid
 * SPDX-License-Identifier: Apache-2.0
 */

`default_nettype none

module tt_um_guidesomkid_knock (
    input  wire [7:0] ui_in,    // Dedicated inputs
    output wire [7:0] uo_out,   // Dedicated outputs
    input  wire [7:0] uio_in,   // IOs: Input path
    output wire [7:0] uio_out,  // IOs: Output path
    output wire [7:0] uio_oe,   // IOs: Enable path (active high: 0=input, 1=output)
    input  wire       ena,      // always 1 when the design is powered, so you can ignore it
    input  wire       clk,      // clock
    input  wire       rst_n     // reset_n - low to reset
);

  wire x = ui_in[0];

  // state = how much of the knock 1-0-1 has been heard
  reg [1:0] state;
  reg [3:0] count;

  reg [1:0] next;
  always @(*) begin
    case (state)
      2'd0: next = x ? 2'd1 : 2'd0;
      2'd1: next = x ? 2'd1 : 2'd2;
      2'd2: next = x ? 2'd3 : 2'd0;
      default: next = x ? 2'd1 : 2'd2;
    endcase
  end

  always @(posedge clk) begin
    if (!rst_n) begin
      state <= 2'd0;
      count <= 4'd0;
    end else begin
      state <= next;
      if (next == 2'd3) count <= count + 4'd1;
    end
  end

  assign uo_out  = {count, 3'b000, state == 2'd3};
  assign uio_out = 8'd0;
  assign uio_oe  = 8'd0;

  // List all unused inputs to prevent warnings
  wire _unused = &{ena, ui_in[7:1], uio_in, 1'b0};

endmodule
