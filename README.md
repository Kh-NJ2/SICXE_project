# SIC/XE Two-Pass Assembler

This project is a two-pass assembler for the SIC/XE computer, written in Python. It reads an assembly source file and converts it into object code.

## Project Files

- **`main.py`**: The main script that runs the assembler.
- **`converter.py`**: Contains the table of operation codes (OPTAB).
- **`registers_Table.py`**: Holds the register numbers.
- **`inSICXE.txt`**: The input file with the assembly code.
- **`output.txt`**: The generated output file, showing each instruction with its address and object code.
- **`HTE.txt`**: The final object file, ready to be used by a loader.

## How to Run

1.  Run the main script from your terminal:

    ```bash
    python main.py
    ```

2.  The program will automatically read `inSICXE.txt` and create the `output.txt` and `HTE.txt` files with the results.
