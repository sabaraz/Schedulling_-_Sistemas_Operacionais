# Hospital Scheduling Simulator

A process scheduling simulator set in a Digital Hospital environment, where patients represent processes and doctors represent CPU cores. This simulator visualizes and compares the behavior of major CPU scheduling algorithms applied to a hospital context.

## Features

- Simulates multiple CPU scheduling algorithms:
  - Round Robin (preemptive)
  - Shortest Job First – SJF (non-preemptive)
  - Shortest Remaining Time First – SRTF (preemptive)
  - Non-Preemptive Priority (Cooperative)
- Configurable number of doctors (CPU cores): 1, 2, or 4
- Patient parameters configuration:
  - Arrival Time
  - Burst Time
  - Priority (1 = highest)
  - Quantum (for Round Robin)
- Visualization:
  - Individual Gantt charts for each doctor
  - Synchronized textual narrative of events
  - Performance metrics calculation
- Predefined simulation scenarios
- Export results as images and text files

## Requirements

- Python 3.6 or higher
- Required packages:
  - tkinter
  - matplotlib
  - numpy

## Installation

1. Clone or download this repository
2. Install required packages:

```bash
pip install matplotlib numpy
```

## Usage

Run the simulator with:

```bash
python main.py
```

### Configuration Options

1. **Scheduling Algorithm**: Select from Round Robin, SJF, SRTF, or Non-Preemptive Priority
2. **Number of Doctors**: Choose 1, 2, or 4 doctors (CPU cores)
3. **Quantum**: Set the time quantum for Round Robin scheduling
4. **Patient Parameters**:
   - ID: Automatically generated if not provided
   - Arrival Time: When the patient arrives at the hospital
   - Burst Time: Total treatment time needed
   - Priority: Priority level (1 = highest)

### Predefined Scenarios

- **Scenario 1: Critical Emergency** - 1 doctor with patients having very different priorities
- **Scenario 2: Overloaded Shift** - 2 doctors with continuous arrivals and varied burst times
- **Scenario 3: Modern Hospital** - 4 doctors with random arrivals and priorities

### Results

The simulator provides:

1. **Gantt Charts**: Individual timelines for each doctor showing which patient was treated when
2. **Execution Log**: Detailed textual description of all events during simulation
3. **Metrics**:
   - Average Waiting Time
   - Average Turnaround Time
   - Average Response Time
   - Total Context Switches
   - CPU Utilization (doctor utilization percentage)

### Exporting Results

Click the "Export Results" button to save:
- Gantt charts as PNG images
- Execution log as a text file
- Performance metrics as a text file

## Project Structure

- `main.py`: Main application and GUI
- `models.py`: Patient and Doctor class definitions
- `schedulers.py`: Implementation of scheduling algorithms
- `exports/`: Directory for exported results

## Educational Purpose

This simulator is designed for educational purposes to illustrate CPU scheduling algorithms in an intuitive hospital context, following the model from Chapter 6 of Mazieiro (2019).