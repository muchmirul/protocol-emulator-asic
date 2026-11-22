`timescale 1ns/1ps
`default_nettype none

// Synthetic controller only. Compile with the addressed_peer implementation.
module control_tb;
    reg ctl_scl_low = 0;
    reg ctl_sda_low = 0;
    wire peer_sda_low;
    tri1 scl, sda;
    assign scl = ctl_scl_low  ? 1'b0 : 1'bz;
    assign sda = ctl_sda_low  ? 1'b0 : 1'bz;
    assign sda = peer_sda_low ? 1'b0 : 1'bz;
    addressed_peer peer(.scl(scl), .sda(sda), .pull_sda_low(peer_sda_low));

    // Works both from bus idle and immediately after a byte (SCL low).
    task automatic send_start();
        ctl_sda_low = 0;
        #10; ctl_scl_low = 0;
        #10;
        if ({scl,sda,peer_sda_low} !== 3'b110)
            $fatal(1, "Cannot START: scl=%b sda=%b peer_low=%b", scl,sda,peer_sda_low);
        ctl_sda_low = 1;
        #10; ctl_scl_low = 1;
        #5;
    endtask

    task automatic send_stop();
        ctl_sda_low = 1;
        #10; ctl_scl_low = 0;
        #10; ctl_sda_low = 0;
        #10;
        if ({scl,sda,peer_sda_low} !== 3'b110)
            $fatal(1, "Bus not idle after STOP: scl=%b sda=%b peer_low=%b", scl,sda,peer_sda_low);
    endtask

    // SDA setup is 10 ns before SCL rises. Check both the resolved bus
    // and the peer driver (a controller-driven zero could mask a stuck ACK).
    task automatic clock_bit(input bit drive_low, output logic level, output logic peer_low);
        logic setup_sda, setup_peer;
        ctl_sda_low = drive_low;
        #10;
        setup_sda = sda;
        setup_peer = peer_sda_low;
        ctl_scl_low = 0;
        #5;
        level = sda;
        peer_low = peer_sda_low;
        if ({level,peer_low} !== {setup_sda,setup_peer})
            $fatal(1, "SDA/peer not stable from setup to sample at %0t", $time);
        #5; ctl_scl_low = 1;
        #5;
    endtask

    task automatic write_byte(input logic [7:0] data, input bit expect_ack);
        integer i;
        logic level, peer_low;
        for (i=7; i>=0; i=i-1) begin
            clock_bit(!data[i],level,peer_low);
            if (peer_low !== 1'b0 || level !== data[i])
                $fatal(1, "write %02h bit %0d: sda=%b peer_low=%b", data,i,level,peer_low);
        end
        clock_bit(0,level,peer_low);
        if (peer_low !== expect_ack || level !== !expect_ack)
            $fatal(1, "write %02h ninth clock: expect_ack=%b sda=%b peer_low=%b",
                   data,expect_ack,level,peer_low);
        if (expect_ack) $display("  TX %02h -> peer ACK",data);
        else            $display("  TX %02h -> peer NACK",data);
    endtask

    task automatic read_byte(input logic [7:0] expected, input bit send_ack);
        integer i;
        logic [7:0] data;
        logic level, peer_low;
        for (i=7; i>=0; i=i-1) begin
            clock_bit(0,level,peer_low);
            data[i] = level;
        end
        if (data !== expected) $fatal(1, "read %02h, expected %02h",data,expected);
        clock_bit(send_ack,level,peer_low);
        if (peer_low !== 1'b0 || level !== !send_ack)
            $fatal(1, "read %02h ninth clock: ctl_ack=%b sda=%b peer_low=%b",
                   data,send_ack,level,peer_low);
        if (send_ack) $display("  RX %02h -> controller ACK",data);
        else          $display("  RX %02h -> controller NACK",data);
        if (!send_ack && peer_sda_low !== 1'b0) $fatal(1,"Peer did not release after NACK");
    endtask

    logic level, peer_low;
    integer i;
    initial begin
        $dumpfile("control.vcd");
        $dumpvars(0,control_tb);
        #20;
        $display("CASE 1: write 0x3c to 0x52, repeated START, two-byte read, STOP");
        send_start(); write_byte(8'ha4,1); write_byte(8'h3c,1);
        send_start(); write_byte(8'ha5,1); read_byte(8'hc3,1); read_byte(8'h69,0);
        send_stop();
        $display("PASS case 1");

        // NACK before the stream is exhausted: if the target advances to
        // 0x69 anyway, its zero bits show up on these released clocks.
        $display("CASE 2: early NACK, then eight extra clocks with controller SDA released");
        send_start(); write_byte(8'ha5,1); read_byte(8'hc3,0);
        for (i=0; i<8; i=i+1) begin
            clock_bit(0,level,peer_low);
            if ({level,peer_low} !== 2'b10)
                $fatal(1, "Post-NACK clock %0d: sda=%b peer_low=%b",i+1,level,peer_low);
        end
        send_stop();
        $display("PASS case 2: peer released on all eight clocks");

        $display("CASE 3: wrong address 0x53, ignored data looks like own address, fresh retry");
        send_start(); write_byte(8'ha6,0); write_byte(8'ha4,0); send_stop();
        send_start(); write_byte(8'ha4,1); send_stop();
        $display("PASS case 3");
        $display("PASS control_tb");
        $finish;
    end
endmodule

`default_nettype wire
