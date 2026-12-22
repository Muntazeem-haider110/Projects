# ER Management System (Max Heap)

An emergency room queue written in Python, with a desktop GUI and a command-line version. Critical (P1) patients are treated before less urgent (P2) ones.

## Screenshots

Four patients waiting:

![Queue with four waiting patients](gui-queue.png)

After treating the next patient:

![Queue after one patient is treated](gui-after-treatment.png)

## Features

- Admit patients using 12 preset conditions, each mapped to P1 or P2
- Treat or view the next patient
- Same-priority patients are served in arrival order
- Admissions and treatments are logged to `history.txt`
- GUI shows the heap tree, serving order and P1/P2 counts
- Command-line version can display the top K patients and run test cases

## How it works

The queue is a max heap implemented from scratch, without `heapq`. Admitting and treating take O(log n) time, and viewing the next patient takes O(1).

## How to run

You need Python 3.6 or newer with Tkinter. No third-party packages are required.

```bash
python main_gui.py   # GUI
python main.py       # command line
```

## Limitations

- The queue is not restored after the program closes
- Patient IDs restart after a reset, so IDs can repeat in the history log

## Team

L2 - Group 5
