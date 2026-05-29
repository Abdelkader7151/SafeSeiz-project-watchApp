"""
STEP 3 — SVM Training (Binary)

Trains a binary SVM: seizure vs normal.
Pre-seizure windows are treated as normal for SVM
because SVM cannot reliably detect subtle pre-seizure signal changes
from handcrafted features at 64 Hz.

This gives the strongest possible SVM performance on seizure detection.
Pre-seizure prediction is handled by CNN-LSTM instead.

Run:    python step3_train_svm.py
Input:  pipeline/features/train_binary.npz
        pipeline/features/val_binary.npz
        pipeline/features/test_binary.npz
Output: pipeline/svm_model.joblib
        pipeline/svm_scaler.joblib
Next:   python step4_evaluate_svm.py
"""


import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import joblib
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, precision_recall_curve, auc
)
from config import FEATURES_DIR, SVM_MODEL_PATH, SVM_SCALER_PATH

# Cap training size — SVM scales poorly with large datasets
MAX_TRAIN = 50000


def load_features(split):
    path = os.path.join(FEATURES_DIR, f"{split}_binary.npz")
    data = np.load(path, allow_pickle=True)
    return data['X'], data['y']


def cap_training_size(X, y):
    """Keep all seizure windows, sample normal to cap total at MAX_TRAIN."""
    seizure_idx = np.where(y == 1)[0]
    normal_idx  = np.where(y == 0)[0]
    n_seizure   = len(seizure_idx)

    max_normal = MAX_TRAIN - n_seizure
    if len(normal_idx) > max_normal:
        rng        = np.random.default_rng(42)
        normal_idx = rng.choice(normal_idx, size=max_normal, replace=False)
        print(f"  Capped normal windows to {max_normal:,} "
              f"(kept all {n_seizure:,} seizure windows)")

    keep = np.concatenate([seizure_idx, normal_idx])
    np.random.default_rng(42).shuffle(keep)
    return X[keep], y[keep]


def print_results(y_true, y_pred, y_prob, split_name):
    print(f"\n── {split_name} Results ──────────────────────────────────────")
    print(classification_report(
        y_true, y_pred,
        target_names=["Normal", "Seizure"],
        zero_division=0,
        digits=4
    ))

    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = cm.ravel()
    print(f"Confusion matrix:")
    print(f"  {'':10} {'Normal':>8} {'Seizure':>8}")
    print(f"  {'Normal':10} {tn:>8} {fp:>8}")
    print(f"  {'Seizure':10} {fn:>8} {tp:>8}")

    total_sz = int((y_true == 1).sum())
    print(f"\nSeizure detection:")
    print(f"  Total seizure windows : {total_sz:,}")
    print(f"  Caught                : {tp:,} "
          f"({100*tp/max(total_sz,1):.1f}%)")
    print(f"  Missed                : {fn:,} "
          f"({100*fn/max(total_sz,1):.1f}%)")
    print(f"  False alarms          : {fp:,}")

    total_normal_sec   = int((y_true == 0).sum())
    total_normal_hours = total_normal_sec / 3600.0
    fa_rate = fp / max(total_normal_hours, 1e-6)
    print(f"  False alarm rate      : {fa_rate:.2f} per hour")
    print(f"  Clinical target       : < 1 per hour")
    print(f"  Status                : "
          f"{'PASS ✓' if fa_rate < 1.0 else 'FAIL ✗'}")

    try:
        precision, recall, _ = precision_recall_curve(y_true, y_prob[:, 1])
        pr_auc = auc(recall, precision)
        print(f"\nPR-AUC (seizure)  : {pr_auc:.4f}")
    except Exception:
        pass

    try:
        roc = roc_auc_score(y_true, y_prob[:, 1])
        print(f"ROC-AUC           : {roc:.4f}")
    except Exception:
        pass


def main():
    print("=" * 60)
    print("STEP 3 — SVM Training (Binary: Normal vs Seizure)")
    print("=" * 60)
    print("Note: Pre-seizure class merged into normal.")
    print("      SVM provides seizure detection only — no prediction.")

    print("\nLoading binary features...")
    X_train, y_train = load_features("train")
    X_val,   y_val   = load_features("val")
    X_test,  y_test  = load_features("test")

    print(f"  Train: {X_train.shape} | "
          f"seizure: {int((y_train==1).sum()):,} | "
          f"normal: {int((y_train==0).sum()):,}")
    print(f"  Val  : {X_val.shape}")
    print(f"  Test : {X_test.shape}")

    if len(y_train) > MAX_TRAIN:
        print(f"\nCapping training to {MAX_TRAIN:,} windows for SVM...")
        X_train, y_train = cap_training_size(X_train, y_train)
        print(f"  Final train size: {len(y_train):,}")

    print("\nScaling features...")
    scaler  = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_val   = scaler.transform(X_val)
    X_test  = scaler.transform(X_test)

    n_normal  = int((y_train == 0).sum())
    n_seizure = int((y_train == 1).sum())
    weights   = {0: 1.0, 1: n_normal / max(n_seizure, 1)}
    print(f"\nClass weights: normal=1.0, seizure={weights[1]:.1f}")

    print(f"\nTraining binary SVM...")
    print(f"  Kernel     : RBF")
    print(f"  C          : 10.0")
    print(f"  Train size : {len(y_train):,} windows")
    print(f"  This may take 10-30 minutes...")

    model = SVC(
        kernel       = 'rbf',
        C            = 10.0,
        gamma        = 'scale',
        class_weight = weights,
        probability  = True,
        random_state = 42,
        verbose      = True,
    )
    model.fit(X_train, y_train)
    print("Training complete.")

    val_pred  = model.predict(X_val)
    val_prob  = model.predict_proba(X_val)
    test_pred = model.predict(X_test)
    test_prob = model.predict_proba(X_test)

    print_results(y_val,  val_pred,  val_prob,  "Validation")
    print_results(y_test, test_pred, test_prob, "Test")

    joblib.dump(model,  SVM_MODEL_PATH)
    joblib.dump(scaler, SVM_SCALER_PATH)

    size_mb = os.path.getsize(SVM_MODEL_PATH) / 1e6
    print(f"\nModel  saved → {SVM_MODEL_PATH}  ({size_mb:.1f} MB)")
    print(f"Scaler saved → {SVM_SCALER_PATH}")
    print("\nNote: Load both model AND scaler for inference.")
    print("\nNext step: python step4_evaluate_svm.py")


if __name__ == "__main__":
    main()