`timescale 1ns/1ps
module tb_ac_scalar_decode;
    reg [4:0] op;
    reg [19:0] arg;
    reg stamp;
    reg [5:0] next_row;
    reg [3:0] alt_row;
    reg [8:0] committed_bytes;
    reg [7:0] observed;
    reg flag;
    reg [4:0] loop0, loop1;
    reg [7:0] cmask, cvalue;
    reg [4:0] tx_consumed, tx_initialized, rx_count, rx_capacity;
    reg [3:0] nbit;
    reg collect;
    wire [3:0] illegal, bounds, timer_bypass, wait_op, end_op, fault_op, cond, src;
    wire [5:0] next_wire [0:3];
    wire [5:0] branch_wire [0:3];
    wire [5:0] successor [0:3];
    genvar g;
    generate for (g=0; g<4; g=g+1) begin: variants
        g2_ac_scalar_decode #(.C_SCALAR(g/2), .STORE_BYTES((g%2) ? 256 : 128)) dut (
            .op(op), .arg(arg), .stamp(stamp), .next_row(next_row), .alt_row(alt_row),
            .committed_bytes(committed_bytes), .observed(observed), .flag(flag),
            .loop0(loop0), .loop1(loop1), .cmask(cmask), .cvalue(cvalue),
            .tx_consumed(tx_consumed), .tx_initialized(tx_initialized),
            .rx_count(rx_count), .rx_capacity(rx_capacity), .nbit(nbit), .collect(collect),
            .static_illegal(illegal[g]), .static_bounds(bounds[g]),
            .is_timer_bypass(timer_bypass[g]), .is_wait(wait_op[g]),
            .is_end(end_op[g]), .is_programmed_fault(fault_op[g]),
            .condition_value(cond[g]), .shift_bit(src[g]),
            .next_row_wire(next_wire[g]), .branch_row(branch_wire[g]), .successor_row(successor[g])
        );
    end endgenerate

    integer checks=0, vectors=0;
    integer family_checks [0:9];
    integer family=0;
    integer i,j,k,m,b,c,s,inv,v,which,code,length,row,alt;
    integer record_size,store_size,target,end_address;
    reg expected, expected_c, val, e_illegal;
    reg [19:0] mask_a [0:31];
    reg [19:0] mask_c [0:31];
    reg [19:0] good_arg [0:31];
    reg [19:0] saved;
    reg [5:0] expected_row;
    string vcd_path;

    task check_bit(input logic actual, input logic wanted, input string label);
        begin
            checks=checks+1;
            family_checks[family]=family_checks[family]+1;
            if (actual !== wanted) begin
                $display("FAIL check=%0d family=%0d %s actual=%b wanted=%b op=%h arg=%h stamp=%b next=%0d alt=%0d len=%0d obs=%h flag=%b L0=%0d L1=%0d TX=%0d/%0d RX=%0d/%0d nbit=%0d collect=%b",
                    checks,family,label,actual,wanted,op,arg,stamp,next_row,alt_row,
                    committed_bytes,observed,flag,loop0,loop1,tx_consumed,
                    tx_initialized,rx_count,rx_capacity,nbit,collect);
                $fatal(1);
            end
        end
    endtask
    task check_row(input logic [5:0] actual, input logic [5:0] wanted, input string label);
        begin
            checks=checks+1;
            family_checks[family]=family_checks[family]+1;
            if (actual !== wanted) begin
                $display("FAIL check=%0d family=%0d %s actual=%0d wanted=%0d op=%h arg=%h next=%0d alt=%0d",checks,family,label,actual,wanted,op,arg,next_row,alt_row);
                $fatal(1);
            end
        end
    endtask
    task settle;
        begin #1; vectors=vectors+1; end
    endtask
    task check_illegal(input logic a, input logic cc);
        begin
            check_bit(illegal[0],a,"A128 illegal"); check_bit(illegal[1],a,"A256 illegal");
            check_bit(illegal[2],cc,"C128 illegal"); check_bit(illegal[3],cc,"C256 illegal");
        end
    endtask
    task check_condition(input logic e);
        begin
            for (v=0;v<4;v=v+1) check_bit(cond[v],e,"old condition");
        end
    endtask
    task check_source(input logic e);
        begin
            for (v=0;v<4;v=v+1) check_bit(src[v],e,"old source");
        end
    endtask
    task reset_inputs;
        begin
            op=0; arg=0; stamp=0; next_row=0; alt_row=0; committed_bytes=128;
            observed=0; flag=0; loop0=0; loop1=0; cmask=0; cvalue=0;
            tx_consumed=0; tx_initialized=0; rx_count=0; rx_capacity=0;
            nbit=0; collect=0;
        end
    endtask

    initial begin
        if (!$value$plusargs("vcd=%s",vcd_path)) vcd_path="scalar-decode.vcd";
        $dumpfile(vcd_path); $dumpvars(0,tb_ac_scalar_decode);
        for (i=0;i<10;i=i+1) family_checks[i]=0;
        // Independent transcription of the published bit allocations, not an encoder import.
        mask_a[0]=20'h00000; mask_a[1]=20'h0001f; mask_a[2]=20'h0003f;
        mask_a[3]=20'h001ff; mask_a[4]=20'h00000; mask_a[5]=20'h00001;
        mask_a[6]=20'h00001; mask_a[7]=20'h0001f; mask_a[8]=20'h00000;
        mask_a[9]=20'h00000; mask_a[10]=20'h0003f; mask_a[11]=20'h0ffff;
        mask_a[12]=20'h0003f; mask_a[13]=20'h0007f; mask_a[14]=20'h00fff;
        mask_a[15]=20'hfffff; mask_a[16]=20'hfffff; mask_a[17]=20'hfffff;
        mask_a[18]=20'hfffff; mask_a[19]=20'h00003; mask_a[20]=20'hfffff;
        mask_a[21]=20'h000ff; mask_a[22]=20'h000ff; mask_a[23]=20'hfffff;
        for (i=24;i<32;i=i+1) mask_a[i]=0;
        for (i=0;i<32;i=i+1) begin mask_c[i]=mask_a[i]; good_arg[i]=0; end
        mask_c[13]=20'h00001; mask_c[14]=20'h0003f;
        good_arg[12]=2; good_arg[19]=1; good_arg[21]=1;
        good_arg[22]=20'h00011; good_arg[23]=2;
        reset_inputs();

        // 0: all OP encodings, both STAMP values, every forbidden single-bit flip.
        family=0;
        for (i=0;i<32;i=i+1) begin
            op=i; arg=good_arg[i];
            for (s=0;s<2;s=s+1) begin
                stamp=s; settle();
                expected=(i>=24) || ((i>=15 && i<=19 || i==23) && s);
                check_illegal(expected,expected);
                for (v=0;v<4;v=v+1) begin
                    check_bit(timer_bypass[v],i>=15 && i<=19,"exact timer class");
                    check_bit(wait_op[v],i==20,"WAIT class");
                    check_bit(end_op[v],i==21,"END class");
                    check_bit(fault_op[v],i==22,"FAULT class");
                end
            end
            stamp=0;
            for (b=0;b<20;b=b+1) begin
                if (!mask_a[i][b] || !mask_c[i][b]) begin
                    arg=good_arg[i] ^ (20'b1 << b); settle();
                    check_illegal((i>=24) || !mask_a[i][b],(i>=24) || !mask_c[i][b]);
                end
            end
        end

        // 1: finite extra encoding spaces, including zero timers and exact reason bytes.
        family=1; reset_inputs();
        op=2;
        for (i=0;i<64;i=i+1) begin
            arg=i; settle();
            expected=((i/8)%4==3) || ((i/32==1) && ((i/8)%4==0));
            check_illegal(expected,expected);
        end
        op=12;
        for (i=0;i<64;i=i+1) begin
            arg=i; settle(); expected=(i/2==0 || i/2>16); check_illegal(expected,expected);
        end
        op=19;
        for (i=0;i<4;i=i+1) begin arg=i; settle(); check_illegal(i==0,i==0); end
        for (code=21;code<=22;code=code+1) begin
            op=code;
            for (i=0;i<256;i=i+1) begin
                arg=i; settle();
                if (code==21) expected=(i!=1 && i!=2);
                else expected=(i!=17 && i!=18 && i!=19 && i!=24);
                check_illegal(expected,expected);
            end
        end
        for (code=15;code<=18;code=code+1) begin
            op=code;
            arg=0; settle(); check_illegal(0,0);
            arg=20'hfffff; settle(); check_illegal(0,0);
        end
        op=23;
        arg=0; settle(); check_illegal(1,1);
        arg=1; settle(); check_illegal(1,1);
        arg=2; settle(); check_illegal(0,0);
        arg=3; settle(); check_illegal(0,0);
        arg=20'hffffe; settle(); check_illegal(0,0);
        arg=20'hfffff; settle(); check_illegal(0,0);
        // Exhaust the mask/value immediate relation. Per-bit implication is the independent oracle.
        op=11;
        for (i=0;i<256;i=i+1) begin
            for (j=0;j<256;j=j+1) begin
                arg=i+256*j; expected=0;
                for (b=0;b<8;b=b+1) if (((j>>b)&1) && !((i>>b)&1)) expected=1;
                settle(); check_illegal(expected,expected);
            end
        end

        // 2: OP x all 64 raw NEXT x all 16 ALT, at full 256B extent.
        // Both C raw upper bits are checked, and ALT is checked even for terminal/nonbranch OPs.
        family=2; reset_inputs();
        for (length=128;length<=256;length=length+128) begin
        committed_bytes=length;
        for (code=0;code<32;code=code+1) begin
            op=code; arg=good_arg[code];
            for (row=0;row<64;row=row+1) begin
                next_row=row;
                for (alt=0;alt<16;alt=alt+1) begin
                    alt_row=alt; settle();
                    check_illegal(code>=24,(code>=24)||(row>=16));
                    check_bit(bounds[0],(length>128)||(row>=32),"A128 capacity and NEXT");
                    check_bit(bounds[1],(row+1)*4>length,"A256 NEXT extent");
                    check_bit(bounds[2],(length>128)||((row+1)*16>length)||((alt+1)*16>length),"C128 all explicit targets");
                    check_bit(bounds[3],((row+1)*16>length)||((alt+1)*16>length),"C256 widened NEXT and ALT");
                    for (v=0;v<4;v=v+1) check_row(next_wire[v],row,"raw NEXT is not truncated");
                end
            end
        end
        end
        // The shared 256B length is intentionally invalid for 128B variants.
        // Repeat target-bound checks at every possible nine-bit length and raw NEXT.
        family=3; reset_inputs();
        for (length=0;length<512;length=length+1) begin
            committed_bytes=length;
            for (row=0;row<64;row=row+1) begin
                next_row=row; settle();
                for (v=0;v<4;v=v+1) begin
                    record_size=(v<2)?4:16; store_size=(v%2)?256:128;
                    expected=(length==0)||(length>store_size)||((length%record_size)!=0)
                        || ((row+1)*record_size>length);
                    check_bit(bounds[v],expected,"all lengths x NEXT");
                end
            end
        end
        next_row=0;
        for (length=0;length<512;length=length+1) begin
            committed_bytes=length;
            for (alt=0;alt<16;alt=alt+1) begin
                alt_row=alt; settle();
                for (v=2;v<4;v=v+1) begin
                    store_size=(v%2)?256:128;
                    expected=(length==0)||(length>store_size)||((length%16)!=0)
                        || ((alt+1)*16>length);
                    check_bit(bounds[v],expected,"all lengths x C ALT");
                end
            end
        end
        // A branch and LOOP targets include all rows, even condition-false / loop-one.
        for (code=13;code<=14;code=code+1) begin
            op=code; loop0=1;
            for (length=0;length<512;length=length+1) begin
                committed_bytes=length;
                for (row=0;row<64;row=row+1) begin
                    arg=(code==13)?row*2:row*64; settle();
                    for (v=0;v<2;v=v+1) begin
                        store_size=(v%2)?256:128;
                        expected=(length==0)||(length>store_size)||((length%4)!=0)
                            || ((row+1)*4>length);
                        check_bit(bounds[v],expected,"A untaken target full record");
                    end
                    check_bit(illegal[2],row!=0,"C embedded target must zero");
                    check_bit(illegal[3],row!=0,"C embedded target must zero 256");
                end
            end
        end

        // 4: every binary observation/flag, all direct conditions/sources, both inversion values.
        family=4; reset_inputs();
        for (i=0;i<256;i=i+1) begin
            observed=i;
            for (j=0;j<2;j=j+1) begin
                flag=j;
                for (c=0;c<=10;c=c+1) begin
                    if (c==0) val=0; else if (c==1) val=1;
                    else if (c==10) val=j; else val=(i>>(c-2))&1;
                    op=7;
                    for (which=0;which<2;which=which+1) begin
                        arg=c+16*which; settle(); check_source(val); check_illegal(0,0);
                    end
                    for (code=0;code<3;code=code+1) begin
                        case (code) 0: op=10; 1: op=14; 2: op=20; endcase
                        for (inv=0;inv<2;inv=inv+1) begin
                            arg=c+32*inv; settle(); check_condition(val^inv); check_illegal(0,0);
                        end
                    end
                end
            end
        end
        // All reserved essential selectors reject and yield unknown selected value.
        op=7;
        for (i=11;i<16;i=i+1) begin arg=i; settle(); check_illegal(1,1); check_source(1'bx); end
        for (code=0;code<3;code=code+1) begin
            case (code) 0: op=10; 1: op=14; 2: op=20; endcase
            for (c=19;c<32;c=c+1) begin
                for (inv=0;inv<2;inv=inv+1) begin
                    arg=c+32*inv; settle(); check_illegal(1,1); check_condition(1'bx);
                end
            end
        end

        // 5: old counter/mask condition sources, irrelevant booleans and encoded inversion scope.
        family=5; reset_inputs();
        for (code=0;code<3;code=code+1) begin
        case (code) 0: op=10; 1: op=14; 2: op=20; endcase
        for (i=0;i<32;i=i+1) begin
            for (j=0;j<32;j=j+1) begin
                loop0=i; loop1=j;
                for (inv=0;inv<2;inv=inv+1) begin
                    arg=11+32*inv; settle(); check_condition((i==0)^inv);
                    arg=12+32*inv; settle(); check_condition((j==0)^inv);
                    arg=16+32*inv; settle(); check_condition((i==1)^inv);
                    arg=17+32*inv; settle(); check_condition((j==1)^inv);
                end
            end
        end
        for (i=0;i<32;i=i+1) begin
            for (j=0;j<32;j=j+1) begin
                tx_consumed=i; tx_initialized=j; rx_count=j; rx_capacity=i;
                for (inv=0;inv<2;inv=inv+1) begin
                    arg=13+32*inv; settle(); check_condition((i<j)^inv);
                    arg=14+32*inv; settle(); check_condition((j<i)^inv);
                end
            end
        end
        for (i=0;i<16;i=i+1) begin
            nbit=i;
            for (j=0;j<2;j=j+1) begin
                collect=j;
                for (inv=0;inv<2;inv=inv+1) begin
                    arg=18+32*inv; settle(); check_condition(((i==8)&&j)^inv);
                end
            end
        end
        // Exhaust observed byte against masks for exact matching and a one-bit mismatch.
        for (i=0;i<256;i=i+1) begin
            observed=i;
            for (j=0;j<256;j=j+1) begin
                cmask=j; cvalue=i&j; arg=15; settle(); check_condition(1);
                arg=47; settle(); check_condition(0);
                cvalue=(i&j)^8'h01; arg=15; settle(); check_condition(0);
            end
        end
        end
        // Vary unrelated single-bit controls; none may gate true/false conditions or sources.
        reset_inputs(); loop0=1; loop1=2; cmask=8'hff; cvalue=8'h55;
        for (i=0;i<32;i=i+1) begin
            stamp=i[0]; flag=i[1]; collect=i[2]; observed={8{i[3]}};
            next_row=i[4]; alt_row=15;
            op=10; arg=0; settle(); check_condition(0);
            op=10; arg=1; settle(); check_condition(1);
            op=7; arg=0; settle(); check_source(0);
            op=7; arg=1; settle(); check_source(1);
        end
        // ARG[5] is an invert control only on CMP, BRANCH, WAIT.
        for (code=0;code<32;code=code+1) begin
            op=code; arg=33; settle();
            check_condition(!(code==10 || code==14 || code==20));
        end

        // 6: successor wiring uses only old condition or old selected loop; it is not acceptance.
        family=6; reset_inputs(); next_row=7; alt_row=3;
        op=14;
        for (i=0;i<64;i=i+1) begin
            for (j=0;j<2;j=j+1) begin
                for (inv=0;inv<2;inv=inv+1) begin
                    flag=j; arg=i*64+10+32*inv; settle();
                    for (v=0;v<4;v=v+1) begin
                        target=(v<2)?i:3;
                        check_row(branch_wire[v],target,"branch target wire");
                        check_row(successor[v],(j^inv)?target:7,"BRANCH old condition successor");
                    end
                end
            end
        end
        op=13;
        for (i=0;i<64;i=i+1) begin
            for (which=0;which<2;which=which+1) begin
                arg=i*2+which;
                for (j=0;j<32;j=j+1) begin
                    loop0=which ? 31 : j; loop1=which ? j : 31; settle();
                    for (v=0;v<4;v=v+1) begin
                        target=(v<2)?i:3;
                        check_row(branch_wire[v],target,"LOOP target wire");
                        check_row(successor[v],(j>1)?target:7,"LOOP old selected count successor");
                    end
                end
            end
        end
        // A ignores ALT for all outputs, including bounds. C uses all 16 literal ALT values.
        reset_inputs(); op=13; loop0=2; next_row=7;
        for (i=0;i<16;i=i+1) begin
            alt_row=i; settle();
            check_row(branch_wire[0],0,"A ALT ignored");
            check_row(branch_wire[1],0,"A ALT ignored256");
            check_row(successor[2],i,"C ALT successor");
            check_row(successor[3],i,"C ALT successor256");
            check_bit(bounds[2],i>=8,"C128 ALT checked despite NEXT fit");
        end

        // Independent static flags: neither hides the other or chooses a fault reason.
        family=8; reset_inputs();
        op=0; arg=0; next_row=0; settle(); check_illegal(0,0);
        for (v=0;v<4;v=v+1) check_bit(bounds[v],0,"both flags clear");
        arg=20'h80000; settle(); check_illegal(1,1);
        for (v=0;v<4;v=v+1) check_bit(bounds[v],0,"encoding alone");
        arg=0; committed_bytes=0; settle(); check_illegal(0,0);
        for (v=0;v<4;v=v+1) check_bit(bounds[v],1,"bounds alone");
        arg=20'h80000; settle(); check_illegal(1,1);
        for (v=0;v<4;v=v+1) check_bit(bounds[v],1,"both flags present");

        // 7: native X/Z retention diagnostics. These do not extend the binary proof scope.
        family=7; reset_inputs();
        op=7; arg=2; observed[0]=1'bz; settle(); check_source(1'bz);
        op=10; arg=2; settle(); check_condition(1'bx);
        op=7; arg=10; flag=1'bx; settle(); check_source(1'bx);
        op=10; arg=10; settle(); check_condition(1'bx);
        arg=5'bxxxxx; settle(); check_condition(1'bx);
        op=7; arg=20'hxxxxx; settle(); check_source(1'bx);
        reset_inputs(); op=0; arg[19]=1'bx; settle();
        check_illegal(1'bx,1'bx);
        reset_inputs(); next_row[0]=1'bx; settle();
        for (v=0;v<4;v=v+1) check_bit(bounds[v],1'bx,"unknown target bounds not coerced");

        for (i=0;i<10;i=i+1) $display("FAMILY %0d checks=%0d",i,family_checks[i]);
        $display("PASS vectors=%0d assertion_checkpoints=%0d variants=4",vectors,checks);
        $finish;
    end
endmodule
