### 1. Assignment Summary

This implementation of the Readers-Writers Problem enforces writer precedence while evenly distributing readers across three file replicas.

The program indicates that:
-Readers cannot read if a writer is either active or waiting.
-Writers gain exclusive access to update all three replicas simultaneously.
-Reader load is balanced by assigning incoming readers to whichever replica currently has the fewest readers.

This approach ensures equitable access, effective resource usage, and prevents readers from being delayed when a writer is active.



### 2. Requirements

-Python 3.x

-Three text files (replicas0.txt, replicas1.txt, replicas2.txt) in the same directory as the program. The program will automatically create or append to them if they do not exist.



### 3. Execution Instructions

-Download or clone the project and unzip if necessary.

-Ensure you have Python 3.x installed.

-Open a terminal (or command prompt) in the project directory.

-Run the main file (python main.py)

-By default, the script spawns one writer thread (performing NUM_WRITES writes, default is 3) and multiple reader threads (NUM_READERS, default is 8). Readers are distributed across the three replicas to balance load, and writer priority is enforced so readers block if the writer is active or waiting.

-Observe the log messages printed to the console. You can also redirect them to a file:

python main.py > log.txt

-Inspect log.txt to see the detailed sequence of reads, writes, replica usage, and blocking behavior



### 4. Included Files

-main.py: Contains the synchronization logic, including reader and writer threads.

-replicas0.txt, replicas1.txt, replicas2.txt: The three file replicas to be read/written.

-log.txt: Contains detailed logs of reader and writer operations, including blocking, replica usage, and content snippets.

-README.md: This file.

-REPORT.md or REPORT.pdf: A brief explanation of the design, synchronization mechanism, and choices made for writer priority and load balancing.



### 5. Configuration Options

You can modify the settings at the beginning of main.py to adjust how threads run concurrently:

-NUM_READERS: Number of reader threads.

-NUM_WRITES: Number of times the writer will update all replicas.

-READER_ARRIVAL_DELAY_RANGE and READER_READ_TIME_RANGE: Adjust the arrival and reading duration for readers to control concurrency overlap.

-WRITER_SLEEP_RANGE: Adjust the sleep time between writer operations.

This helps simulate multiple load situations and evaluate the thread synchronization logic.



### 6. Debugging & Tips

-If you get a FileNotFoundError for any of the replica files, check that the program has permission to create or modify files in the directory.

-If the program finishes before all logs are generated, try increasing the readers’ reading duration or reducing the writer’s sleep time to allow more overlap.

-Make sure no other programs are accessing or locking the replica files at the same time, as this can prevent reading or writing properly.