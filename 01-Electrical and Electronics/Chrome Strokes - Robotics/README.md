# Chrome Strokes – Path-Tracing Robot

## 1. Project Overview

**Chrome Strokes** is a robotics project based on the challenge *From Pixels to Precision*. The objective is to convert a digital path pattern into a physical drawing using a marker-equipped robot.

The challenge involves interpreting a pattern image, identifying the route from the start point to the finish point, converting the route into movement instructions, and executing those instructions through a microcontroller-controlled robot.

This project combines image processing, route extraction, embedded programming, motor control, and timed movement calibration.

## 2. Objectives

- Process a digital pattern image and identify its start point, finish point, and connected path.
- Determine the ordered sequence of straight segments and 90-degree turns.
- Represent the detected route as movement instructions.
- Control a two-motor robot using an Arduino Uno and an L298N motor driver.
- Trace the route on the arena and stop at the finish point.

## 3. Challenge Specifications

The supplied problem statement specifies the following arena and pattern conditions:

| Parameter | Specification |
|---|---|
| Pattern image | 1080 × 1080 pixels |
| Arena dimensions | 250 cm × 250 cm |
| Path geometry | Horizontal and vertical straight lines with 90° turns |
| Path intersections | Non-intersecting lines |
| Segment lengths | Equal straight-line lengths in the competition pattern |
| Start point | Red `START` marker |
| Finish point | Green `END` marker |
| Turn markers | ArUco markers, with IDs increasing from 0 |

The challenge requires the robot to trace the complete pattern and stop at the finish point. The supplied rules also prohibit hardcoding the competition pattern.

## 4. System Architecture

The project is organised into two main software components:

1. **Python image-processing program** – analyses the input pattern image and derives an ordered route.
2. **Arduino control program** – interprets a route entered in the sketch and controls the motors to execute it.

### Intended workflow

```text
Input Pattern Image
        |
        v
Python / OpenCV Image Processing
        |
        v
Start and Finish Detection (Red and Green Dots)
        |
        v
Path Connectivity and Ordering
        |
        v
Turn Sequence Generation
        |
        v
Route Representation
        |
        v
Arduino Uno + L298N
        |
        v
DC Motor Control
        |
        v
Robot Traces the Pattern
```

**Implementation note:** The current Python and Arduino files are separate stages. The Python output is not yet directly accepted by the Arduino sketch; the route must be converted into the Arduino sketch's expected format before execution.The output of the Python code is used for route in the Arduino Code.

## 5. Hardware and Software

### Hardware specified or referenced in the supplied Arduino sketch

| Component | Purpose |
|---|---|
| Arduino Uno | Main microcontroller for movement control |
| L298N motor driver | Interfaces the Arduino with the DC motors |
| Two DC motors | Provide robot movement and turning |
| Finish LED | Indicates completion of the programmed route |
| Robot chassis and marker | Mobile drawing platform |

The challenge specification requires a marker-equipped robot.

### Software and tools

- **Python**
- **OpenCV (`cv2`)** – image processing and contour detection
- **NumPy** – image operations and coordinate calculations
- **Arduino IDE**

## 6. Image Processing – Python

**File:** `Direction Sequence OpenCV.py`

The Python program processes an input image and generates a movement sequence.

### Processing stages

1. **Image loading:** Reads the supplied pattern image using OpenCV.
2. **Colour-based point detection:** Converts the image to HSV colour space and searches for red, green, and blue regions. The program requires exactly one red point and one green point to identify the start and finish.
3. **Line extraction:** Converts the image to grayscale, applies binary thresholding, and dilates the resulting mask to identify the dark path lines.
4. **Path connectivity:** Checks whether candidate points are connected by a visible line.
5. **Path ordering:** Starts at the red point and follows connected points until it reaches the green point.
6. **Turn detection:** Uses the direction vectors between consecutive path points and their cross product to classify turns as left or right.
7. **Route generation:** Produces a sequence beginning with `S` and ending with `F`, with `L` and `R` representing detected turns.

### Output

The Python program prints a route in the following general format:

```text
[S,R,L,R,F]
```


## 7. Embedded Control – Arduino

**File:** `Chrome Strokes Arduino Code.ino`

The Arduino sketch controls the robot through an L298N motor driver. The route is currently entered manually in the `route` string near the top of the sketch.

### Route format

The Arduino sketch expects a route in this format:

```text
S,3,R,2,L,1,F
```

### Movement control

- Forward movement is controlled through the L298N motor driver.
- Left and right turns are implemented as timed in-place rotations.
- Straight-line travel is calculated using the number of segments, the configured segment length, and a time-per-centimetre calibration value.
- The finish LED is switched on when the `F` command is reached.

### Calibration parameters

The sketch exposes the following values near the beginning of the file:

| Parameter | Current value | Function |
|---|---:|---|
| `SEGMENT_LENGTH_CM` | 24.9 cm | Length assigned to one segment |
| `MS_PER_CM` | 50.0 ms/cm | Time estimate for straight movement |
| `LEFT_SPEED` | 180 | Left motor PWM command |
| `RIGHT_SPEED` | 180 | Right motor PWM command |
| `RIGHT_TURN_MS` | 450 ms | Timed right-turn duration |
| `LEFT_TURN_MS` | 450 ms | Timed left-turn duration |

These are the starting values present in the uploaded sketch, not verified performance measurements.

## 8. Python–Arduino Integration

The two supplied programs currently use different route representations:

| Stage | Current format |
|---|---|
| Python output | `[S,R,L,...,F]` |
| Arduino input | `S,3,R,2,L,1,F` |

The Python output lists the sequence of turns, while the Arduino format groups straight travel into segment counts between turns.

**Current limitation:** The Arduino sketch executes the route hardcoded in its `route` variable after startup. It does not currently receive the Python output over serial or wait for a start command.

## 9. Results and Testing
The robot worked properly with minor inaccuracies encountered while turning which could have been made better by carrying out furthur caliberation and adjusting the speeds of the motors by varying the PWM speed control .

Our Team Leviathans achieved 2nd Position at the competition .

<img width="1280" height="720" alt="Group Photograph" src="https://github.com/user-attachments/assets/5ac87f45-e1b4-4619-9f4f-0b988aff8445" />


## 10. Challenges and Limitations

The current implementation has the following limitations:


- **Turn calibration:** Turn accuracy depends on the configured delay and the behaviour of the motors and surface.
- **Route-format conversion:** Python and Arduino currently use different route formats.
- **Manual route entry:** The route must currently be entered in the Arduino sketch.
- **Manual segment calibration:** The Python segment-length estimate is not automatically passed to the Arduino.
- **Image-processing robustness:** Detection depends on colour thresholds, image quality, line contrast, and the connectivity in the program.

## 11. Future Improvements

Potential improvements include:

- Add a conversion stage that transforms the Python route into the Arduino route format.
- Transfer the calculated segment length automatically to the motor-control program.
- Enable serial communication so the Arduino can receive a generated route without manually editing the sketch.
- Add wheel encoders and feedback-based distance control.
- Improve turning accuracy through calibration and closed-loop control.
- Add intermediate visualisation and route-validation steps before robot execution.

## 13. Learning Outcomes

This project provides practical experience with:

- Detecting coloured features and extracting connected paths from images.
- Representing geometric paths as discrete movement instructions.
- Interfacing an Arduino Uno with an L298N motor driver.
- Implementing timed DC motor control.
- Integrating software-based route generation with embedded hardware execution.

## 14. References

- `Problem Statement.pdf` – Chrome Strokes challenge specification.
- OpenCV documentation: https://docs.opencv.org/
- NumPy documentation: https://numpy.org/doc/
- Arduino documentation: https://docs.arduino.cc/

