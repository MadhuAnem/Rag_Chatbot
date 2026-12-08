import time
import os
from scripts.ingest_all import run_batch_ingestion

def watch_data_folder(interval_seconds: int = 30):
    print(f"--- Continuous Data Update Watcher Started (Interval: {interval_seconds}s) ---")
    seen_files = set()

    while True:
        current_files = set()
        for root, _, files in os.walk("data"):
            for f in files:
                current_files.add(os.path.join(root, f))

        new_files = current_files - seen_files
        if new_files:
            print(f"[UPDATE DETECTED] Found {len(new_files)} new files: {new_files}")
            run_batch_ingestion()
            seen_files = current_files

        time.sleep(interval_seconds)

if __name__ == "__main__":
    watch_data_folder()
