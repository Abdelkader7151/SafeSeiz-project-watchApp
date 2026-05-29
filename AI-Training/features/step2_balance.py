"""
STEP 2 — Splitting, Balancing & Normalisation

Order of operations:
  1. Split by patient — no patient crosses splits
  2. Balance train set only — val/test keep natural distribution
  3. Compute normalisation stats from train only
  4. Apply normalisation to all splits

Run:    python step2_balance.py
Input:  cache/sub-XXX.npz
Output: pipeline/splits.npz + pipeline/norm_stats.npz
Next:   python step3_train_cnnlstm.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from config import (CACHE_PATH, SPLITS_PATH, NORM_STATS_PATH,
                    PATIENTS, TOTAL_CHANNELS,
                    NORMAL_RATIO, VAL_RATIO, TEST_RATIO)


def load_all_patients():
    all_X, all_y, all_ids = [], [], []

    print("Loading cached patients...")
    for patient_id in PATIENTS:
        cache_file = os.path.join(CACHE_PATH, f"{patient_id}.npz")
        if not os.path.exists(cache_file):
            print(f"  {patient_id}: NOT FOUND — run step1 first")
            continue

        data = np.load(cache_file, allow_pickle=True)
        X, y = data['X'], data['y']
        ids  = data['patient_ids'] if 'patient_ids' in data \
               else np.array([patient_id] * len(y))

        print(f"  {patient_id}: {len(y):,} windows | "
              f"normal: {int((y==0).sum()):,} | "
              f"pre-sz: {int((y==1).sum()):,} | "
              f"seizure: {int((y==2).sum()):,}")

        all_X.append(X)
        all_y.append(y)
        all_ids.append(ids)
        del X, y, ids

    if not all_X:
        raise RuntimeError("No cached data found. Run step1_preprocess.py first.")

    return (np.vstack(all_X),
            np.concatenate(all_y),
            np.concatenate(all_ids))


def patient_aware_split(X, y, patient_ids):
    """
    Split patients into train/val/test with no patient crossing splits.
    Seizure patients are distributed proportionally across all splits.
    """
    unique_patients  = np.unique(patient_ids)
    rng              = np.random.default_rng(42)
    seizure_patients = []
    normal_patients  = []

    for pid in unique_patients:
        mask = patient_ids == pid
        if (y[mask] == 2).any():
            seizure_patients.append(pid)
        else:
            normal_patients.append(pid)

    print(f"\nPatients with seizures    : {len(seizure_patients)}")
    print(f"Patients without seizures : {len(normal_patients)}")

    rng.shuffle(seizure_patients)
    rng.shuffle(normal_patients)

    n_test_sz  = max(1, int(len(seizure_patients) * TEST_RATIO))
    n_val_sz   = max(1, int(len(seizure_patients) * VAL_RATIO))
    n_test_nrm = max(1, int(len(normal_patients)  * TEST_RATIO))
    n_val_nrm  = max(1, int(len(normal_patients)  * VAL_RATIO))

    test_patients  = list(seizure_patients[:n_test_sz])
    val_patients   = list(seizure_patients[n_test_sz:n_test_sz + n_val_sz])
    train_patients = list(seizure_patients[n_test_sz + n_val_sz:])
    test_patients  += list(normal_patients[:n_test_nrm])
    val_patients   += list(normal_patients[n_test_nrm:n_test_nrm + n_val_nrm])
    train_patients += list(normal_patients[n_test_nrm + n_val_nrm:])

    print(f"\nPatient split:")
    print(f"  Train : {sorted(train_patients)}")
    print(f"  Val   : {sorted(val_patients)}")
    print(f"  Test  : {sorted(test_patients)}")

    train_mask = np.isin(patient_ids, train_patients)
    val_mask   = np.isin(patient_ids, val_patients)
    test_mask  = np.isin(patient_ids, test_patients)

    return (X[train_mask], y[train_mask],
            X[val_mask],   y[val_mask],
            X[test_mask],  y[test_mask],
            patient_ids[test_mask])


def balance_train(X, y):
    """
    Undersample normal windows in the training set only.
    Keeps all seizure and pre-seizure windows.
    """
    seizure_idx = np.where(y == 2)[0]
    pre_idx     = np.where(y == 1)[0]
    normal_idx  = np.where(y == 0)[0]

    if len(seizure_idx) == 0:
        print("  WARNING: no seizure windows in train set")
        return X, y

    target_norm   = min(len(normal_idx), len(seizure_idx) * NORMAL_RATIO)
    rng           = np.random.default_rng(42)
    chosen_normal = rng.choice(normal_idx, size=target_norm, replace=False)
    keep          = np.concatenate([seizure_idx, pre_idx, chosen_normal])
    rng.shuffle(keep)
    return X[keep], y[keep]


def compute_norm_stats(X_train):
    """
    Per-channel mean and std computed from training data only.
    X_train shape: (n_windows, n_channels, time_steps)
    """
    n_windows, n_channels, time_steps = X_train.shape
    X_flat = X_train.transpose(1, 0, 2).reshape(n_channels, -1)
    means  = X_flat.mean(axis=1)
    stds   = X_flat.std(axis=1)
    stds   = np.where(stds < 1e-8, 1.0, stds)
    return means.astype(np.float32), stds.astype(np.float32)


def apply_normalisation(X, means, stds):
    """Z-score normalisation using precomputed train stats."""
    return ((X - means.reshape(1, -1, 1)) /
            stds.reshape(1, -1, 1)).astype(np.float32)


def print_split_stats(name, y):
    print(f"  {name:6}: {len(y):,} windows | "
          f"normal: {int((y==0).sum()):,} ({100*(y==0).mean():.1f}%) | "
          f"pre-sz: {int((y==1).sum()):,} ({100*(y==1).mean():.1f}%) | "
          f"seizure: {int((y==2).sum()):,} ({100*(y==2).mean():.1f}%)")


def main():
    print("=" * 60)
    print("STEP 2 — Splitting, Balancing & Normalisation")
    print("=" * 60)

    X, y, patient_ids = load_all_patients()
    print(f"\nTotal loaded: {len(y):,} windows from "
          f"{len(np.unique(patient_ids))} patients")

    # 1. Split by patient
    print("\nStep 1: Patient-aware split...")
    X_train, y_train, X_val, y_val, X_test, y_test, patient_ids_test = \
        patient_aware_split(X, y, patient_ids)
    del X, y, patient_ids

    print("\nNatural distribution before balancing:")
    print_split_stats("Train", y_train)
    print_split_stats("Val",   y_val)
    print_split_stats("Test",  y_test)

    # 2. Balance train only
    print(f"\nStep 2: Balancing train (ratio 1:{NORMAL_RATIO})...")
    X_train, y_train = balance_train(X_train, y_train)
    print_split_stats("Train", y_train)
    print("  Val and test unchanged ↑")

    # 3. Normalisation stats from train only
    print("\nStep 3: Computing normalisation stats from train...")
    means, stds = compute_norm_stats(X_train)
    channel_names = ['ECG'] + [f'MOV-{i}' for i in range(12)]
    for i, name in enumerate(channel_names):
        print(f"  {name:6}: mean={means[i]:>10.6f}  std={stds[i]:>10.6f}")

    # 4. Apply normalisation to all splits
    print("\nStep 4: Applying normalisation...")
    X_train = apply_normalisation(X_train, means, stds)
    X_val   = apply_normalisation(X_val,   means, stds)
    X_test  = apply_normalisation(X_test,  means, stds)

    flat = X_train.transpose(1, 0, 2).reshape(TOTAL_CHANNELS, -1)
    print(f"  Train means after norm (should be ~0): "
          f"{flat.mean(axis=1)[:3].round(4)}")
    print(f"  Train stds  after norm (should be ~1): "
          f"{flat.std(axis=1)[:3].round(4)}")

    # Save
    os.makedirs(os.path.dirname(SPLITS_PATH), exist_ok=True)

    print(f"\nSaving splits → {SPLITS_PATH}...")
    np.savez_compressed(
        SPLITS_PATH,
        X_train=X_train,          y_train=y_train,
        X_val=X_val,              y_val=y_val,
        X_test=X_test,            y_test=y_test,
        patient_ids_test=patient_ids_test
    )

    print(f"Saving norm stats → {NORM_STATS_PATH}...")
    np.savez(NORM_STATS_PATH,
             means=means, stds=stds,
             channel_names=np.array(channel_names))

    print(f"\nSaved:")
    print(f"  {SPLITS_PATH}     "
          f"({os.path.getsize(SPLITS_PATH)/1e6:.1f} MB)")
    print(f"  {NORM_STATS_PATH} "
          f"({os.path.getsize(NORM_STATS_PATH)/1e6:.3f} MB)")

    print("\nFinal split summary:")
    print_split_stats("Train", y_train)
    print_split_stats("Val",   y_val)
    print_split_stats("Test",  y_test)
    print("\nNext step: python step3_train_cnnlstm.py")


if __name__ == "__main__":
    main()