"""
STEP 2B — Feature Extraction for Tree Models

Extracts features per patient and saves to disk immediately.
Never loads all patients into RAM at once.

Run:    python features/step2_features.py
Input:  cache/sub-XXX.npz
Output: pipeline/features/*.npz
Next:   python models/step3_train_xgboost.py
        python models/step3_train_svm.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
from numpy.fft import rfft
from config import (CACHE_PATH, PATIENTS, TARGET_SFREQ, FEATURES_DIR,
                    NORMAL_RATIO, VAL_RATIO, TEST_RATIO)

PATIENT_FEAT_DIR = os.path.join(FEATURES_DIR, "per_patient")


# ─── Feature extraction ───────────────────────────────────────────────────────

def make_freq_info(n_samples):
    """Precompute frequency array and band masks once."""
    nyquist   = TARGET_SFREQ / 2.0
    freqs     = np.linspace(0, nyquist, n_samples // 2 + 1)
    bands     = [(0.5, 5.0), (5.0, 15.0), (15.0, 30.0)]
    band_masks = [(freqs >= lo) & (freqs < hi) for lo, hi in bands]
    return freqs, band_masks


def extract_features_window(window, freqs, band_masks):
    """Extract 14 features per channel. window: (13, 128)"""
    features  = []
    n_samples = window.shape[1]

    for ch in range(window.shape[0]):
        sig = window[ch].astype(np.float64)

        mean_val = float(np.mean(sig))
        std_val  = float(np.std(sig))
        var_val  = float(np.var(sig))
        min_val  = float(np.min(sig))
        max_val  = float(np.max(sig))
        ptp_val  = max_val - min_val

        std_safe = std_val + 1e-8
        z        = (sig - mean_val) / std_safe
        skew_val = float(np.mean(z ** 3))
        kurt_val = float(np.mean(z ** 4) - 3)

        rms_val = float(np.sqrt(np.mean(sig ** 2)))
        zcr_val = float(np.sum(sig[:-1] * sig[1:] < 0) / n_samples)

        fft_pwr   = np.abs(rfft(sig)) ** 2
        total_pwr = np.sum(fft_pwr) + 1e-10

        band_energies = [float(np.sum(fft_pwr[m]) / total_pwr)
                         for m in band_masks]

        dom_freq = float(freqs[1:][np.argmax(fft_pwr[1:])]) \
                   if len(fft_pwr) > 1 else 0.0

        features.extend([
            mean_val, std_val, var_val, min_val, max_val,
            ptp_val, skew_val, kurt_val, rms_val, zcr_val,
            *band_energies, dom_freq
        ])

    return np.array(features, dtype=np.float32)


def extract_batch(X, freqs, band_masks):
    """Extract features for all windows in X. X: (n, 13, 128)"""
    n = len(X)
    print(f"    Extracting {n:,} windows...", flush=True)
    out = np.empty((n, X.shape[1] * 14), dtype=np.float32)
    for i in range(n):
        out[i] = extract_features_window(X[i], freqs, band_masks)
        if (i + 1) % 50000 == 0:
            print(f"      {i+1:,} / {n:,}", flush=True)
    print(f"    Done.")
    return out


# ─── Patient split ────────────────────────────────────────────────────────────

def get_patient_split():
    """
    Assign each patient to train/val/test.
    Uses same seed=42 as step2_balance.py.
    Returns dicts: {patient_id: 'train'|'val'|'test'}
    """
    # First pass — find which patients have seizures
    seizure_patients = []
    normal_patients  = []

    for pid in PATIENTS:
        cache_file = os.path.join(CACHE_PATH, f"{pid}.npz")
        if not os.path.exists(cache_file):
            continue
        data = np.load(cache_file, allow_pickle=True)
        y    = data['y']
        if (y == 2).any():
            seizure_patients.append(pid)
        else:
            normal_patients.append(pid)

    rng = np.random.default_rng(42)
    rng.shuffle(seizure_patients)
    rng.shuffle(normal_patients)

    n_test_sz  = max(1, int(len(seizure_patients) * TEST_RATIO))
    n_val_sz   = max(1, int(len(seizure_patients) * VAL_RATIO))
    n_test_nrm = max(1, int(len(normal_patients)  * TEST_RATIO))
    n_val_nrm  = max(1, int(len(normal_patients)  * VAL_RATIO))

    test_pids  = (seizure_patients[:n_test_sz] +
                  normal_patients[:n_test_nrm])
    val_pids   = (seizure_patients[n_test_sz:n_test_sz + n_val_sz] +
                  normal_patients[n_test_nrm:n_test_nrm + n_val_nrm])
    train_pids = (seizure_patients[n_test_sz + n_val_sz:] +
                  normal_patients[n_test_nrm + n_val_nrm:])

    print(f"  Train: {len(train_pids)} patients")
    print(f"  Val  : {len(val_pids)} patients")
    print(f"  Test : {len(test_pids)} patients → {sorted(test_pids)}")

    split = {}
    for pid in train_pids: split[pid] = 'train'
    for pid in val_pids:   split[pid] = 'val'
    for pid in test_pids:  split[pid] = 'test'
    return split


# ─── Balancing ────────────────────────────────────────────────────────────────

def balance_train(X, y, is_binary=False):
    """Undersample normal windows in train only."""
    seizure_idx = np.where(y == (1 if is_binary else 2))[0]
    normal_idx  = np.where(y == 0)[0]
    minority    = len(seizure_idx)

    if minority == 0:
        print("  WARNING: no seizure windows in train set")
        return X, y

    target_norm   = min(len(normal_idx), minority * NORMAL_RATIO)
    rng           = np.random.default_rng(42)
    chosen_normal = rng.choice(normal_idx, size=target_norm, replace=False)

    if is_binary:
        keep = np.concatenate([seizure_idx, chosen_normal])
    else:
        # 3-class: keep ALL seizure AND pre-seizure
        pre_idx = np.where(y == 1)[0]
        keep    = np.concatenate([seizure_idx, pre_idx, chosen_normal])

    rng.shuffle(keep)
    return X[keep], y[keep]


def to_binary(y):
    return np.where(y == 2, 1, 0).astype(np.int64)


# ─── Main ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print("STEP 2B — Feature Extraction for Tree Models")
    print("=" * 60)

    # Step 1 — determine patient split
    print("\nDetermining patient split...")
    split_map = get_patient_split()

    # Step 2 — extract and save per patient immediately
    os.makedirs(PATIENT_FEAT_DIR, exist_ok=True)

    freqs, band_masks = None, None

    for pid in PATIENTS:
        cache_file = os.path.join(CACHE_PATH, f"{pid}.npz")
        if not os.path.exists(cache_file):
            print(f"  {pid}: NOT FOUND — skipping")
            continue

        split = split_map.get(pid)
        if split is None:
            continue

        out_file = os.path.join(PATIENT_FEAT_DIR, f"{pid}.npz")
        if os.path.exists(out_file):
            print(f"  {pid}: features already extracted")
            continue

        print(f"\n  {pid} [{split}]")
        data = np.load(cache_file, allow_pickle=True)
        X, y = data['X'], data['y']

        print(f"    {len(y):,} windows | "
              f"normal: {int((y==0).sum()):,} | "
              f"pre-sz: {int((y==1).sum()):,} | "
              f"seizure: {int((y==2).sum()):,}")

        if freqs is None:
            freqs, band_masks = make_freq_info(X.shape[2])

        feat = extract_batch(X, freqs, band_masks)
        del X

        np.savez_compressed(out_file,
                            feat=feat, y=y,
                            split=np.array([split]),
                            patient_id=np.array([pid]))
        del feat, y

    # Step 3 — load per-patient features and assemble splits
    print("\nAssembling splits from per-patient features...")
    splits = {'train': [], 'val': [], 'test': []}
    labels = {'train': [], 'val': [], 'test': []}
    pids   = {'train': [], 'val': [], 'test': []}

    for pid in PATIENTS:
        out_file = os.path.join(PATIENT_FEAT_DIR, f"{pid}.npz")
        if not os.path.exists(out_file):
            continue
        data  = np.load(out_file, allow_pickle=True)
        sp    = str(data['split'][0])
        feat  = data['feat']
        y     = data['y']
        splits[sp].append(feat)
        labels[sp].append(y)
        pids[sp].extend([pid] * len(y))
        del feat, y

    X_train = np.vstack(splits['train'])
    y_train = np.concatenate(labels['train'])
    X_val   = np.vstack(splits['val'])
    y_val   = np.concatenate(labels['val'])
    X_test  = np.vstack(splits['test'])
    y_test  = np.concatenate(labels['test'])
    ids_test= np.array(pids['test'])

    del splits, labels, pids

    print(f"  Train: {len(y_train):,} | Val: {len(y_val):,} | "
          f"Test: {len(y_test):,}")

    # Step 4 — normalise using train stats only
    print("\nNormalising (train stats only)...")
    means = X_train.mean(axis=0)
    stds  = X_train.std(axis=0)
    stds  = np.where(stds < 1e-8, 1.0, stds)

    X_train = ((X_train - means) / stds).astype(np.float32)
    X_val   = ((X_val   - means) / stds).astype(np.float32)
    X_test  = ((X_test  - means) / stds).astype(np.float32)

    # Step 5 — balance and save 3-class
    print("\nBalancing 3-class train...")
    X_tr3, y_tr3 = balance_train(X_train, y_train, is_binary=False)
    print(f"  Train after balance: {len(y_tr3):,} | "
          f"normal: {int((y_tr3==0).sum()):,} | "
          f"pre-sz: {int((y_tr3==1).sum()):,} | "
          f"seizure: {int((y_tr3==2).sum()):,}")

    # Step 6 — balance and save binary
    print("\nBalancing binary train...")
    y_train_bin = to_binary(y_train)
    y_val_bin   = to_binary(y_val)
    y_test_bin  = to_binary(y_test)
    X_tr_bin, y_tr_bin = balance_train(X_train, y_train_bin, is_binary=True)
    print(f"  Train after balance: {len(y_tr_bin):,} | "
          f"normal: {int((y_tr_bin==0).sum()):,} | "
          f"seizure: {int((y_tr_bin==1).sum()):,}")

    # Save
    os.makedirs(FEATURES_DIR, exist_ok=True)
    print(f"\nSaving to {FEATURES_DIR}/...")

    np.savez_compressed(os.path.join(FEATURES_DIR, "train.npz"),
                        X=X_tr3, y=y_tr3)
    np.savez_compressed(os.path.join(FEATURES_DIR, "val.npz"),
                        X=X_val, y=y_val)
    np.savez_compressed(os.path.join(FEATURES_DIR, "test.npz"),
                        X=X_test, y=y_test, patient_ids=ids_test)

    np.savez_compressed(os.path.join(FEATURES_DIR, "train_binary.npz"),
                        X=X_tr_bin, y=y_tr_bin)
    np.savez_compressed(os.path.join(FEATURES_DIR, "val_binary.npz"),
                        X=X_val, y=y_val_bin)
    np.savez_compressed(os.path.join(FEATURES_DIR, "test_binary.npz"),
                        X=X_test, y=y_test_bin, patient_ids=ids_test)

    n_feat = X_tr3.shape[1]
    print(f"\nAll features saved.")
    print(f"  Feature vector size : {n_feat} per window")
    print(f"  3-class : train.npz, val.npz, test.npz")
    print(f"  Binary  : train_binary.npz, val_binary.npz, test_binary.npz")
    print("\nNext steps:")
    print("  python models/step3_train_xgboost.py")
    print("  python models/step3_train_svm.py")


if __name__ == "__main__":
    main()