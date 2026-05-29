"""
STEP 4 — SVM Evaluation (Binary)

Evaluates the binary SVM model with clinically meaningful metrics.
Includes per-patient breakdown.

Run:    python step4_evaluate_svm.py
Input:  pipeline/svm_model.joblib
        pipeline/svm_scaler.joblib
        pipeline/features/test_binary.npz
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import joblib
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, precision_recall_curve, auc
)
import os
from config import (FEATURES_DIR, SVM_MODEL_PATH, SVM_SCALER_PATH, WINDOW_STEP)


def load_test():
    data = np.load(
        os.path.join(FEATURES_DIR, "test_binary.npz"),
        allow_pickle=True
    )
    return data['X'], data['y'], data['patient_ids']


def print_section(title):
    print(f"\n── {title} {'─' * (55 - len(title))}")


def main():
    print("=" * 60)
    print("STEP 4 — SVM Evaluation (Binary)")
    print("=" * 60)

    X_test, y_test, patient_ids = load_test()
    print(f"\nTest set: {len(y_test):,} windows")
    print(f"  Normal  : {int((y_test==0).sum()):,} "
          f"({100*(y_test==0).mean():.1f}%)")
    print(f"  Seizure : {int((y_test==1).sum()):,} "
          f"({100*(y_test==1).mean():.1f}%)")
    print("\nNote: Pre-seizure windows are counted as normal here.")

    model  = joblib.load(SVM_MODEL_PATH)
    scaler = joblib.load(SVM_SCALER_PATH)
    print(f"\nModel loaded from  {SVM_MODEL_PATH}")
    print(f"Scaler loaded from {SVM_SCALER_PATH}")

    X_scaled = scaler.transform(X_test)
    y_pred   = model.predict(X_scaled)
    y_prob   = model.predict_proba(X_scaled)

    print_section("Classification Report")
    print("  Primary metrics: precision, recall, F1 per class")
    print("  Accuracy is misleading on imbalanced data.\n")
    print(classification_report(
        y_test, y_pred,
        target_names=["Normal", "Seizure"],
        zero_division=0,
        digits=4
    ))

    print_section("Confusion Matrix")
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    print(f"  {'':10} {'Normal':>8} {'Seizure':>8}")
    print(f"  {'Normal':10} {tn:>8,} {fp:>8,}")
    print(f"  {'Seizure':10} {fn:>8,} {tp:>8,}")

    print_section("Seizure Detection Summary")
    total_sz = int((y_test == 1).sum())
    print(f"  Total seizure windows : {total_sz:,}")
    print(f"  Caught                : {tp:,} "
          f"({100*tp/max(total_sz,1):.1f}%)")
    print(f"  Missed                : {fn:,} "
          f"({100*fn/max(total_sz,1):.1f}%)")

    print_section("PR-AUC (primary metric for imbalanced data)")
    try:
        precision, recall, _ = precision_recall_curve(y_test, y_prob[:, 1])
        pr_auc = auc(recall, precision)
        print(f"  Seizure PR-AUC : {pr_auc:.4f}")
    except Exception as e:
        print(f"  PR-AUC: N/A ({e})")

    print_section("ROC-AUC (secondary metric)")
    try:
        roc = roc_auc_score(y_test, y_prob[:, 1])
        print(f"  ROC-AUC : {roc:.4f}")
        print("  Note: ROC-AUC is optimistic on imbalanced data.")
    except Exception as e:
        print(f"  ROC-AUC: N/A ({e})")

    print_section("False Alarm Rate (clinical metric)")
    total_normal_sec   = int((y_test == 0).sum()) * WINDOW_STEP
    total_normal_hours = total_normal_sec / 3600.0
    fa_rate = fp / max(total_normal_hours, 1e-6)
    print(f"  Normal recording hours : {total_normal_hours:.1f} hrs")
    print(f"  False alarms           : {fp:,}")
    print(f"  False alarms per hour  : {fa_rate:.2f}")
    print(f"  Clinical target        : < 1 per hour")
    print(f"  Status                 : "
          f"{'PASS ✓' if fa_rate < 1.0 else 'FAIL ✗'}")

    print_section("Per-Patient Breakdown")
    print(f"  {'Patient':12} {'Windows':>8} "
          f"{'Seizure recall':>15} "
          f"{'False alarms/hr':>16} "
          f"{'PR-AUC':>8}")
    print("  " + "-" * 65)

    for pid in sorted(np.unique(patient_ids)):
        mask   = patient_ids == pid
        X_pat  = scaler.transform(X_test[mask])
        y_pat  = y_test[mask]

        if len(y_pat) == 0:
            continue

        pred_pat = model.predict(X_pat)
        prob_pat = model.predict_proba(X_pat)

        sz_mask    = y_pat == 1
        n_sz       = sz_mask.sum()
        caught     = int(((pred_pat == 1) & sz_mask).sum())
        recall     = caught / max(n_sz, 1)

        n_norm_sec = int((y_pat == 0).sum()) * WINDOW_STEP
        n_norm_hrs = n_norm_sec / 3600.0
        fp_pat     = int(((pred_pat == 1) & (y_pat == 0)).sum())
        fa_rate_p  = fp_pat / max(n_norm_hrs, 1e-6)

        try:
            p, r, _ = precision_recall_curve(y_pat, prob_pat[:, 1])
            pr_p = auc(r, p)
        except Exception:
            pr_p = float('nan')

        print(f"  {pid:12} {len(y_pat):>8,} "
              f"{recall:>15.3f} "
              f"{fa_rate_p:>16.2f} "
              f"{pr_p:>8.4f}")

    print("\n" + "=" * 60)
    print("SVM EVALUATION COMPLETE")
    print("=" * 60)
    print("\nCompare these results with:")
    print("  python step4_evaluate_xgboost.py  (XGBoost)")
    print("  python step4_evaluate_cnnlstm.py  (CNN-LSTM)")


if __name__ == "__main__":
    main()