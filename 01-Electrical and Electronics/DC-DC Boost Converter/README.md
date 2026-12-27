# DC–DC Boost Converter – Closed-Loop Voltage Regulation

## 1. Project Overview

This project focuses on the design and MATLAB/Simulink simulation of a **closed-loop DC–DC boost converter** for a battery-powered system.

The objective is to step up the varying voltage of a single-cell Li-ion battery (2.7–4.2 V) to a regulated 8 V DC output at a load current of 1 A. A voltage-feedback PI control loop adjusts the PWM duty ratio to maintain the output voltage as the input supply changes.

The project compares three switching frequencies—100 kHz, 50 kHz, and 25 kHz—with separately selected inductor and capacitor values. The comparison considers inductor-current variation, output-voltage ripple, filter-component sizing, and switching-frequency trade-offs.

## 2. Objectives

- Design a boost converter for an input voltage range of 2.7–4.2 V.
- Regulate the output voltage at 8 V DC for a 1 A load.
- Implement closed-loop voltage feedback using a PI controller and PWM duty-ratio adjustment.
- Select inductor and output capacitor values to satisfy the specified ripple limits.
- Simulate the converter at 100 kHz, 50 kHz, and 25 kHz.
- Analyse inductor current, diode current, gate pulses, and output-voltage waveforms.
- Compare the three switching-frequency configurations and their filter requirements.

## 3. Problem Statement and Design Specifications

The problem addresses the variation in a single-cell Li-ion battery's voltage during discharge. A closed-loop boost converter is required to maintain a fixed output despite changes in the input voltage.

| Parameter | Design specification |
|---|---:|
| Input voltage, \(V_{in}\) | 2.7–4.2 V |
| Output voltage, \(V_o\) | 8 V DC |
| Output current, \(I_o\) | 1 A |
| Nominal load | 8 Ω |
| Maximum inductor-current variation | 40% of average inductor current |
| Maximum output-voltage ripple | 2% of output voltage (0.16 V) |
| Control | Automatic duty-ratio adjustment |
| Simulation platform | MATLAB/Simulink |

The problem statement requires at least three switching-frequency simulations, with L and C redesigned for each frequency. It also calls for gate-pulse, inductor-current, diode-current and output-voltage waveforms, ripple calculations, line-transient analysis, and a comparison of the filter values.

## 4. System Architecture

The converter uses an inductor, controlled MOSFET switch, diode, output capacitor, load, and a closed-loop control system.

### Closed-loop control concept

1. The output voltage is measured.
2. The measured output is compared with the 8 V reference.
3. The voltage error is processed by a PI controller.
4. The controller output adjusts the PWM duty ratio.
5. The PWM signal controls the MOSFET switching.
6. The converter responds to input-voltage variations to regulate the output.

### Functional workflow

```text
Variable DC Input (2.7–4.2 V)
              |
              v
       Boost Converter
              |
              v
       Regulated 8 V Output
              |
              v
       Voltage Measurement
              |
              v
     Compare with 8 V Reference
              |
              v
          PI Controller
              |
              v
        PWM Duty Adjustment
              |
              v
        MOSFET Gate Control
              |
              └──── Feedback Loop
```

## 5. Theory and Working Principle

A boost converter is a DC–DC power converter that produces an output voltage higher than its input voltage. It operates by storing energy in an inductor during one switching interval and transferring that energy to the output during the other interval.

### MOSFET ON state

- The MOSFET is switched ON.
- The inductor stores energy from the input source.
- The diode is reverse-biased in the ideal boost-converter operating condition.
- The output capacitor supplies the load during this interval.

### MOSFET OFF state

- The MOSFET is switched OFF.
- The inductor releases its stored energy.
- The inductor voltage adds to the input voltage.
- The diode conducts and transfers energy to the output capacitor and load.

By controlling the MOSFET duty ratio, the converter regulates the output voltage.

### Ideal boost-converter duty ratio

\[
D = 1-\frac{V_{in}}{V_o}
\]

For an 8 V output:

| Input voltage | Ideal duty ratio |
|---:|---:|
| 2.7 V | 0.6625 (66.25%) |
| 3.45 V | 0.5688 (56.88%) |
| 4.2 V | 0.4750 (47.50%) |

The ideal duty-ratio range required is approximately 0.475–0.6625.

## 6. Design Calculations – Inductor and Capacitor

The component values are selected using ideal continuous-conduction-mode (CCM) boost-converter relations.

### Inductor design

The average inductor current is estimated using the ideal power relation:

\[
I_{L,avg}\approx\frac{V_o I_o}{V_{in}}
\]

The peak-to-peak inductor-current ripple is:

\[
\Delta I_L=\frac{V_{in}D}{L f_s}
\]

The percentage inductor-current variation is:

\[
\%\Delta I_L=
\frac{\Delta I_L}{I_{L,avg}}\times100
\]

The design limit is 40% of the average inductor current.

At \(V_{in}=4.2\text{ V}\):

- \(D=1-4.2/8=0.475\)
- \(I_{L,avg}=8/4.2\approx1.905\text{ A}\)
- Maximum permitted ripple \(=0.40\times1.905\approx0.762\text{ A}\)

The resulting minimum inductance estimates and selected values are:

| Switching frequency | Calculated minimum L | Selected L |
|---:|---:|---:|
| 100 kHz | 26.2 μH | 30 μH |
| 50 kHz | 52.4 μH | 60 μH |
| 25 kHz | 104.8 μH | 120 μH |

### Output capacitor design

The ideal output-voltage ripple estimate is:

\[
\Delta V_o\approx\frac{I_oD}{C f_s}
\]

The percentage output-voltage ripple is:

\[
\%\Delta V_o=
\frac{\Delta V_o}{V_o}\times100
\]

The specified ripple limit is 2% of 8 V:

\[
\Delta V_{o,max}=0.02\times8=0.16\text{ V}
\]

At \(V_{in}=2.7\text{ V}\), the ideal duty ratio is 0.6625. The calculated minimum capacitances and selected values are:

| Switching frequency | Calculated minimum C | Selected C |
|---:|---:|---:|
| 100 kHz | 41.4 μF | 50 μF |
| 50 kHz | 82.8 μF | 100 μF |
| 25 kHz | 165.6 μF | 260 μF |

These are ideal capacitor-ripple calculations; capacitor ESR contribution is not included.

## 7. Simulation Setup and Model Configurations

Three MATLAB/Simulink model files are included, each using a different switching frequency and corresponding filter values.

| Model file | Switching frequency | Inductor | Capacitor | Switching period |
|---|---:|---:|---:|---:|
| `SwitchFreq100kHz.slx` | 100 kHz | 30 μH | 50 μF | 10 μs |
| `SwitchFreq50kHz.slx` | 50 kHz | 60 μH | 100 μF | 20 μs |
| `SwitchFreq25kHz.slx` | 25 kHz | 120 μH | 260 μF | 40 μs |

### PI controller settings 

| Switching frequency | Proportional gain, Kp | Integral gain, Ki | Duty clamp |
|---:|---:|---:|---:|
| 100 kHz | 0.02 | 30 | 0.05–0.75 |
| 50 kHz | 0.02 | 25 | 0.05–0.75 |
| 25 kHz | 0.05 | 5 | 0.05–0.75 |

The controller uses output-voltage feedback and adjusts the PWM duty ratio according to the difference between the reference and measured output voltage.

### Input-voltage profile

The controlled voltage source has a repeating input-voltage sequence:

- 2.7 V at 0 s
- 3.0 V at 0.025 s
- 4.0 V at 0.05 s
- 3.4 V at 0.075 s
- 4.2 V at 0.1 s

The sequence repeats, producing a 4.2 V to 2.7 V transition at the wraparound.

## 8. Waveforms and Performance Analysis

The presentation includes waveform sections for each switching-frequency case.

The signals identified in the presentation are:

- **Output voltage:** blue trace.
- **Controlled-source voltage:** yellow trace.
- **Inductor current:** green trace.
- **Diode current:** orange trace.


### Ripple calculations reported in the presentation

The following values are analytical estimates based on ideal CCM equations and the selected model parameters. 

| Frequency | Input voltage | Inductor variation | Output ripple |
|---:|---:|---:|---:|
| 100 kHz | 2.7 V | 20.12% | 1.66% |
| 100 kHz | 3.45 V | 28.21% | 1.42% |
| 100 kHz | 4.2 V | 34.91% | 1.19% |
| 50 kHz | 2.7 V | 20.12% | 1.66% |
| 50 kHz | 3.45 V | 28.21% | 1.42% |
| 50 kHz | 4.2 V | 34.91% | 1.19% |
| 25 kHz | 2.7 V | 20.12% | 1.27% |
| 25 kHz | 3.45 V | 28.21% | 1.09% |
| 25 kHz | 4.2 V | 34.91% | 0.91% |

The ideal calculations indicate that the maximum inductor-current variation occurs at 4.2 V, while the maximum output-voltage ripple occurs at 2.7 V.

## 9. Switching-Frequency Comparison

The three configurations use different switching frequencies and filter values while maintaining the same nominal output target and load.

| Parameter | 100 kHz | 50 kHz | 25 kHz |
|---|---:|---:|---:|
| Inductor | 30 μH | 60 μH | 120 μH |
| Capacitor | 50 μF | 100 μF | 260 μF |
| Worst calculated inductor variation | 34.91% | 34.91% | 34.91% |
| Worst calculated output ripple | 1.66% | 1.66% | 1.27% |
| Inductor variation limit | 40% | 40% | 40% |
| Output ripple limit | 2% | 2% | 2% |
| Ideal calculated ripple checks | Pass | Pass | Pass |

### Observations

- The 100 kHz and 50 kHz cases have the same ideal ripple estimates because their selected \(L f_s\) and \(C f_s\) products are equal.
- The 25 kHz case uses larger filter components and has the lowest calculated output-voltage ripple.
- Higher switching frequency can reduce the required passive-component size, but switching losses may increase.
- Lower switching frequency reduces the number of switching events but generally requires larger filter components.


## 10. Line-Transient Analysis

The problem statement requires output-voltage regulation to be evaluated when the input voltage changes from 4.2 V to 2.7 V.

Two important measurements are:

### Settling time

The time taken by the output voltage to enter and remain within a specified tolerance band around 8 V after the input-voltage change.

For a ±2% tolerance band:

\[
7.84\text{ V}\leq V_o\leq8.16\text{ V}
\]

### Overshoot

\[
\%\text{OS}=
\frac{V_{o,peak}-8}{8}\times100
\]

## 11. Challenges and Design Considerations

The project involves several important design considerations:

- **Variable input voltage:** The controller must maintain the 8 V output as the battery voltage changes.
- **Inductor-current ripple:** The inductance must be selected to keep current variation within the 40% limit.
- **Output-voltage ripple:** The capacitor must be sized to keep ideal output ripple within 0.16 V.
- **Switching-frequency trade-off:** Higher frequency can reduce filter size but may increase switching losses.
- **PI-controller tuning:** Different switching-frequency models use different PI gains.
- **Transient response:** The output must recover from input-voltage changes with acceptable settling time and overshoot.
- **Non-ideal effects:** The ideal sizing equations do not include capacitor ESR ripple or all practical semiconductor and inductor losses.

## 12. Future Improvements

Potential extensions to the project include:

- Extract measured ripple directly from steady-state Simulink waveforms and compare it with analytical estimates.
- Measure settling time and overshoot for all three input-voltage transitions.
- Compare PI-controller performance using a consistent tuning methodology.
- Include capacitor ESR, inductor resistance, diode voltage drop, and MOSFET conduction and switching losses.
- Evaluate efficiency at different input voltages and switching frequencies.
- Investigate component tolerances and their effect on output regulation.
- Compare voltage-mode and current-mode control strategies.
- Document the design trade-off between filter size, ripple, switching loss, and transient response.

## 13. Learning Outcomes

This project provides experience with:

- Understanding the operation of a DC–DC boost converter.
- Analysing MOSFET ON and OFF switching states.
- Applying ideal boost-converter design equations.
- Calculating duty ratio, average inductor current, and current ripple.
- Selecting inductors and capacitors for specified ripple limits.
- Implementing closed-loop voltage regulation using a PI controller.
- Generating and analysing PWM-based switching behaviour.
- Building and comparing MATLAB/Simulink models.
- Evaluating the trade-offs associated with switching frequency and passive-component sizing.


## References

- `Problem Statement.pdf` – Avishkar '26, Voltage Warfront, Problem Statement 2.
- MATLAB/Simulink documentation: https://www.mathworks.com/help/simulink/
- Simscape documentation: https://www.mathworks.com/help/simscape/
