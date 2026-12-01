# CPU Scheduling Simulator

A Python-based desktop application that demonstrates four CPU scheduling algorithms: First-Come, First-Served (FCFS), Shortest Job First (SJF), Shortest Remaining Time First (SRTF), and Round Robin (RR).

The simulator allows users to enter process information, execute the scheduling algorithms, view Gantt Charts, calculate scheduling metrics, and compare the results of different algorithms.

## Features

- **Four CPU Scheduling Algorithms**
  - First-Come, First-Served (FCFS)
  - Shortest Job First (SJF)
  - Shortest Remaining Time First (SRTF)
  - Round Robin (RR)

- **Process Management**
  - Add new processes
  - Update selected processes
  - Remove selected processes
  - Load sample process information
  - Clear the process list

- **Input Validation**
  - Prevents blank or duplicate Process IDs
  - Requires non-negative integer Arrival Times
  - Requires positive integer Burst Times
  - Requires a positive integer Round Robin Time Quantum

- **Scheduling Results**
  - Gantt Chart generation
  - Completion Time (CT)
  - Turnaround Time (TAT)
  - Waiting Time (WT)
  - Response Time (RT)

- **Performance Comparison**
  - Average Turnaround Time
  - Average Waiting Time
  - Average Response Time
  - Comparison of all four scheduling algorithms

## Technologies Used

- Python
- Tkinter
- ttk
- Python Standard Library

## Requirements

- Python 3 installed on your computer
- A Python installation with Tkinter support
- A code editor such as Visual Studio Code (optional)

No additional third-party Python packages are required.

## Repository Structure

```text
CPU-SCHEDULING/
│
├── SRC/
│   └── [Main Python source code file]
│
└── README.md
```

The `SRC` folder contains the Python source code of the CPU Scheduling Simulator.

## How to Run the Program

### 1. Download the Repository

Clone the repository using Git:

```bash
git clone https://github.com/chrysaliafluerte-tech/CPU-SCHEDULING.git
```

Alternatively, download the repository as a ZIP file from GitHub and extract it.

### 2. Open the Project Folder

Open the downloaded or cloned `CPU-SCHEDULING` folder.

### 3. Locate the Source Code

Open the `SRC` folder and locate the main Python source code file.

### 4. Run the Program

Open a terminal or Command Prompt inside the `SRC` folder and execute:

```bash
python [filename].py
```

Replace `[filename]` with the actual name of the Python source code file.

The CPU Scheduling Simulator window should appear after the program starts successfully.

## How to Use the Simulator

1. Enter a Process ID, Arrival Time, and Burst Time.
2. Click **Add Process** to add the process to the process list.
3. Repeat the process to add more processes.
4. Update or remove processes when necessary.
5. Enter a valid Round Robin Time Quantum.
6. Click **Run All Algorithms** to execute all four scheduling algorithms.
7. Open the FCFS, SJF, SRTF, and Round Robin tabs to view their respective Gantt Charts and scheduling results.
8. Open the **Comparison** tab to compare the average scheduling metrics.

The simulator also provides a **Load Sample** button to insert sample process information for testing.

## Scheduling Metrics

| Metric | Description |
|---|---|
| Completion Time (CT) | Time when a process finishes execution |
| Turnaround Time (TAT) | Total time from arrival until completion |
| Waiting Time (WT) | Total time a process spends waiting |
| Response Time (RT) | Time between arrival and first CPU execution |

The following formulas are used:

```text
Turnaround Time = Completion Time - Arrival Time

Waiting Time = Turnaround Time - Burst Time

Response Time = First Start Time - Arrival Time

Average Metric = Total Metric / Number of Processes
```

## Sample Process Information

The simulator includes the following sample processes:

| Process | Arrival Time | Burst Time |
|---|---:|---:|
| P1 | 0 | 7 |
| P2 | 1 | 4 |
| P3 | 2 | 3 |
| P4 | 3 | 5 |

Default Round Robin Time Quantum: **3 time units**

## Notes and Limitations

- The simulator models CPU scheduling and does not control the computer's actual CPU.
- The program uses a single CPU execution timeline.
- Context-switching overhead is not included.
- Multiple CPU cores and I/O blocking are not simulated.
- Process information and scheduling results are not saved or exported by the application.
- All four algorithms are executed together when the user clicks **Run All Algorithms**.

## Repository

GitHub: https://github.com/chrysaliafluerte-tech/CPU-SCHEDULING

