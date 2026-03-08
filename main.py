import threading
import time
import random

# --------------------------------------------
# Configuration
# --------------------------------------------
NUM_READERS = 8
NUM_WRITES = 3

READER_ARRIVAL_DELAY_RANGE = (0.1, 0.6)
READER_READ_TIME_RANGE = (1.0, 2.0)
WRITER_SLEEP_RANGE = (0.3, 0.8)

file_paths = ["replicas0.txt", "replicas1.txt", "replicas2.txt"]
log_file = "log.txt"

# --------------------------------------------
# Global Variables
# --------------------------------------------
mutex = threading.Lock()
canRead = threading.Condition(mutex)
canWrite = threading.Condition(mutex)

activeReaders = 0
writerActive = False
writerWaiting = False

readersInReplica = [0, 0, 0]

log_lock = threading.Lock()

# --------------------------------------------
# Logging Functions
# --------------------------------------------
def log(msg: str):
    with log_lock:
        with open(log_file, "a") as f:
            f.write(msg + "\n")


def log_state(operation_type=None, chosen_replica=None, read_content=None, new_content=None):

    with log_lock:
        with open(log_file, "a") as f:

            f.write("----- LOG ENTRY -----\n")

            if operation_type:
                f.write(f"Operation: {operation_type}\n")

            f.write(f"Writer Active: {writerActive}\n")
            f.write(f"Writer Waiting: {writerWaiting}\n")
            f.write(f"Active Readers: {activeReaders}\n")
            f.write(f"Readers in Replica: {readersInReplica}\n")

            if chosen_replica is not None:
                f.write(f"Reader used Replica: {file_paths[chosen_replica]}\n")

            if read_content is not None:
                snippet = read_content.replace('\n', ' ')
                f.write(f"Read Content Snippet: \"{snippet}...\"\n")

            if new_content is not None:
                snippet = new_content.replace('\n', ' ')
                f.write(f"New Content Snippet: \"{snippet}...\"\n")

            f.write("---------------------\n\n")

# --------------------------------------------
# Pick Replica (Load Balancing)
# --------------------------------------------
def pick_replica_for_reader():
    return min(range(3), key=lambda i: readersInReplica[i])

# --------------------------------------------
# Reader Synchronization
# --------------------------------------------
def start_read(reader_id):

    global activeReaders

    with mutex:

        while writerActive or writerWaiting:
            log(f"[Reader {reader_id}] Blocked (writerActive={writerActive}, writerWaiting={writerWaiting})")
            canRead.wait()

        activeReaders += 1
        log(f"[Reader {reader_id}] START reading (activeReaders={activeReaders})")


def end_read(reader_id):

    global activeReaders

    with mutex:

        activeReaders -= 1
        log(f"[Reader {reader_id}] END reading (activeReaders={activeReaders})")

        if activeReaders == 0:
            canWrite.notify()

# --------------------------------------------
# Reader Thread
# --------------------------------------------
def reader_thread(reader_id):

    time.sleep(random.uniform(*READER_ARRIVAL_DELAY_RANGE))

    start_read(reader_id)

    chosen_replica = pick_replica_for_reader()
    readersInReplica[chosen_replica] += 1

    file_name = file_paths[chosen_replica]

    try:
        with open(file_name, 'r') as f:
            content = f.read()

        time.sleep(random.uniform(*READER_READ_TIME_RANGE))

    except FileNotFoundError:
        content = "<FILE NOT FOUND>"

    log_state(
        operation_type="READ",
        chosen_replica=chosen_replica,
        read_content=content
    )

    readersInReplica[chosen_replica] -= 1

    end_read(reader_id)

# --------------------------------------------
# Writer Synchronization
# --------------------------------------------
def start_write():

    global writerActive, writerWaiting

    with mutex:

        writerWaiting = True
        log("[Writer] Attempting to start writing.")

        while writerActive or activeReaders > 0:
            log(f"[Writer] Waiting... (writerActive={writerActive}, activeReaders={activeReaders})")
            canWrite.wait()

        writerWaiting = False
        writerActive = True

        log("[Writer] START writing")


def end_write():

    global writerActive

    with mutex:

        writerActive = False
        log("[Writer] END writing")

        canRead.notify_all()
        canWrite.notify()

# --------------------------------------------
# Writer Thread
# --------------------------------------------
def writer_thread():

    for i in range(1, NUM_WRITES + 1):

        time.sleep(random.uniform(*WRITER_SLEEP_RANGE))

        start_write()

        timestamp = time.time()

        new_text = (
            f"\nWrite #{i} @ {time.ctime(timestamp)}\n"
            f"Random data = {random.randint(1000,9999)}\n"
        )

        for path in file_paths:
            with open(path, 'a') as f:
                f.write(new_text)

        log_state(
            operation_type=f"WRITE #{i}",
            new_content=new_text
        )

        end_write()

# --------------------------------------------
# Main
# --------------------------------------------
def main():

    # clear log file
    with open(log_file, "w") as f:
        f.write("=== Readers Writers Log ===\n\n")

    # ensure replica files exist
    for path in file_paths:
        with open(path, 'a'):
            pass

    # start writer thread
    w_thread = threading.Thread(target=writer_thread)
    w_thread.start()

    # start reader threads
    r_threads = []

    for i in range(NUM_READERS):
        t = threading.Thread(target=reader_thread, args=(i,))
        t.start()
        r_threads.append(t)

    # wait for readers
    for t in r_threads:
        t.join()

    # wait for writer
    w_thread.join()

    log("All readers and writer finished.")

if __name__ == "__main__":
    main()