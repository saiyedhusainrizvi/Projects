`timescale 1ns/1ps

module testbench;

    logic       clk;
    logic       reset;

    logic [3:0] hall_up;
    logic [3:0] hall_down;
    logic [3:0] car_call;

    logic       emergency_stop;
    logic       fire;
    logic       overload;
    logic       obstruction;

    logic [1:0] current_floor;// Code your testbench here
//
    logic       door_open;
    logic       moving_up;
    logic       moving_down;
    logic       fire_mode;
    logic       emergency_stopped;
    logic [3:0] pending_requests;

    elevator dut (
        .clk(clk),
        .reset(reset),
        .hall_up(hall_up),
        .hall_down(hall_down),
        .car_call(car_call),
        .emergency_stop(emergency_stop),
        .fire(fire),
        .overload(overload),
        .obstruction(obstruction),
        .current_floor(current_floor),
        .door_open(door_open),
        .moving_up(moving_up),
        .moving_down(moving_down),
        .fire_mode(fire_mode),
        .emergency_stopped(emergency_stopped),
        .pending_requests(pending_requests)
    );

    // 10 ns clock period (100 MHz)
    always #5 clk = ~clk;

    // Cycle-by-cycle status log
    always @(posedge clk) begin
        $display(
            "t=%0t | floor=%0d | state=%0d | requests=%b | door=%b | up=%b | down=%b | fire=%b | stop=%b | overload=%b | obstruction=%b",
            $time,
            current_floor + 2'd1,
            dut.state,
            pending_requests,
            door_open,
            moving_up,
            moving_down,
            fire_mode,
            emergency_stopped,
            overload,
            obstruction
        );
    end

    task automatic wait_cycles(input integer n);
        integer i;
        begin
            for (i = 0; i < n; i = i + 1)
                @(posedge clk);
        end
    endtask

    task automatic pulse_car_call(input integer floor_idx);
        begin
            car_call[floor_idx] = 1'b1;
            @(posedge clk);
            car_call[floor_idx] = 1'b0;
        end
    endtask

    task automatic pulse_hall_down(input integer floor_idx);
        begin
            hall_down[floor_idx] = 1'b1;
            @(posedge clk);
            hall_down[floor_idx] = 1'b0;
        end
    endtask

    logic [1:0] floor_before_hold;

    initial begin
        $dumpfile("elevator.vcd");
        $dumpvars(0, testbench);

        clk            = 1'b0;
        reset          = 1'b1;
        hall_up        = 4'b0000;
        hall_down      = 4'b0000;
        car_call       = 4'b0000;
        emergency_stop = 1'b0;
        fire           = 1'b0;
        overload       = 1'b0;
        obstruction    = 1'b0;

        // --------------------------------------------------------
        // RESET CHECK
        // --------------------------------------------------------
        wait_cycles(2);
        assert (current_floor == 2'd0 && dut.state == 4'd0 &&
                !door_open && pending_requests == 4'b0000)
            else $fatal(1, "Reset failed at t=%0t", $time);

        reset = 1'b0;
        @(posedge clk);

        // ========================================================
        // TEST 1: Car Call Floor 3 (index 2)
        // ========================================================
        $display("\n========== TEST 1: CAR CALL FLOOR 3 ==========\n");
        pulse_car_call(2);

        wait (current_floor == 2'd2 && door_open === 1'b1);
        assert (pending_requests[2] === 1'b0)
            else $error("Test 1 failed: Floor 3 request not cleared on arrival");

        wait_cycles(10);
        assert (current_floor == 2'd2 && !door_open && dut.state == 4'd0)
            else $error("Test 1 failed: Expected IDLE at Floor 3 with door closed");

        // ========================================================
        // TEST 2: Hall Call Floor 1 (index 0)
        // ========================================================
        $display("\n========== TEST 2: HALL CALL FLOOR 1 ==========\n");
        pulse_hall_down(0);

        wait (current_floor == 2'd0 && door_open === 1'b1);
        assert (pending_requests[0] === 1'b0)
            else $error("Test 2 failed: Floor 1 request not cleared on arrival");

        wait_cycles(10);
        assert (current_floor == 2'd0 && !door_open && dut.state == 4'd0)
            else $error("Test 2 failed: Expected IDLE at Floor 1 with door closed");

        // ========================================================
        // TEST 3: Emergency Stop while moving
        // ========================================================
        $display("\n========== TEST 3: EMERGENCY STOP ==========\n");
        pulse_car_call(3); // Request Floor 4
        wait_cycles(2);

        emergency_stop = 1'b1;
        wait_cycles(2);
        assert (emergency_stopped === 1'b1 && !moving_up && !moving_down)
            else $error("Test 3 failed: Elevator did not halt in EMERGENCY_STOP");

        emergency_stop = 1'b0;
        wait (current_floor == 2'd3 && door_open === 1'b1);
        wait_cycles(10);

        // ========================================================
        // TEST 4: Fire Mode (recalls to Floor 1 & clears requests)
        // ========================================================
        $display("\n========== TEST 4: FIRE MODE ==========\n");
        pulse_car_call(3); // Queue Floor 4 before fire
        wait_cycles(2);

        fire = 1'b1;
        wait_cycles(1);
        assert (fire_mode === 1'b1 && pending_requests == 4'b0000)
            else $error("Test 4 failed: FIRE_MODE did not clear pending_requests");

        wait_cycles(2);
        fire = 1'b0;

        // Wait until recall to Floor 1 completes and doors open
        wait (current_floor == 2'd0 && door_open === 1'b1);
        wait_cycles(12);

        // Must stay at Floor 1 and not go up to Floor 4 from pre-fire call
        assert (current_floor == 2'd0 && !moving_up && pending_requests == 4'b0000)
            else $error("Test 4 failed: Elevator left Floor 1 or served stale Floor 4 call after fire");

        // ========================================================
        // TEST 5: Door Obstruction at Floor 2
        // ========================================================
        $display("\n========== TEST 5: DOOR OBSTRUCTION ==========\n");
        pulse_car_call(1); // Request Floor 2

        wait (current_floor == 2'd1 && door_open === 1'b1);
        @(posedge clk);

        obstruction = 1'b1;
        wait_cycles(6);
        assert (door_open === 1'b1)
            else $error("Test 5 failed: Door closed while obstruction was asserted");

        obstruction = 1'b0;
        wait_cycles(8);
        assert (!door_open && dut.state == 4'd0)
            else $error("Test 5 failed: Door did not finish closing after obstruction cleared");

        // ========================================================
        // TEST 6: Overload holds movement until cleared
        // ========================================================
        $display("\n========== TEST 6: OVERLOAD ==========\n");
        pulse_car_call(3); // Request Floor 4
        wait_cycles(2);

        overload = 1'b1;
        @(posedge clk);
        floor_before_hold = current_floor;
        wait_cycles(3);
        assert (current_floor == floor_before_hold)
            else $error("Test 6 failed: Floor changed while overload was active");

        overload = 1'b0;
        wait (current_floor == 2'd3 && door_open === 1'b1);
        wait_cycles(10);

        // ========================================================
        // TEST 7: FIRE + OVERLOAD priority check
        // ========================================================
        $display("\n========== TEST 7: FIRE + OVERLOAD ==========\n");
        pulse_car_call(2); // Request Floor 3
        @(posedge clk);

        fire     = 1'b1;
        overload = 1'b1;
        wait_cycles(3);

        assert (fire_mode === 1'b1 && pending_requests == 4'b0000)
            else $error("Test 7 failed: FIRE_MODE should override overload and clear requests");

        fire     = 1'b0;
        overload = 1'b0;

        wait (current_floor == 2'd0 && door_open === 1'b1);
        wait_cycles(12);
        assert (current_floor == 2'd0 && !moving_up)
            else $error("Test 7 failed: Unexpected movement after fire + overload test");

        $display("\n========== ALL TESTS COMPLETE ==========\n");
        $finish;
    end

endmodule