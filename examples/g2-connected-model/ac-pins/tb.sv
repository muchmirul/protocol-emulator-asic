`timescale 1ns/1ps
module tb;
    reg clk=0;
    always #25 clk=~clk;
    reg clear=0, run_start=0, cancel=0, running=0, action_accept=1, global_veto=0;
    reg [7:0] start_allow=0, start_od=0, start_value=0, start_oe=0;
    reg gpio_write=0, gpio_value=0, gpio_oe=0, profile_write=0, profile_active=0;
    reg [2:0] gpio_pin=0, profile_pin=0;
    reg [1:0] profile_mode=0, route_cmd=0;
    reg serial_drive=0, proposed_driven=0, driven=0;
    wire [7:0] gvalue,goe,drive_allow,open_drain,requested_value,requested_oe;
    wire [7:0] proposed_value,proposed_oe;
    wire [2:0] route_pin;
    wire [1:0] route_mode;
    wire route_active,raw_illegal,raw_policy,raw_fault,action_fire;
    wire [7:0] raw_reason;
    reg [7:0] peer_low=0;
    tri [7:0] pins;
    genvar j;
    generate for(j=0;j<8;j=j+1) begin: pin_resolve
        assign pins[j]=requested_oe[j] ? requested_value[j] : 1'bz;
        assign pins[j]=peer_low[j] ? 1'b0 : 1'bz;
        pullup(pins[j]);
    end endgenerate
    g2_ac_pins dut(.*);
    integer checks=0;
    string vcd;
    always @(posedge clk) begin
        if(clear || run_start) driven<=0;
        else if(serial_drive && action_fire) driven<=proposed_driven;
    end
    task check(input bit ok,input [511:0] label_text);
        begin
            checks=checks+1;
            if(!ok) $fatal(1,"check%0d %0s t=%0t",checks,label_text,$time);
        end
    endtask
    task edge_tick;
        begin @(posedge clk); #1; end
    endtask
    task commands_off;
        begin
            gpio_write=0;profile_write=0;route_cmd=0;serial_drive=0;
            cancel=0;global_veto=0;action_accept=1;
        end
    endtask
    initial begin
        if(!$value$plusargs("VCD=%s",vcd)) $fatal(1,"VCD required");
        $dumpfile(vcd);$dumpvars(0,tb);
        clear=1;edge_tick();
        check({gvalue,goe,drive_allow,open_drain,route_pin,route_mode,route_active}===38'b0,"fixtureclear38statebits");
        @(negedge clk);clear=0;
        check(requested_value===0 && requested_oe===0,"offRUNallzero");
        start_allow=8'h0b;start_od=8'h02;start_value=8'h0a;start_oe=8'h0b;run_start=1;
        #1;check(raw_reason===8'h15,"startODvaluehighrejectedhex15");
        edge_tick();check(drive_allow===0 && goe===0,"badstartatomicveto");
        @(negedge clk);start_value=8'h08;
        #1;check(!raw_fault,"validstartmetadata");edge_tick();
        check(drive_allow===8'h0b && open_drain===8'h02 && gvalue===8'h08 && goe===8'h0b,"startlatchedpolicyGPIO");
        check(requested_value===0 && requested_oe===0,"offRUNmaskafterstart");
        @(negedge clk);run_start=0;running=1;
        #1;check(requested_value===8'h08 && requested_oe===8'h0b,"initialactualGPIO");
        profile_write=1;profile_pin=0;profile_mode=1;profile_active=1;
        #1;check(!raw_fault && proposed_value===8'h08,"attachPPoldDriven0");edge_tick();
        check(route_active && route_pin===0 && route_mode===1,"PPprofileaccepted");
        @(negedge clk);commands_off();serial_drive=1;proposed_driven=1;action_accept=0;
        #1;check(proposed_value===8'h09 && requested_value===8'h08,"projectionnotactualbypass");
        edge_tick();check(driven===0 && requested_value===8'h08,"acceptfalsehold");
        @(negedge clk);action_accept=1;edge_tick();
        check(driven===1 && requested_value===8'h09 && pins[0]===1'b1,"PPcontinuousstoredDriven");
        @(negedge clk);commands_off();gpio_write=1;gpio_pin=0;gpio_value=0;gpio_oe=1;
        edge_tick();check(!route_active && requested_value===8'h08 && pins[0]===1'b0,"GPIOroutedlanedetach");
        @(negedge clk);commands_off();gpio_write=1;gpio_pin=1;gpio_value=0;gpio_oe=1;route_cmd=1;
        #1;check(!raw_fault,"distinctlaneGPIOplusattachlegal");edge_tick();
        check(route_active && requested_value===8'h09,"reattacholdDriven");
        @(negedge clk);gpio_pin=0;
        #1;check(raw_reason===8'h13,"sameRoutePinplusattachconflicthex13");edge_tick();
        check(route_active && requested_value===8'h09 && driven===1,"entryconflictwholelocalhold");
        @(negedge clk);route_cmd=2;edge_tick();
        check(!route_active && requested_value===8'h08,"GPIObothdetachharmless");
        @(negedge clk);commands_off();profile_write=1;profile_pin=1;profile_mode=1;profile_active=0;
        #1;check(raw_reason===8'h15,"inactivePPonODbadprofile");edge_tick();
        check(route_pin===0 && route_mode===1,"badprofileholds");
        @(negedge clk);profile_mode=3;
        #1;check(raw_reason===8'h13,"reservedprofilehex13");edge_tick();
        @(negedge clk);profile_mode=2;profile_active=1;peer_low=8'h02;
        #1;check(!raw_fault,"ODprofilelegal");edge_tick();
        check(route_active && requested_value===8'h08 && requested_oe===8'h09 && pins[1]===1'b0,"ODDriven1releasepeerlow");
        @(negedge clk);commands_off();serial_drive=1;proposed_driven=0;
        edge_tick();check(requested_value[1]===0 && requested_oe[1]===1 && pins[1]===0,"ODDriven0drivelow");
        @(negedge clk);proposed_driven=1;
        #1;check(proposed_oe[1]===0 && requested_oe[1]===1,"ODproposedreleasenotbypass");edge_tick();
        check(requested_oe[1]===0 && pins[1]===0,"ODreleaseneverwirehighpromise");
        @(negedge clk);commands_off();peer_low=0;
        #1;check(pins[1]===1,"ODreleaseexternalpullup");
        gpio_write=1;gpio_pin=1;gpio_value=1;gpio_oe=1;
        #1;check(raw_reason===8'h15,"ODliteraldrivenhighfault");edge_tick();
        check(route_active && requested_oe[1]===0,"badGPIOmustnotdetach");
        @(negedge clk);gpio_value=0;gpio_oe=0;global_veto=1;
        edge_tick();check(route_active && goe[1]===1,"globalvetoholdordinary");
        @(negedge clk);global_veto=0;cancel=1;
        edge_tick();check(route_active && goe[1]===1,"cancelholdordinary");
        @(negedge clk);commands_off();gpio_write=1;gpio_pin=4;gpio_value=0;gpio_oe=1;
        #1;check(raw_reason===8'h15,"forbiddenOEfault");edge_tick();check(goe===8'h0b,"forbiddenOEatomic");
        @(negedge clk);commands_off();profile_write=1;profile_pin=1;profile_mode=0;profile_active=0;
        edge_tick();check(!route_active && route_mode===0,"saveDisabledprofilelegal");
        @(negedge clk);commands_off();route_cmd=1;
        #1;check(raw_reason===8'h13,"attachdisabledfault");edge_tick();check(!route_active,"badsavedattachhold");
        @(negedge clk);commands_off();route_cmd=3;
        #1;check(raw_reason===8'h13,"reservedroutecmd");edge_tick();
        @(negedge clk);commands_off();running=0;
        #1;check(requested_value===0 && requested_oe===0,"terminaloutputmask");
        gpio_write=1;gpio_pin=0;gpio_value=0;gpio_oe=1;
        #1;check(raw_reason===8'h13,"rawactionoffRUNfault");edge_tick();
        @(negedge clk);commands_off();run_start=1;start_allow=1;start_od=2;start_value=0;start_oe=0;
        #1;check(raw_reason===8'h15,"startODsubsetfault");edge_tick();
        @(negedge clk);run_start=0;
        edge_tick();edge_tick();
        $display("PASS ac-pins unit checks=%0d scope=isolated-public-controls",checks);
        $finish;
    end
endmodule
