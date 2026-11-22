`timescale 1ns/1ps
module tb;
    reg clk=0;
    always #5 clk=~clk;
    reg [7:0] ctl=0;
    reg [15:0] payload=0;
    wire [15:0] status;
    wire [127:0] record_o;
    wire [7:0] accepts;
    fetch_usb dut(.*);

    // Packed record order: the byte at address 0 is in bits [7:0].
    localparam [127:0] PATTERN=128'hd22dfe01aa55c33c7e81f00f5aa5ff00;
    localparam [127:0] RAMP=128'h6f6e6d6c6b6a69686766656463626160;
    integer vector_id;
    task automatic cmd(input bit [2:0] op, input bit active, input bit [15:0] data);
        @(negedge clk); payload=data;
        @(negedge clk); ctl={~ctl[7],3'b000,active,op};
        repeat (2) @(posedge clk);
        #1;
    endtask
    task automatic check_state(input string stage, input logic [15:0] want_s, input logic [7:0] want_a);
        if (status !== want_s || accepts !== want_a)
            $fatal(1,"vector=%0d %s got status=%04h accepts=%0d; expected %04h %0d",
                    vector_id,stage,status,accepts,want_s,want_a);
    endtask
    task automatic snapshot(input string stage, input logic [15:0] want_s, input logic [7:0] want_a,
                            input logic [127:0] want_record);
        check_state(stage,want_s,want_a);
        if (want_s[10]) begin
            if (record_o !== want_record) $fatal(1,"%s record=%032h expected=%032h",stage,record_o,want_record);
            $display("OBS %0d %s %04h %0d %032h",vector_id,stage,status,accepts,record_o);
        end else
            $display("OBS %0d %s %04h %0d -",vector_id,stage,status,accepts);
    endtask
    task automatic fetch_ok(input string stage, input bit [7:0] n, input bit [127:0] pattern);
        cmd(5,1,0);
        repeat (20) @(posedge clk);
        #1; snapshot(stage,16'h0610,n,pattern);
    endtask
    task automatic run_vector(input integer id, input bit [127:0] pattern);
        integer i;
        vector_id=id;
        cmd(1,0,0); snapshot("clear",16'h0000,0,0);
        cmd(2,0,0); snapshot("begin",16'h0800,0,0);
        for (i=0;i<16;i=i+1) begin
            cmd(3,0,{i[7:0],pattern[8*i+:8]});
            check_state("write",16'h0801+i,0);
        end
        snapshot("loaded",16'h0810,0,0);
        cmd(4,0,0); snapshot("seal",16'h0210,0,0);
        cmd(0,1,16'h0f00); check_state("unaligned address",16'h0210,0);
        @(negedge clk); payload=0;
        #1; snapshot("ready",16'h2210,0,0);
        fetch_ok("fetch",1,pattern);
        cmd(6,1,0); snapshot("cancel-low",16'h2210,1,0);
        fetch_ok("refetch",2,pattern);
        cmd(7,1,0); snapshot("cancel-high",16'h0010,2,0);
        cmd(5,1,0); repeat (20) @(posedge clk);
        #1; snapshot("rejected",16'h4010,2,0);
    endtask
    initial begin
        $dumpfile("fetch_usb.vcd"); $dumpvars(0,tb);
        run_vector(1,PATTERN);
        run_vector(2,RAMP);
        $display("PASS native wrapper, both records"); $finish;
    end
endmodule
