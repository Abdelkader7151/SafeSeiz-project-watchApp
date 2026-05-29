"""
STEP 4 — CNN-LSTM Evaluation (3-class)

Evaluates CNN-LSTM with sequence-aware metrics.
Uses pipeline/sequences_splits.npz (not regular splits.npz).

Run:    python step4_evaluate_cnnlstm.py
Input:  saved_model_cnnlstm.pt
        pipeline/sequences_splits.npz
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import torch
from torch.utils.data import Dataset, DataLoader
from sklearn.metrics import (
    classification_report, confusion_matrix,
    roc_auc_score, precision_recall_curve, auc
)
from config import (CNNLSTM_MODEL_PATH, CNNLSTM_SPLITS_PATH,
                    BATCH_SIZE, WINDOW_STEP)
from models.model_cnnlstm import get_cnnlstm_model

CLASS_NAMES    = ["Normal", "Pre-seizure", "Seizure"]
SEQ_BATCH_SIZE = 16


class SequenceDataset(Dataset):
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


def run_inference(model, X, device):
    ds     = SequenceDataset(X, np.zeros(len(X), dtype=np.int64))
    loader = DataLoader(ds, batch_size=SEQ_BATCH_SIZE, shuffle=False)
    all_preds, all_probs = [], []
    model.eval()
    with torch.no_grad():
        for X_batch, _ in loader:
            probs = torch.softmax(model(X_batch.to(device)), dim=1)
            preds = probs.argmax(dim=1)
            all_preds.extend(preds.cpu().numpy())
            all_probs.extend(probs.cpu().numpy())
    return np.array(all_preds), np.array(all_probs)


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


def print_section(title):
    print(f"\n── {title} {'─' * (55 - len(title))}")


def main():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print("=" * 60)
    print("STEP 4 — CNN-LSTM Evaluation (3-class)")
    print("=" * 60)
    print(f"Device: {device}")

    # Load test sequences
    data    = np.load(CNNLSTM_SPLITS_PATH, allow_pickle=True)
    X_test  = data['X_test']
    y_test  = data['y_test']
    patient_ids = data['patient_ids_test'] \
        if 'patient_ids_test' in data else None

    print(f"\nTest sequences: {len(y_test):,}")
    print(f"  Normal      : {int((y_test==0).sum()):,} "
          f"({100*(y_test==0).mean():.1f}%)")
    print(f"  Pre-seizure : {int((y_test==1).sum()):,} "
          f"({100*(y_test==1).mean():.1f}%)")
    print(f"  Seizure     : {int((y_test==2).sum()):,} "
          f"({100*(y_test==2).mean():.1f}%)")
    print(f"  Sequence shape: {X_test.shape[1:]} "
          f"(60 windows × 13 channels × 128 samples)")

    # Load model
    checkpoint = torch.load(CNNLSTM_MODEL_PATH, map_location=device)
    model      = get_cnnlstm_model().to(device)
    model.load_state_dict(checkpoint['model_state_dict'])
    print(f"\nModel loaded from {CNNLSTM_MODEL_PATH}")

    # Run inference
    print("\nRunning inference...")
    preds, probs = run_inference(model, X_test, device)

    # Classification report
    print_section("Classification Report (headline metrics)")
    print("  Primary metrics: precision, recall, F1 per class\n")
    print(classification_report(
        y_test, preds,
        target_names=CLASS_NAMES,
        zero_division=0, digits=4
    ))

    # Confusion matrix
    print_section("Confusion Matrix")
    cm = confusion_matrix(y_test, preds)
    print(f"  {'':15} {'Normal':>8} {'Pre-sz':>8} {'Seizure':>8}")
    for i, name in enumerate(CLASS_NAMES):
        row = cm[i] if i < len(cm) else [0, 0, 0]
        print(f"  {name:15} {row[0]:>8} {row[1]:>8} {row[2]:>8}")

    # Seizure detection
    print_section("Seizure Detection Summary")
    if len(cm) > 2:
        sz_row   = cm[2]
        total_sz = int((y_test == 2).sum())
        caught   = sz_row[2]
        missed   = sz_row[0] + sz_row[1]
        print(f"  Total seizure sequences : {total_sz:,}")
        print(f"  Caught                  : {caught:,} "
              f"({100*caught/max(total_sz,1):.1f}%)")
        print(f"  Missed                  : {missed:,} "
              f"({100*missed/max(total_sz,1):.1f}%)")

    # PR-AUC
    print_section("PR-AUC (primary metric for imbalanced data)")
    for i, name in enumerate(CLASS_NAMES):
        try:
            pr = pr_auc_for_class(y_test, probs, i)
            print(f"  {name:15}: PR-AUC = {pr:.4f}")
        except Exception as e:
            print(f"  {name:15}: PR-AUC = N/A ({e})")

    # ROC-AUC
    print_section("ROC-AUC (secondary metric)")
    try:
        roc = roc_auc_score(y_test, probs, multi_class='ovr')
        print(f"  Multi-class ROC-AUC (OvR): {roc:.4f}")
        print("  Note: ROC-AUC is optimistic on imbalanced data.")
    except Exception as e:
        print(f"  ROC-AUC: N/A ({e})")

    # False alarm rate
    print_section("False Alarm Rate (clinical metric)")
    fa, hours, fa_rate = false_alarm_rate(y_test, preds)
    print(f"  Normal sequences hours : {hours:.1f} hrs")
    print(f"  False alarms           : {fa:,}")
    print(f"  False alarms per hour  : {fa_rate:.2f}")
    print(f"  Clinical target        : < 1 per hour")
    print(f"  Status                 : "
          f"{'PASS ✓' if fa_rate < 1.0 else 'FAIL ✗'}")

    # Per-patient breakdown
    print_section("Per-Patient Breakdown")
    if patient_ids is None:
        print("  patient_ids_test not found in sequences_splits.npz")
    else:
        print(f"  {'Patient':12} {'Sequences':>10} "
              f"{'Seizure recall':>15} "
              f"{'False alarms/hr':>16} "
              f"{'PR-AUC seizure':>15}")
        print("  " + "-" * 72)

        for pid in sorted(np.unique(patient_ids)):
            mask   = patient_ids == pid
            X_pat  = X_test[mask]
            y_pat  = y_test[mask]

            if len(y_pat) == 0:
                continue

            pred_p, prob_p = run_inference(model, X_pat, device)

            sz_mask = y_pat == 2
            n_sz    = sz_mask.sum()
            caught  = int(((pred_p == 2) & sz_mask).sum())
            recall  = caught / max(n_sz, 1)

            fa_p, hrs_p, rate_p = false_alarm_rate(y_pat, pred_p)

            try:
                pr_p = pr_auc_for_class(y_pat, prob_p, 2)
            except Exception:
                pr_p = float('nan')

            print(f"  {pid:12} {len(y_pat):>10,} "
                  f"{recall:>15.3f} "
                  f"{rate_p:>16.2f} "
                  f"{pr_p:>15.4f}")

    print("\n" + "=" * 60)
    print("CNN-LSTM EVALUATION COMPLETE")
    print("=" * 60)
    print("\nCompare with:")
    print("  python step4_evaluate_xgboost.py")
    print("  python step4_evaluate_svm.py")


if __name__ == "__main__":
    main()