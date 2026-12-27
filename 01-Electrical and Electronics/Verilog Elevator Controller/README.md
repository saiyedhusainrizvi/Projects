# Four-Floor Elevator Controller -- Verilog FSM Design

## 1. Project Overview

This project implements a **single-car, four-floor elevator controller**
using SystemVerilog. It models the digital control logic required to
accept floor requests, decide the direction of travel, operate the
elevator doors, and respond to emergency conditions.

The design uses a finite state machine (FSM), request latches, movement
and door timers, and priority-based safety logic. A separate simulation
testbench applies input sequences and checks the controller's behaviour.

## 2. Objectives

-   Design a single-car elevator controller for four floors.
-   Accept and latch hall-call and in-car floor requests.
-   Select an appropriate direction based on pending requests.
-   Move the elevator between floors using clock-cycle timing.
-   Implement a door open, hold, and close sequence.
-   Handle emergency stop and fire-mode conditions.
-   Include overload and door-obstruction handling.
-   Define a priority order for safety conditions.
-   Verify normal operation and abnormal conditions using a
    SystemVerilog testbench.
-   Generate simulation logs for analysis.

## 3. Problem Statement and Design Specifications

The supplied problem statement requires a four-floor elevator controller
that begins with normal call handling and is extended with door control
and emergency modes.

  -----------------------------------------------------------------------
  Area                                Requirement
  ----------------------------------- -----------------------------------
  Core function  -                     Single-car, four-floor elevator

  Requests -                           Latched in-car and hall calls

  Direction logic  -                   Select upward or downward movement

  Door control  -                      Door open, hold, and close cycle

  Emergencies  -                       At least two emergency conditions
                                      with a stated priority order

  Verification   -                     Testbench waveforms for call
                                      service, door operation,
                                      emergencies, and overlapping
                                      emergencies

  -----------------------------------------------------------------------

### Implemented design features

  Feature            Implementation in supplied source
  ------------------ -----------------------------------------
  Number of floors:   4
  
  Car calls  :        4-bit `car_call` input
  
  Hall calls  :       4-bit `hall_up` and `hall_down` inputs
  
  Request storage :   4-bit `request_latch`
  
  Movement states :   `MOVING_UP` and `MOVING_DOWN`
  
  Door states :       `DOOR_OPEN`, `DOOR_HOLD`, `DOOR_CLOSE`
  
  Emergency stop :    Implemented
  
  Fire mode :         Implemented, with recall toward Floor 1
  
  Overload :          Prevents normal movement/service
  
  Door obstruction :  Holds or reopens the door
  
  Simulation clock :  10 ns period (100 MHz) in the testbench


## 4. System Architecture

The project contains two main SystemVerilog modules/files:

1.  **`elevator.sv`** -- the design-under-test module. It stores
    requests, controls the FSM, updates the floor, operates the door
    sequence, and handles safety inputs.
2.  **`testbench.sv`** -- the simulation environment. It generates the
    clock and reset, applies calls and emergency conditions, monitors
    outputs, and checks expected behaviour.

### Functional workflow

``` text
       Hall Calls / Car Calls
                 |
                 v
          Request Latches
                 |
                 v
       Direction / Request Logic
                 |
                 v
          Elevator FSM
       /       |        \
      v        v         v
  MOVING    DOOR       SAFETY
   UP/DOWN  CONTROL    CONDITIONS
      |        |         |
      v        v         v
  Floor     Open /    Fire Mode /
  Update    Hold /    Emergency Stop
            Close
      \        |         /
       \       |        /
        v      v       v
         Status Outputs
                 |
                 v
          Testbench Checks
                 |
                 v
        Simulation Waveforms
```

### Main control sequence

-   The controller receives hall and car requests.
-   New requests are stored in the request latch.
-   The FSM checks whether the current floor has a request.
-   If a request is above or below the current floor, the controller
    selects a direction.
-   The floor changes after the movement timer reaches its programmed
    count.
-   When a requested floor is served, its request bit is cleared and the
    door sequence begins.
-   Fire and emergency-stop conditions are checked before normal
    operation.

## 5. Hardware Description and Software Tools

### Design interface

The `elevator` module uses the following interface.

#### Inputs

  Signal                Width Purpose
  ------------------ -------- --------------------------------------
  `clk`  :               1 bit System clock
  
  `reset` :              1 bit Asynchronous active-high reset
  
  `hall_up` :            4 bits Up hall-call requests
  
  `hall_down` :          4 bits Down hall-call requests

  `car_call`   :        4 bits Floor selections from inside the car
  
  `emergency_stop`:      1 bit Emergency-stop request
  
  `fire` :               1 bit Fire-mode input
  
  `overload`  :          1 bit Overload condition
  
  `obstruction`  :       1 bit Door-obstruction condition

#### Outputs

  ------------------------------------------------------------------------
  Signal                                       Width Purpose
  --------------------- ---------------------------- ---------------------
  `current_floor`    :                         2 bits Current floor index,
                                                     0 to 3


  `door_open`   :                               1 bit Indicates open or
                                                     held-open door


  `moving_up`   :                               1 bit Indicates upward
                                                     movement


  `moving_down`   :                             1 bit Indicates downward
                                                     movement


  `fire_mode`   :                               1 bit Indicates fire mode


  `emergency_stopped`   :                       1 bit Indicates
                                                     emergency-stop state


  `pending_requests`   :                       4 bits Requests still stored
                                                     by the controller

                                                     

### Tools and language

-   **EDA Playground**

The source uses SystemVerilog constructs such as `logic`, `always_ff`,
`always_comb`, `typedef enum`, and automatic functions.

## 6. Floor Encoding and Request Handling

### Floor representation

The controller uses a 2-bit value to represent the four floors.

  Physical floor   `current_floor`
  ---------------- -----------------
  Floor 1-          `2'b00` (0)
  
  Floor 2 -         `2'b01` (1)
  
  Floor 3  -        `2'b10` (2)
  
  Floor 4   -       `2'b11` (3)

The floor encoding is zero-based. The testbench adds 1 when displaying
the floor number for people reading the simulation log.

### Request representation

The controller uses a 4-bit request latch:

``` systemverilog
logic [3:0] request_latch;

// bit 0 = Floor 1

// bit 1 = Floor 2

// bit 2 = Floor 3

// bit 3 = Floor 4
```

New calls are combined with existing pending requests using bitwise OR:

``` systemverilog
request_latch <= request_latch |
                 car_call |
                 hall_up |
                 hall_down;
```

-   A set bit represents a pending request for that floor.
-   Requests remain stored until the corresponding floor is served,
    subject to the fire-mode clearing behaviour.
-   When a requested floor is served, its request bit is cleared.
-   `pending_requests` exposes the request latch as a module output.

### Direction selection

Two helper functions are used:

-   `request_above()` checks whether any pending request exists above
    the current floor.
-   `request_below()` checks whether any pending request exists below
    the current floor.

The IDLE state uses these functions to decide whether the elevator
should move up or down.

## 7. Finite State Machine (FSM)

The elevator controller is implemented using an enumerated state
variable.

### States

  -----------------------------------------------------------------------
  State                               Function
  ----------------------------------- -----------------------------------
  `IDLE`                              Waits for and evaluates pending
                                      requests

  `MOVING_UP`                         Moves the elevator one floor upward
                                      after the movement timer

  `MOVING_DOWN`                       Moves the elevator one floor
                                      downward after the movement timer

  `DOOR_OPEN`                         Opens the door and advances to the
                                      hold state

  `DOOR_HOLD`                         Keeps the door open while the hold
                                      timer runs

  `DOOR_CLOSE`                        Completes the door cycle or reopens
                                      if obstruction is detected

  `EMERGENCY_STOP`                    Stops normal movement while
                                      emergency stop is active

  `FIRE_MODE`                         Clears pending requests and recalls
                                      the elevator toward Floor 1

                                      

### Normal operating sequence

``` text
                 +------+
                 | IDLE |
                 +------+
                    |
          Request above / below
                    |
             +------+------+
             |             |
             v             v
       +-----------+ +------------+
       | MOVING_UP | | MOVING_DOWN|
       +-----------+ +------------+
             |             |
             +------+------+
                    |
              Floor requested
                    |
                    v
              +-----------+
              | DOOR_OPEN |
              +-----------+
                    |
                    v
              +-----------+
              | DOOR_HOLD |
              +-----------+
                    |
                    v
              +------------+
              | DOOR_CLOSE |
              +------------+
                    |
                    v
              +-----------+
              | IDLE /    |
              | MOVEMENT  |
              +-----------+
```

Safety conditions can override the normal sequence. The RTL gives fire
mode priority over emergency stop.

## 8. Timers and Door Operation

The design uses counters to make movement and door timing observable in
simulation.

### Movement timer

-   `move_timer` is a 2-bit counter.
-   The movement states update the floor when `move_timer` reaches
    `2'd1`.
-   The timer is then reset.
-   This creates a short, clock-based delay between floor changes for
    simulation.

### Door timer

-   `door_timer` is a 3-bit counter.
-   `DOOR_OPEN` advances the controller to `DOOR_HOLD`.
-   In `DOOR_HOLD`, the timer counts from 0 through 3 when there is no
    obstruction.
-   When the timer reaches 3, the controller moves to `DOOR_CLOSE`.
-   If obstruction is active during the hold, the timer is reset and the
    door remains open.
-   If obstruction is detected during `DOOR_CLOSE`, the controller
    returns to `DOOR_OPEN`.

The counter comparison in the RTL is `door_timer == 3'd3`, so the hold
counter visits four values: 0, 1, 2, and 3.

## 9. Safety Logic and Priority

The main sequential block checks safety inputs before carrying out
ordinary request handling.

### Priority order in the supplied RTL

  ------------------------------------------------------------------------
                      Priority Condition             Controller behaviour
  ---------------------------- --------------------- ---------------------
                             1 Fire                  Clears pending
                                                     requests, enters
                                                     `FIRE_MODE`, and
                                                     recalls toward Floor
                                                     1

                             2 Emergency stop        Enters
                                                     `EMERGENCY_STOP` and
                                                     stops upward/downward
                                                     movement

                             3 Overload              Prevents normal
                                                     movement and floor
                                                     service

                             4 Door obstruction      Prevents the door
                                                     from completing its
                                                     close cycle
  ------------------------------------------------------------------------

### Fire mode

-   Fire has the highest priority in the main control logic.
-   Pending requests are cleared.
-   The controller enters `FIRE_MODE`.
-   The elevator moves toward Floor 1.
-   When it reaches Floor 1, it proceeds to the door-opening sequence.

### Emergency stop

-   The controller enters `EMERGENCY_STOP` when the input is asserted.
-   The movement status outputs are deasserted because the FSM is no
    longer in a movement state.
-   When the emergency-stop input is released, the controller returns to
    `IDLE`.

### Overload

-   Normal floor service and direction selection are blocked while
    overload is active.
-   If overload is detected during a movement state, the controller
    returns to `IDLE` and resets the movement timer.
-   Pending requests are not explicitly cleared by the overload
    handling.

### Door obstruction

-   An obstruction during `DOOR_HOLD` resets the door timer.
-   An obstruction during `DOOR_CLOSE` sends the controller back to
    `DOOR_OPEN`.


## 10. Testbench and Verification

**File:** `testbench.sv`

The testbench instantiates the elevator module as the device under test
(`dut`). It generates a clock and reset, applies input conditions, and
checks the resulting outputs.

### Clock generation

The testbench generates a 10 ns clock period, corresponding to 100 MHz:

``` systemverilog
always #5 clk = ~clk;
```

### Test scenarios

  ------------------------------------------------------------------------
                          Test Scenario              Intended behaviour
                                                     checked
  ---------------------------- --------------------- ---------------------
                             1 Car call to Floor 3   Elevator reaches
                                                     Floor 3, opens the
                                                     door, and clears that
                                                     request

                             2 Hall call to Floor 1  Elevator returns to
                                                     Floor 1, opens the
                                                     door, and clears that
                                                     request

                             3 Emergency stop        Movement stops while
                                                     emergency stop is
                                                     active; normal
                                                     control resumes after
                                                     release

                             4 Fire mode             Pending requests are
                                                     cleared and the
                                                     elevator recalls to
                                                     Floor 1

                             5 Door obstruction      Door remains open
                                                     while obstruction is
                                                     asserted and closes
                                                     after it clears

                             6 Overload              Floor movement is
                                                     held while overload
                                                     is active

                             7 Fire plus overload    Fire mode overrides
                                                     overload and clears
                                                     pending requests
  ------------------------------------------------------------------------

The testbench also checks the reset condition before starting the
scenarios.



## 11. Simulation Procedure and Results

### Signals 

  Signal             
  --------------------- -----------------------------------------------
  `current_floor`    :   Floor changes during movement and fire recall
  
  `dut.state`         :  FSM transitions
  
  `pending_requests`   : Request storage and clearing
  
  `door_open`           :Door open and hold behaviour
  
  `moving_up`           :Upward movement state
  
  `moving_down`         :Downward movement state
  
  `fire_mode`           :Fire-mode activation
  
  `emergency_stopped`   :Emergency-stop activation
  
  `overload`            :Interaction with movement
  
  `obstruction`         :Door hold and reopening behaviour


## 12. Challenges and Design Considerations

The project involves several important digital-design considerations:

-   **Request storage:** Calls must remain pending until the controller
    serves the corresponding floor.
-   **Direction selection:** The controller must determine whether
    pending requests are above or below the current floor.
-   **FSM design:** Separating idle, movement, door, and emergency
    states makes the control sequence easier to understand.
-   **Timer design:** Clock-cycle counters provide a simple way to model
    floor movement and door holding in simulation.
-   **Priority handling:** Fire and emergency stop must be evaluated
    before normal operation.
-   **Overload handling:** Normal movement must be prevented while
    overload is active.
-   **Door obstruction:** The door sequence must not complete while an
    obstruction is detected.
-   **Verification:** Normal calls, emergency inputs, and overlapping
    conditions need separate test scenarios.
-   **Simulation versus hardware:** The supplied design models control
    logic; it does not include a complete physical elevator interface or
    certified safety system.

## 13. Future Improvements

Potential extensions to the supplied implementation include:

-   Add a dedicated power-failure state and define its priority and
    recovery behaviour.
-   Add a configurable door-retry limit.
-   Add a stuck-car timeout.
-   Add tests for simultaneous calls on multiple floors.
-   Add tests for emergency stop and fire occurring together.
-   Add tests for overload and obstruction during different FSM states.
-   Create a separate block diagram, state diagram, and priority table
    as project deliverables.
-   Capture and include simulation waveforms and a test-result summary.


## References

-   `Problem Statement.pdf` -- Avishkar 2026, Voltage Warfront,
    Problem Statement 4: Four-Floor Elevator Controller.
-   `elevator.sv` -- supplied SystemVerilog elevator-controller RTL.
-   `testbench.sv` -- supplied SystemVerilog simulation testbench.

