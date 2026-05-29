"""
STEP 1B — Per-Run Preprocessing for CNN-LSTM

Saves windows in strict temporal order, one file per run.
Never mixes runs together — sequences must not cross run boundaries.
Skips patients that already have a run cache folder.

Run:    python step1_preprocess_runs.py
Output: cache_runs/sub-XXX/run-XX.npz
Next:   python step2_sequence.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from config import (DATA_PATH, PATIENTS, RUN_CACHE_PATH,
                    PRE_SEIZURE_SECS, WINDOW_SIZE,
                    WINDOW_STEP, TARGET_SFREQ)
from preprocessing.preprocessing import process_run, get_run_number

def process_and_cache_patient_runs(data_path, patient_id):
    patient_dir   = os.path.join(RUN_CACHE_PATH, patient_id)
    patient_path  = os.path.join(data_path, patient_id)
    events_folder = os.path.join(patient_path, 'events')

    all_run_numbers = sorted([
        get_run_number(f)
        for f in os.listdir(events_folder)
        if f.endswith('.tsv') and get_run_number(f) != -1
    ])

    if not all_run_numbers:
        raise RuntimeError(f"No event files found for {patient_id}")

    os.makedirs(patient_dir, exist_ok=True)

    win_samples  = int(WINDOW_SIZE  * TARGET_SFREQ)
    step_samples = int(WINDOW_STEP  * TARGET_SFREQ)
    pre_sec      = PRE_SEIZURE_SECS  # 30 seconds

    succeeded = 0
    skipped   = 0

    for run_num in all_run_numbers:
        run_cache = os.path.join(patient_dir, f"run-{run_num:02d}.npz")

        if os.path.exists(run_cache):
            print(f"    run-{run_num:02d}: already cached")
            succeeded += 1
            continue

        try:
            result = process_run(patient_path, run_num)
            if result is None:
                print(f"    run-{run_num:02d}: SKIPPED — missing sensor")
                skipped += 1
                continue

            signal, seizure_intervals = result
            windows, labels = [], []
            sz = pre = n_win = 0

            # Extract windows in strict temporal order — NEVER shuffle
            for start in range(
                    0, signal.shape[1] - win_samples + 1, step_samples):
                end           = start + win_samples
                win_start_sec = start / TARGET_SFREQ
                win_end_sec   = end   / TARGET_SFREQ
                label         = 0

                if len(seizure_intervals) > 0:
                    is_seizure = np.any(
                        (seizure_intervals[:, 0] < win_end_sec) &
                        (seizure_intervals[:, 1] > win_start_sec)
                    )
                    is_pre = np.any(
                        (seizure_intervals[:, 0] - pre_sec < win_end_sec) &
                        (seizure_intervals[:, 0] > win_start_sec)
                    )
                    if is_seizure:
                        label = 2
                    elif is_pre:
                        label = 1

                windows.append(signal[:, start:end].astype(np.float32))
                labels.append(label)
                if label == 2: sz  += 1
                if label == 1: pre += 1
                n_win += 1

            del signal

            if not windows:
                print(f"    run-{run_num:02d}: SKIPPED — no windows")
                skipped += 1
                continue

            X = np.array(windows, dtype=np.float32)
            y = np.array(labels,  dtype=np.int64)

            np.savez_compressed(
                run_cache,
                X=X, y=y,
                patient_id=np.array([patient_id]),
                run_number=np.array([run_num])
            )

            print(f"    run-{run_num:02d}: {n_win:,} windows | "
                  f"seizure: {sz} | pre-seizure: {pre}"
                  f"{' ←' if sz > 0 else ''}")
            succeeded += 1

        except Exception as e:
            print(f"    run-{run_num:02d}: SKIPPED — {e}")
            skipped += 1

    total = len(all_run_numbers)
    print(f"  → {patient_id}: {succeeded}/{total} runs cached "
          f"({skipped} skipped)")
    return succeeded > 0


def main():
    print("=" * 60)
    print("STEP 1B — Per-Run Preprocessing for CNN-LSTM")
    print("=" * 60)
    print(f"Patients       : {len(PATIENTS)}")
    print(f"Run cache dir  : {RUN_CACHE_PATH}")
    print(f"Pre-seizure    : {PRE_SEIZURE_SECS} seconds before onset")

    os.makedirs(RUN_CACHE_PATH, exist_ok=True)

    succeeded, failed = [], []

    for patient_id in PATIENTS:
        print(f"\n── {patient_id} {'─' * 45}")
        try:
            ok = process_and_cache_patient_runs(DATA_PATH, patient_id)
            if ok:
                succeeded.append(patient_id)
            else:
                failed.append(patient_id)
        except Exception as e:
            print(f"  ERROR: {e}")
            failed.append(patient_id)

    print("\n" + "=" * 60)
    print("STEP 1B COMPLETE")
    print(f"  Succeeded : {len(succeeded)} patients")
    print(f"  Failed    : {len(failed)} patients")
    if failed:
        print(f"  Failed list: {failed}")
    print("\nNext step: python step2_sequence.py")


if __name__ == "__main__":
    main()