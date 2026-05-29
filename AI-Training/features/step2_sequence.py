"""
STEP 2C — Sequence Building for CNN-LSTM

Loads per-run cache files in temporal order.
Builds 60-window sequences that NEVER cross run boundaries.
Splits by patient before building sequences.
Balances at sequence level — train only.
Normalises from train sequences only.

Run:    python step2_sequence.py
Input:  cache_runs/sub-XXX/run-XX.npz
Output: pipeline/sequences_splits.npz
        pipeline/sequences_norm_stats.npz
Next:   python step3_train_cnnlstm.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from config import (RUN_CACHE_PATH, CNNLSTM_SPLITS_PATH,
                    CNNLSTM_NORM_PATH, PATIENTS,
                    SEQ_LEN, SEQ_STRIDE_TRAIN,
                    TOTAL_CHANNELS, VAL_RATIO,
                    TEST_RATIO, NORMAL_RATIO)

TIME_STEPS = 128  # 2 seconds × 64 Hz


def load_patient_runs(patient_id):
    """Load all runs for one patient in temporal order."""
    patient_dir = os.path.join(RUN_CACHE_PATH, patient_id)
    if not os.path.exists(patient_dir):
        return []

    runs = []
    for fname in sorted(os.listdir(patient_dir)):
        if not fname.endswith('.npz'):
            continue
        data = np.load(os.path.join(patient_dir, fname))
        runs.append({
            'X':          data['X'],
            'y':          data['y'],
            'patient_id': str(data['patient_id'][0]),
            'run_number': int(data['run_number'][0])
        })
    return runs


def patient_aware_split(all_patients_runs, y_by_patient):
    """Split patients into train/val/test with no crossing."""
    rng              = np.random.default_rng(42)
    seizure_patients = []
    normal_patients  = []

    for pid, runs in all_patients_runs.items():
        has_seizure = any((run['y'] == 2).any() for run in runs)
        if has_seizure:
            seizure_patients.append(pid)
        else:
            normal_patients.append(pid)

    print(f"  Patients with seizures    : {len(seizure_patients)}")
    print(f"  Patients without seizures : {len(normal_patients)}")

    rng.shuffle(seizure_patients)
    rng.shuffle(normal_patients)

    n_test_sz  = max(1, int(len(seizure_patients) * TEST_RATIO))
    n_val_sz   = max(1, int(len(seizure_patients) * VAL_RATIO))
    n_test_nrm = max(1, int(len(normal_patients)  * TEST_RATIO))
    n_val_nrm  = max(1, int(len(normal_patients)  * VAL_RATIO))

    test_patients  = seizure_patients[:n_test_sz]
    val_patients   = seizure_patients[n_test_sz:n_test_sz + n_val_sz]
    train_patients = seizure_patients[n_test_sz + n_val_sz:]
    test_patients  += normal_patients[:n_test_nrm]
    val_patients   += normal_patients[n_test_nrm:n_test_nrm + n_val_nrm]
    train_patients += normal_patients[n_test_nrm + n_val_nrm:]

    print(f"\n  Train : {len(train_patients)} patients")
    print(f"  Val   : {len(val_patients)} patients")
    print(f"  Test  : {sorted(test_patients)}")

    return set(train_patients), set(val_patients), set(test_patients)


def build_sequences_from_run(X_run, y_run, stride):
    """
    Build sequences from one run in temporal order.
    Sequences never cross run boundaries.
    X_run: (n_windows, 13, 128)
    y_run: (n_windows,)
    Returns list of sequences and their labels.
    """
    sequences, labels = [], []
    n = len(y_run)

    for start in range(0, n - SEQ_LEN + 1, stride):
        end   = start + SEQ_LEN
        seq   = X_run[start:end]     # (60, 13, 128)
        label = int(y_run[end - 1])  # label of final window
        sequences.append(seq)
        labels.append(label)

    return sequences, labels


def build_split_sequences(patient_ids_set, all_patients_runs, stride):
    """Build all sequences for a set of patients."""
    all_X, all_y, all_pids = [], [], []

    for pid in sorted(patient_ids_set):
        runs = all_patients_runs.get(pid, [])
        for run in runs:
            seqs, labs = build_sequences_from_run(
                run['X'], run['y'], stride
            )
            all_X.extend(seqs)
            all_y.extend(labs)
            all_pids.extend([pid] * len(labs))

    if not all_X:
        empty = np.empty(
            (0, SEQ_LEN, TOTAL_CHANNELS, TIME_STEPS), dtype=np.float32
        )
        return empty, np.empty(0, dtype=np.int64), np.empty(0, dtype=object)

    return (np.array(all_X,   dtype=np.float32),
            np.array(all_y,   dtype=np.int64),
            np.array(all_pids))


def balance_sequences(X, y):
    """Undersample normal sequences. Keep all seizure + pre-seizure."""
    seizure_idx = np.where(y == 2)[0]
    pre_idx     = np.where(y == 1)[0]
    normal_idx  = np.where(y == 0)[0]

    if len(seizure_idx) == 0:
        print("  WARNING: no seizure sequences in train set")
        return X, y

    target_norm   = min(len(normal_idx),
                        len(seizure_idx) * NORMAL_RATIO)
    rng           = np.random.default_rng(42)
    chosen_normal = rng.choice(normal_idx, size=target_norm, replace=False)
    keep          = np.concatenate([seizure_idx, pre_idx, chosen_normal])
    rng.shuffle(keep)
    return X[keep], y[keep]


def compute_norm_stats(X_train):
    """
    Per-channel mean and std from training sequences only.
    X_train: (n_seq, SEQ_LEN, n_channels, time_steps)
    Returns means, stds of shape (n_channels,)
    """
    n_seq, seq_len, n_ch, time_steps = X_train.shape
    X_flat = X_train.transpose(2, 0, 1, 3).reshape(n_ch, -1)
    means  = X_flat.mean(axis=1)
    stds   = X_flat.std(axis=1)
    stds   = np.where(stds < 1e-8, 1.0, stds)
    return means.astype(np.float32), stds.astype(np.float32)


def apply_norm(X, means, stds):
    """Apply normalisation. X: (n_seq, SEQ_LEN, n_channels, time_steps)"""
    m = means.reshape(1, 1, -1, 1)
    s = stds.reshape(1, 1, -1, 1)
    return ((X - m) / s).astype(np.float32)


def print_stats(name, y):
    print(f"  {name:6}: {len(y):,} sequences | "
          f"normal: {int((y==0).sum()):,} ({100*(y==0).mean():.1f}%) | "
          f"pre-sz: {int((y==1).sum()):,} ({100*(y==1).mean():.1f}%) | "
          f"seizure: {int((y==2).sum()):,} ({100*(y==2).mean():.1f}%)")


def main():
    print("=" * 60)
    print("STEP 2C — Sequence Building for CNN-LSTM")
    print("=" * 60)
    print(f"Sequence length  : {SEQ_LEN} windows ({SEQ_LEN} seconds)")
    print(f"Training stride  : {SEQ_STRIDE_TRAIN} seconds")
    print(f"Normal ratio     : 1:{NORMAL_RATIO}")

    # Load all patient runs
    print("\nLoading per-run cache files...")
    all_patients_runs = {}
    for patient_id in PATIENTS:
        runs = load_patient_runs(patient_id)
        if runs:
            all_patients_runs[patient_id] = runs
            total_windows = sum(len(r['y']) for r in runs)
            print(f"  {patient_id}: {len(runs)} runs, "
                  f"{total_windows:,} windows")
        else:
            print(f"  {patient_id}: NOT FOUND — "
                  f"run step1_preprocess_runs.py first")

    if not all_patients_runs:
        raise RuntimeError(
            "No run cache files found. "
            "Run step1_preprocess_runs.py first."
        )

    # Split patients
    print("\nSplitting patients...")
    train_pids, val_pids, test_pids = patient_aware_split(
        all_patients_runs, None
    )

    # Build sequences
    # Train uses stride=SEQ_STRIDE_TRAIN, val/test use stride=1
    print(f"\nBuilding train sequences (stride={SEQ_STRIDE_TRAIN})...")
    X_train, y_train, _ = build_split_sequences(
        train_pids, all_patients_runs, SEQ_STRIDE_TRAIN
    )
    print(f"  Raw train: {len(y_train):,} sequences")

    print("Building val sequences (stride=1)...")
    X_val, y_val, _ = build_split_sequences(
        val_pids, all_patients_runs, 1
    )

    print("Building test sequences (stride=1)...")
    X_test, y_test, pids_test = build_split_sequences(
        test_pids, all_patients_runs, 1
    )

    print("\nNatural distribution before balancing:")
    print_stats("Train", y_train)
    print_stats("Val",   y_val)
    print_stats("Test",  y_test)

    # Balance train only
    print(f"\nBalancing train (ratio 1:{NORMAL_RATIO})...")
    X_train, y_train = balance_sequences(X_train, y_train)

    print("\nAfter balancing:")
    print_stats("Train", y_train)
    print("  Val and test unchanged ↑")

    # Normalise from train only
    print("\nComputing normalisation from train sequences...")
    means, stds = compute_norm_stats(X_train)
    channel_names = ['ECG'] + [f'MOV-{i}' for i in range(12)]
    for i, name in enumerate(channel_names):
        print(f"  {name:6}: mean={means[i]:>10.6f}  "
              f"std={stds[i]:>10.6f}")

    print("\nApplying normalisation...")
    X_train = apply_norm(X_train, means, stds)
    X_val   = apply_norm(X_val,   means, stds)
    X_test  = apply_norm(X_test,  means, stds)

    # Save
    os.makedirs(os.path.dirname(CNNLSTM_SPLITS_PATH), exist_ok=True)

    print(f"\nSaving sequences → {CNNLSTM_SPLITS_PATH}...")
    np.savez_compressed(
        CNNLSTM_SPLITS_PATH,
        X_train=X_train, y_train=y_train,
        X_val=X_val,     y_val=y_val,
        X_test=X_test,   y_test=y_test,
        patient_ids_test=pids_test
    )

    print(f"Saving norm stats → {CNNLSTM_NORM_PATH}...")
    np.savez(
        CNNLSTM_NORM_PATH,
        means=means, stds=stds,
        channel_names=np.array(channel_names)
    )

    splits_mb = os.path.getsize(CNNLSTM_SPLITS_PATH) / 1e6
    print(f"\nSaved: {CNNLSTM_SPLITS_PATH} ({splits_mb:.1f} MB)")

    print("\nFinal summary:")
    print_stats("Train", y_train)
    print_stats("Val",   y_val)
    print_stats("Test",  y_test)
    print(f"\nSequence shape: {X_train.shape[1:]} "
          f"(60 windows, 13 channels, 128 samples)")
    print("\nNext step: python step3_train_cnnlstm.py")


if __name__ == "__main__":
    main()