"""
STEP 4 — XGBoost Evaluation (3-class)

Evaluates XGBoost with clinically meaningful metrics.
3-class: normal, pre-seizure, seizure.

Run:    python step4_evaluate_xgboost.py
Input:  pipeline/xgboost_model.json
        pipeline/features/test.npz
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import xgboost as xgb
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, precision_recall_curve, auc
)
from config import WINDOW_STEP, FEATURES_DIR, XGB_MODEL_PATH

CLASS_NAMES = ["Normal", "Pre-seizure", "Seizure"]


def print_section(title):
    print(f"\n── {title} {'─' * (55 - len(title))}")


def pr_auc_for_class(y_true, y_prob, class_idx):
    binary = (y_true == class_idx).astype(int)
    p, r, _ = precision_recall_curve(binary, y_prob[:, class_idx])
    return auc(r, p)


def false_alarm_rate(y_true, y_pred):
    normal_mask      = y_true == 0
    false_alarms     = int(((y_pred != 0) & normal_mask).sum())
    total_normal_hrs = int(normal_mask.sum()) * WINDOW_STEP / 3600.0
    rate             = false_alarms / max(total_normal_hrs, 1e-6)
    return false_alarms, total_normal_hrs, rate


def main():
    print("=" * 60)
    print("STEP 4 — XGBoost Evaluation (3-class)")
    print("=" * 60)

    data        = np.load(os.path.join(FEATURES_DIR, "test.npz"),
                          allow_pickle=True)
    X_test      = data['X']
    y_test      = data['y']
    patient_ids = data['patient_ids'] if 'patient_ids' in data else None

    print(f"\nTest set: {len(y_test):,} windows")
    print(f"  Normal      : {int((y_test==0).sum()):,} "
          f"({100*(y_test==0).mean():.1f}%)")
    print(f"  Pre-seizure : {int((y_test==1).sum()):,} "
          f"({100*(y_test==1).mean():.1f}%)")
    print(f"  Seizure     : {int((y_test==2).sum()):,} "
          f"({100*(y_test==2).mean():.1f}%)")

    model = xgb.XGBClassifier()
    model.load_model(XGB_MODEL_PATH)
    print(f"\nModel loaded from {XGB_MODEL_PATH}")

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)

    print_section("Classification Report (headline metrics)")
    print("  Primary metrics: precision, recall, F1 per class\n")
    print(classification_report(
        y_test, y_pred,
        target_names=CLASS_NAMES,
        zero_division=0, digits=4
    ))

    print_section("Confusion Matrix")
    cm = confusion_matrix(y_test, y_pred)
    print(f"  {'':15} {'Normal':>8} {'Pre-sz':>8} {'Seizure':>8}")
    for i, name in enumerate(CLASS_NAMES):
        row = cm[i] if i < len(cm) else [0, 0, 0]
        print(f"  {name:15} {row[0]:>8} {row[1]:>8} {row[2]:>8}")

    print_section("Seizure Detection Summary")
    if len(cm) > 2:
        sz_row   = cm[2]
        total_sz = int((y_test == 2).sum())
        caught   = sz_row[2]
        missed   = sz_row[0] + sz_row[1]
        print(f"  Total seizure windows : {total_sz:,}")
        print(f"  Caught                : {caught:,} "
              f"({100*caught/max(total_sz,1):.1f}%)")
        print(f"  Missed                : {missed:,} "
              f"({100*missed/max(total_sz,1):.1f}%)")

    print_section("PR-AUC (primary metric for imbalanced data)")
    for i, name in enumerate(CLASS_NAMES):
        try:
            pr = pr_auc_for_class(y_test, y_prob, i)
            print(f"  {name:15}: PR-AUC = {pr:.4f}")
        except Exception as e:
            print(f"  {name:15}: PR-AUC = N/A ({e})")

    print_section("ROC-AUC (secondary metric)")
    try:
        roc = roc_auc_score(y_test, y_prob, multi_class='ovr')
        print(f"  Multi-class ROC-AUC (OvR): {roc:.4f}")
        print("  Note: ROC-AUC is optimistic on imbalanced data.")
    except Exception as e:
        print(f"  ROC-AUC: N/A ({e})")

    print_section("False Alarm Rate (clinical metric)")
    fa, hours, fa_rate = false_alarm_rate(y_test, y_pred)
    print(f"  Normal recording hours : {hours:.1f} hrs")
    print(f"  False alarms           : {fa:,}")
    print(f"  False alarms per hour  : {fa_rate:.2f}")
    print(f"  Clinical target        : < 1 per hour")
    print(f"  Status                 : "
          f"{'PASS ✓' if fa_rate < 1.0 else 'FAIL ✗'}")

    print_section("Per-Patient Breakdown")
    if patient_ids is None:
        print("  patient_ids not found in test.npz — skipping")
    else:
        print(f"  {'Patient':12} {'Windows':>8} "
              f"{'Seizure recall':>15} "
              f"{'False alarms/hr':>16} "
              f"{'PR-AUC seizure':>15}")
        print("  " + "-" * 70)

        for pid in sorted(np.unique(patient_ids)):
            mask   = patient_ids == pid
            X_pat  = X_test[mask]
            y_pat  = y_test[mask]

            if len(y_pat) == 0:
                continue

            pred_p = model.predict(X_pat)
            prob_p = model.predict_proba(X_pat)

            sz_mask = y_pat == 2
            n_sz    = sz_mask.sum()
            caught  = int(((pred_p == 2) & sz_mask).sum())
            recall  = caught / max(n_sz, 1)

            fa_p, hrs_p, rate_p = false_alarm_rate(y_pat, pred_p)

            try:
                pr_p = pr_auc_for_class(y_pat, prob_p, 2)
            except Exception:
                pr_p = float('nan')

            print(f"  {pid:12} {len(y_pat):>8,} "
                  f"{recall:>15.3f} "
                  f"{rate_p:>16.2f} "
                  f"{pr_p:>15.4f}")

    print("\n" + "=" * 60)
    print("XGBOOST EVALUATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()