"""
STEP 1 — Preprocessing

Reads raw EDF files, creates sliding windows, saves per-patient cache.

Run:    python step1_preprocess.py
Output: cache/sub-XXX.npz
Next:   python step2_balance.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DATA_PATH, PATIENTS, CACHE_PATH
from preprocessing.preprocessing import process_and_cache_patient

def main():
    print("=" * 60)
    print("STEP 1 — Preprocessing")
    print("=" * 60)
    print(f"Patients : {PATIENTS}")
    print(f"Cache    : {CACHE_PATH}")

    succeeded, failed = [], []

    for patient_id in PATIENTS:
        print(f"\n── {patient_id} {'─' * 45}")
        try:
            process_and_cache_patient(DATA_PATH, patient_id)
            succeeded.append(patient_id)
        except Exception as e:
            print(f"  ERROR: {e}")
            failed.append(patient_id)

    print("\n" + "=" * 60)
    print("STEP 1 COMPLETE")
    print(f"  Succeeded : {succeeded}")
    print(f"  Failed    : {failed}")

    print("\nCached files:")
    for f in sorted(os.listdir(CACHE_PATH)):
        if f.endswith('.npz'):
            size_mb = os.path.getsize(os.path.join(CACHE_PATH, f)) / 1e6
            print(f"  {f}  ({size_mb:.1f} MB)")

    print("\nNext step: python step2_balance.py")


if __name__ == "__main__":
    main()