`timescale 1ns/1ps

module elevator (
    input  logic       clk,
    input  logic       reset,

    // Hall-call buttons:
    // hall_up[0] = floor 1, ... hall_up[3] = floor 4
    // hall_down is included for completeness; floor 1 has no down call
    // and floor 4 has no up call.
    input  logic [3:0] hall_up,
    input  logic [3:0] hall_down,

    // In-car floor selection buttons
    input  logic [3:0] car_call,

    // Emergency / abnormal conditions
    input  logic       emergency_stop,
    input  logic       fire,
    input  logic       overload,
    input  logic       obstruction,

    output logic [1:0] current_floor,
    output logic       door_open,
    output logic       moving_up,
    output logic       moving_down,
    output logic       fire_mode,
    output logic       emergency_stopped,
    output logic [3:0] pending_requests
);

    typedef enum logic [3:0] {
        IDLE           = 4'd0,
        MOVING_UP      = 4'd1,
        MOVING_DOWN    = 4'd2,
        DOOR_OPEN      = 4'd3,
        DOOR_HOLD      = 4'd4,
        DOOR_CLOSE     = 4'd5,
        EMERGENCY_STOP = 4'd6,
        FIRE_MODE      = 4'd7
    } state_t;

    state_t state;

    logic [3:0] request_latch;

    // Door timer:
    // OPEN -> HOLD for 4 clock cycles -> CLOSE.
    logic [2:0] door_timer;

    // Number of clock cycles between floor changes.
    logic [1:0] move_timer;

    localparam logic [1:0] FLOOR1 = 2'd0;
    localparam logic [1:0] FLOOR2 = 2'd1;
    localparam logic [1:0] FLOOR3 = 2'd2;
    localparam logic [1:0] FLOOR4 = 2'd3;

    // ----------------------------------------------------------------
    // Output decoding
    // ----------------------------------------------------------------
    always_comb begin
        door_open         = (state == DOOR_OPEN) || (state == DOOR_HOLD);
        moving_up         = (state == MOVING_UP);
        moving_down       = (state == MOVING_DOWN);
        fire_mode         = (state == FIRE_MODE);
        emergency_stopped = (state == EMERGENCY_STOP);
        pending_requests  = request_latch;
    end

    // ----------------------------------------------------------------
    // Main elevator controller
    //
    // Emergency priority:
    //   1. Fire
    //   2. Emergency stop
    //   3. Overload / obstruction affect normal operation
    // ----------------------------------------------------------------
    always_ff @(posedge clk or posedge reset) begin
        if (reset) begin
            current_floor <= FLOOR1;
            request_latch <= 4'b0000;
            state         <= IDLE;
            door_timer    <= 3'd0;
            move_timer    <= 2'd0;
        end
        else begin
            // Latch new requests by default; overridden on fire recall.
            request_latch <= request_latch |
                             car_call |
                             hall_up |
                             hall_down;

            // --------------------------------------------------------
            // Highest-priority emergency: FIRE.
            // Clears pending requests and returns toward Floor 1.
            // --------------------------------------------------------
            if (fire) begin
                request_latch <= 4'b0000;
                state         <= FIRE_MODE;
                move_timer    <= 2'd0;
                door_timer    <= 3'd0;
            end
            else if (state == FIRE_MODE) begin
                if (current_floor > FLOOR1) begin
                    if (move_timer == 2'd1) begin
                        current_floor <= current_floor - 1'b1;
                        move_timer    <= 2'd0;
                    end
                    else begin
                        move_timer <= move_timer + 1'b1;
                    end
                end
                else begin
                    state      <= DOOR_OPEN;
                    door_timer <= 3'd0;
                end
            end

            // --------------------------------------------------------
            // Second emergency priority: emergency stop.
            // --------------------------------------------------------
            else if (emergency_stop) begin
                state      <= EMERGENCY_STOP;
                move_timer <= 2'd0;
            end
            else if (state == EMERGENCY_STOP) begin
                state <= IDLE;
            end

            // --------------------------------------------------------
            // Normal operation
            // --------------------------------------------------------
            else begin
                case (state)

                    IDLE: begin
                        move_timer <= 2'd0;

                        // Service current floor if requested and not overloaded.
                        if (request_latch[current_floor] && !overload) begin
                            request_latch[current_floor] <= 1'b0;
                            state      <= DOOR_OPEN;
                            door_timer <= 3'd0;
                        end
                        // Otherwise choose a direction when not overloaded.
                        else if (|request_latch && !overload) begin
                            if (request_above(current_floor, request_latch))
                                state <= MOVING_UP;
                            else if (request_below(current_floor, request_latch))
                                state <= MOVING_DOWN;
                        end
                    end

                    MOVING_UP: begin
                        logic [1:0] next_floor;

                        if (overload) begin
                            state      <= IDLE;
                            move_timer <= 2'd0;
                        end
                        else if (move_timer == 2'd1) begin
                            move_timer <= 2'd0;
                            next_floor = (current_floor < FLOOR4) ?
                                         (current_floor + 2'd1) : FLOOR4;
                            current_floor <= next_floor;

                            if (request_latch[next_floor]) begin
                                request_latch[next_floor] <= 1'b0;
                                state      <= DOOR_OPEN;
                                door_timer <= 3'd0;
                            end
                            else if (request_above(next_floor, request_latch)) begin
                                state <= MOVING_UP;
                            end
                            else if (request_below(next_floor, request_latch)) begin
                                state <= MOVING_DOWN;
                            end
                            else begin
                                state <= IDLE;
                            end
                        end
                        else begin
                            move_timer <= move_timer + 1'b1;
                        end
                    end

                    MOVING_DOWN: begin
                        logic [1:0] next_floor;

                        if (overload) begin
                            state      <= IDLE;
                            move_timer <= 2'd0;
                        end
                        else if (move_timer == 2'd1) begin
                            move_timer <= 2'd0;
                            next_floor = (current_floor > FLOOR1) ?
                                         (current_floor - 2'd1) : FLOOR1;
                            current_floor <= next_floor;

                            if (request_latch[next_floor]) begin
                                request_latch[next_floor] <= 1'b0;
                                state      <= DOOR_OPEN;
                                door_timer <= 3'd0;
                            end
                            else if (request_below(next_floor, request_latch)) begin
                                state <= MOVING_DOWN;
                            end
                            else if (request_above(next_floor, request_latch)) begin
                                state <= MOVING_UP;
                            end
                            else begin
                                state <= IDLE;
                            end
                        end
                        else begin
                            move_timer <= move_timer + 1'b1;
                        end
                    end

                    DOOR_OPEN: begin
                        door_timer <= 3'd0;
                        state      <= DOOR_HOLD;
                    end

                    DOOR_HOLD: begin
                        if (obstruction) begin
                            door_timer <= 3'd0;
                        end
                        else if (door_timer == 3'd3) begin
                            door_timer <= 3'd0;
                            state      <= DOOR_CLOSE;
                        end
                        else begin
                            door_timer <= door_timer + 1'b1;
                        end
                    end

                    DOOR_CLOSE: begin
                        door_timer <= 3'd0;

                        if (obstruction) begin
                            state <= DOOR_OPEN;
                        end
                        else if (|request_latch && !overload) begin
                            if (request_above(current_floor, request_latch))
                                state <= MOVING_UP;
                            else if (request_below(current_floor, request_latch))
                                state <= MOVING_DOWN;
                            else
                                state <= IDLE;
                        end
                        else begin
                            state <= IDLE;
                        end
                    end

                    default: begin
                        state <= IDLE;
                    end

                endcase
            end
        end
    end

    // ----------------------------------------------------------------
    // Helper functions
    // ----------------------------------------------------------------
    function automatic logic request_above(
        input logic [1:0] floor,
        input logic [3:0] requests
    );
        begin
            case (floor)
                FLOOR1:  request_above = |requests[3:1];
                FLOOR2:  request_above = |requests[3:2];
                FLOOR3:  request_above = requests[3];
                FLOOR4:  request_above = 1'b0;
                default: request_above = 1'b0;
            endcase
        end
    endfunction

    function automatic logic request_below(
        input logic [1:0] floor,
        input logic [3:0] requests
    );
        begin
            case (floor)
                FLOOR1:  request_below = 1'b0;
                FLOOR2:  request_below = requests[0];
                FLOOR3:  request_below = |requests[1:0];
                FLOOR4:  request_below = |requests[2:0];
                default: request_below = 1'b0;
            endcase
        end
    endfunction

endmodule