`timescale 1ns/1ps
// Independent requirements/stimulus from CONTRACT.md; no model-source inputs.
module tb;
  parameter integer CASE = 0;
  parameter integer EXPECT_EARLY = 0;

  reg clk = 0;
  always #25 clk = ~clk;
  reg reset = 0, stop = 0, start = 0, cfg_we = 0;
  reg [3:0] row_count = 0;
  reg [2:0] cfg_addr = 0, cfg_action = 0;
  reg [7:0] cfg_due = 0, cfg_operand = 0;
  wire running, done, fault, issue_valid, pin_oe, effect_valid;
  wire p0_valid, p1_valid, response_valid;
  wire [3:0] fault_code;
  wire [7:0] tick, row_due, row_operand, pin_value, response_data, dst, loaded;
  wire [2:0] pc, state, row_action, issue_action;
  wire [1:0] mem_phase, pending_addr;

  control_model dut (
    .clk(clk), .reset(reset), .stop(stop), .start(start), .row_count(row_count),
    .cfg_we(cfg_we), .cfg_addr(cfg_addr), .cfg_due(cfg_due),
    .cfg_action(cfg_action), .cfg_operand(cfg_operand),
    .running(running), .done(done), .fault(fault), .fault_code(fault_code),
    .tick(tick), .pc(pc), .state(state), .row_due(row_due),
    .row_action(row_action), .row_operand(row_operand),
    .issue_valid(issue_valid), .issue_action(issue_action),
    .pin_value(pin_value), .pin_oe(pin_oe), .effect_valid(effect_valid),
    .p0_valid(p0_valid), .p1_valid(p1_valid), .mem_phase(mem_phase),
    .pending_addr(pending_addr), .response_data(response_data), .dst(dst),
    .response_valid(response_valid), .loaded(loaded)
  );

  integer edge_no = 0;
  integer review_step = -1;
  integer i, j, expected_pc, expected_state, expected_mem, expected_action;
  integer expected_due, expected_operand, expected_pin, expected_dst;
  reg expected_issue, expected_effect;
  reg [7:0] saved_loaded;

  task check;
    input condition;
    input [8*120-1:0] message;
    begin
      if (condition !== 1'b1)
        $fatal(1, "CASE=%0d post-start-edge=%0d: %0s (tick=%0d state=%0d pc=%0d fault=%0d/%0d)",
               CASE, edge_no, message, tick, state, pc, fault, fault_code);
    end
  endtask

  task step;
    begin
      @(posedge clk); #1;
      edge_no = edge_no + 1;
    end
  endtask

  task clear_inputs;
    begin
      reset = 0; stop = 0; start = 0; cfg_we = 0;
      row_count = 0; cfg_addr = 0; cfg_due = 0; cfg_action = 0; cfg_operand = 0;
    end
  endtask

  task initialize;
    begin
      @(negedge clk); clear_inputs; reset = 1;
      review_step = -1;
      step;
      check({running,done,fault,pin_oe,issue_valid,effect_valid,p0_valid,p1_valid,response_valid} === 9'b0,
            "reset clears status/valid/output enables");
      check({fault_code,tick,pc,state,row_due,row_action,row_operand,pin_value,mem_phase,
             pending_addr,response_data,dst,loaded} === 73'b0,
            "reset clears execution, bitmap and stored observations");
      @(negedge clk); reset = 0;
      edge_no = 0;
    end
  endtask

  task load_row;
    input [2:0] address;
    input [7:0] due;
    input [2:0] action;
    input [7:0] operand;
    reg [7:0] expected_loaded;
    begin
      @(negedge clk);
      expected_loaded = loaded | (8'b1 << address);
      cfg_we = 1; cfg_addr = address; cfg_due = due;
      cfg_action = action; cfg_operand = operand;
      step;
      check(loaded === expected_loaded, "load sets exactly its bitmap bit");
      check(state === 0 && !running && !done && !fault && tick === 0,
            "loading is idle, not program execution");
      @(negedge clk); cfg_we = 0;
    end
  endtask

  task launch;
    input [3:0] count;
    begin
      @(negedge clk); row_count = count; start = 1;
      step; edge_no = 0; review_step = 0;
      @(negedge clk); start = 0;
    end
  endtask

  task check_started;
    begin
      check(running === 1 && done === 0 && fault === 0 && state === 1,
            "start enters FETCH without dispatch");
      check(tick === 0 && pc === 0 && issue_valid === 0 && effect_valid === 0,
            "origin has no free fetch or issue");
    end
  endtask

  task expect_fault;
    input [3:0] code;
    input [7:0] retained_tick;
    input [2:0] retained_pc;
    begin
      check(fault === 1 && fault_code === code && state === 5 && !running && !done,
            "expected exact fault and stopped FAULT state");
      check(tick === retained_tick && pc === retained_pc, "fault preserves pre-edge tick/pc");
      check(pin_oe === 0 && pin_value === 0 && p0_valid === 0 && p1_valid === 0 &&
            mem_phase === 0 && response_valid === 0 && issue_valid === 0 && effect_valid === 0 &&
            dst === 0 && response_data === 0 && pending_addr === 0,
            "fault releases output and clears transaction/effects/data");
    end
  endtask

  task check_cancelled;
    input [7:0] expected_loaded;
    begin
      check(state === 0 && !running && !done && !fault && fault_code === 0,
            "cancel enters clean IDLE");
      check(tick === 0 && pc === 0 && row_due === 0 && row_action === 0 && row_operand === 0,
            "cancel clears execution and holding row");
      check(pin_value === 0 && !pin_oe && !p0_valid && !p1_valid && !effect_valid &&
            !issue_valid && mem_phase === 0 && !response_valid &&
            dst === 0 && response_data === 0 && pending_addr === 0,
            "cancel prevents same-edge effect and clears transaction/data");
      check(loaded === expected_loaded, "cancel has specified loaded-row retention");
    end
  endtask

  initial begin
    $dumpfile("trace.vcd");
    $dumpvars(0,tb);
  end

  initial begin
    initialize;
    case (CASE)
      0: begin
        load_row(0,2,1,8'hA5); load_row(1,5,2,2); load_row(2,9,3,0);
        load_row(3,12,4,0); load_row(4,16,1,8'h3C);
        launch(5); check_started;
        // Changing the raw count cannot change the count latched by start.
        row_count = 1;
        for (i = 1; i <= 19; i = i + 1) begin
          step;
          expected_issue = (i==2 || i==5 || i==9 || i==12 || i==16);
          expected_effect = (i==4 || i==14 || i==18);
          expected_action = (i==5) ? 2 : (i==9) ? 3 : (i==12) ? 4 : 1;
          expected_pc = (i<2) ? 0 : (i<5) ? 1 : (i<9) ? 2 : (i<12) ? 3 : 4;
          expected_state = (i==19) ? 4 : (i>=16) ? 3 :
                           (i==2 || i==5 || i==9 || i==12) ? 1 : 2;
          expected_mem = (i==5) ? 1 : (i==6) ? 2 : (i==7 || i==8) ? 3 : 0;
          expected_due = (i<3) ? 2 : (i<6) ? 5 : (i<10) ? 9 : (i<13) ? 12 : 16;
          expected_operand = (i<3) ? 8'hA5 : (i<6) ? 2 : (i<13) ? 0 : 8'h3C;
          expected_pin = (i<4) ? 0 : (i<18) ? 8'hA5 : 8'h3C;
          expected_dst = (i<9) ? 0 : 8'hA5;
          check(tick === i[7:0] && pc === expected_pc[2:0] && state === expected_state[2:0],
                "exact tick, FETCH/HOLD/DRAIN/DONE and PC trace");
          check(running === (i<19) && done === (i==19) && !fault && fault_code === 0,
                "completion only after final effect drains");
          check(issue_valid === expected_issue && effect_valid === expected_effect,
                "exact issue/effect edge sets, including repeated A5 effect at14");
          if (expected_issue) check(issue_action === expected_action[2:0], "issued action matches loaded row");
          check(p0_valid === (i==2 || i==12 || i==16) && p1_valid === (i==3 || i==13 || i==17),
                "two output stages account for all effect latency");
          check(row_due === expected_due[7:0] && row_operand === expected_operand[7:0],
                "holding row changes only on stated FETCH edges");
          check(row_action === ((i<3) ? 3'd1 : (i<6) ? 3'd2 : (i<10) ? 3'd3 : (i<13) ? 3'd4 : 3'd1),
                "fetched action remains held until next FETCH");
          check(mem_phase === expected_mem[1:0] && response_valid === (i==7 || i==8),
                "request/waits/held-response/TAKE trace");
          check(pending_addr === ((i<5) ? 2'd0 : 2'd2) &&
                response_data === ((i<7) ? 8'h00 : 8'hA5) && dst === expected_dst[7:0],
                "memory old-state read and held response data");
          check(pin_value === expected_pin[7:0] && pin_oe === (i>=4), "independent exact output deadlines");
          check(loaded === 8'h1F, "execution never changes loaded bitmap");
          if (EXPECT_EARLY && i==3)
            check(pin_value === 8'hA5 && pin_oe === 1, "INTENTIONAL required A5 atedge3 contradicts 2-cycle output path");
          review_step = i;
        end
        repeat (2) begin
          step;
          check(done === 1 && !running && state === 4 && tick === 19 && pc === 4 &&
                pin_value === 8'h3C && pin_oe === 1 && !issue_valid && !effect_valid,
                "DONE holds output/tick and emits no extra pulses");
        end
      end
      1: begin
        // READ2 -> WAIT2@3 -> response would appear after4, not before4.
        load_row(0,2,2,2); load_row(1,4,3,0); launch(2); check_started;
        repeat (3) step;
        check(mem_phase === 2 && !response_valid && dst === 0, "edge3 has no consumable response");
        step; expect_fault(6,3,1);
        repeat (2) begin step; expect_fault(6,3,1); end
      end
      2: begin
        // One invalid action and one invalid operand for each constrained action.
        for (j=0; j<5; j=j+1) begin
          initialize;
          case(j)
            0: load_row(0,2,7,0);
            1: load_row(0,2,0,1);
            2: load_row(0,2,2,4);
            3: load_row(0,2,3,1);
            4: load_row(0,2,4,1);
          endcase
          launch(1); check_started; step; expect_fault(4,0,0);
        end
      end
      3: begin
        // Loading another row cannot make row0 valid; stale rows are not valid after reset.
        load_row(7,2,0,0); launch(1); check_started;
        step; expect_fault(3,0,0); check(loaded === 8'h80, "unloaded fault preserves bitmap");
      end
      4: begin
        // Second due3 collides with required FETCH@3; it must not be moved to4.
        load_row(0,2,0,0); load_row(1,3,1,8'hA5); launch(2); check_started;
        step; step; check(issue_valid && issue_action === 0 && pc === 1, "NOP dispatch costs an issue slot");
        step; expect_fault(5,2,1);
        check(row_due === 2 && row_action === 0, "missed FETCH preserves previous holding row");
        repeat(3) begin step; expect_fault(5,2,1); end
      end
      5: begin
        // OUT_DST before TAKE must use stored dst=0, not a ready response=A5.
        load_row(0,2,2,2); load_row(1,6,4,0); load_row(2,9,3,0); load_row(3,12,4,0);
        launch(4); check_started;
        for(i=1;i<=15;i=i+1) begin
          step; check(!fault, "old-state program remains legal");
          if(i>=4 && i<=8) check(response_valid && response_data === 8'hA5 && dst === 0,
                                    "ready A5 response does not change dst without TAKE");
          if(i==8) check(effect_valid && pin_oe && pin_value === 0, "OUT_DST uses old dst, no response bypass");
          if(i==9) check(dst === 8'hA5 && !response_valid, "TAKE commits retained response");
          if(i==14) check(effect_valid && pin_oe && pin_value === 8'hA5, "later OUT_DST sees committed dst");
        end
        check(done && state === 4, "old-state program drains at15");
      end
      6: begin
        load_row(0,2,1,8'hA5); launch(1); check_started;
        repeat(3) step; check(p1_valid && !pin_oe, "pending effect is due at4");
        @(negedge clk); stop=1; cfg_we=1; start=1;
        step; check_cancelled(8'h01);
        @(negedge clk); stop=0; cfg_we=0; start=0;
        repeat(2) begin step; check_cancelled(8'h01); end
        // STOP preserves both validity and the loaded row data.
        launch(1); check_started;
        repeat(4) step;
        check(effect_valid && pin_value === 8'hA5 && pin_oe, "restart uses retained loaded table");
        step; check(done && !fault, "restarted table completes");
      end
      7: begin
        load_row(0,2,1,8'hA5); launch(1); check_started;
        repeat(3) step;
        @(negedge clk); reset=1; stop=1; cfg_we=1; start=1;
        step; check_cancelled(8'h00);
        @(negedge clk); clear_inputs;
        repeat(2) begin step; check_cancelled(8'h00); end
        launch(1); step; expect_fault(3,0,0);
      end
      8: begin
        launch(0); expect_fault(2,0,0);
        initialize; launch(9); expect_fault(2,0,0);
      end
      9: begin
        // Unconsumed memory response blocks DRAIN; tick must never wrap.
        load_row(0,2,2,2); launch(1); check_started;
        for(i=1;i<=255;i=i+1) begin
          step;
          check(tick === i[7:0] && !fault && !done && running, "finite drain ticks remain active through255");
          if(i>=4) check(state === 3 && mem_phase === 3 && response_valid &&
                         response_data === 8'hA5 && dst === 0,
                         "unconsumed response holds and prevents premature done");
        end
        step; expect_fault(7,255,0);
        repeat(2) begin step; expect_fault(7,255,0); end
      end
      10: begin
        // External controls are not live patches or implicit restarts.
        @(negedge clk); cfg_we=1; start=1; row_count=1;
        step; expect_fault(1,0,0); check(loaded === 0, "load+start does not load a row");
        initialize; load_row(0,5,0,0); launch(1); step;
        @(negedge clk); cfg_we=1; cfg_addr=7;
        step; expect_fault(1,1,0); check(loaded === 1, "active config write cannot patch bitmap");
        initialize; load_row(0,2,0,0); launch(1); repeat(3) step;
        check(done && tick === 3, "NOP-only program completes at3");
        @(negedge clk); start=1;
        step; expect_fault(1,3,0);
      end
      11: begin
        load_row(0,2,2,2); load_row(1,4,2,3); launch(2); check_started;
        repeat(3) step;
        check(mem_phase === 2 && pending_addr === 2, "first request occupies slot atedge3");
        step; expect_fault(6,3,1);
      end
      12: begin
        load_row(0,2,7,0); launch(1); step; expect_fault(4,0,0);
        @(negedge clk); stop=1; cfg_we=1; start=1;
        step; expect_fault(4,0,0); check(loaded === 1, "STOP while faulted retains fault and loaded bitmap");
        @(negedge clk); stop=0;
        step; expect_fault(4,0,0); // sticky fault beats illegal external controls
        @(negedge clk); reset=1; stop=1;
        step; check_cancelled(0); // reset is the only sticky-fault clear
      end
      13: begin
        // Boundary includes enough room for output pipeline AND completion.
        for(j=252;j<=253;j=j+1) begin
          initialize; load_row(0,j[7:0],1,8'hA5); launch(1); check_started;
          for(i=1;i<=255;i=i+1) begin
            step;
            check(!fault && tick === i[7:0], "boundary program advances without wrap");
            check(issue_valid === (i==j), "boundary issue stays at requested due");
            check(effect_valid === (i==j+2), "boundary effect has exact two-cycle latency");
            check(done === (j==252 && i==255), "completion requires post-effect drain edge");
          end
          step;
          if(j==252) check(done && !fault && tick === 255 && pin_oe && pin_value === 8'hA5,
                           "completed program does not overflow later");
          else expect_fault(7,255,0);
        end
      end
      14: begin
        load_row(0,2,1,8'hA5); load_row(1,4,1,8'h3C); launch(2); check_started;
        for(i=1;i<=7;i=i+1) begin
          step;
          check(!fault, "minimum FETCH/HOLD issue spacing is legal");
          check(issue_valid === (i==2 || i==4), "exact minimum two-edge issue separation");
          check(effect_valid === (i==4 || i==6), "two outputs retain separate effect edges");
          if(i==4) check(pin_value === 8'hA5 && pin_oe && p0_valid,
                         "old pipeline effect and new issue coexist without bypass");
          if(i==6) check(pin_value === 8'h3C && pin_oe, "second effect not coalesced or reordered");
        end
        check(done && state === 4, "back-to-back legal rows drain at7");
      end
      default: $fatal(1,"unknown CASE=%0d",CASE);
    endcase
    $display("PASS CASE=%0d EXPECT_EARLY=%0d", CASE, EXPECT_EARLY);
    $finish;
  end


  initial begin
    #100000;
    $fatal(1,"testbench watchdog: clock/stimulus did not finish CASE=%0d",CASE);
  end
endmodule
