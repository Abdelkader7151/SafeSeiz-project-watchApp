"""
STEP 3 — XGBoost Training

Trains an XGBoost classifier on handcrafted features.
3-class output: normal, pre-seizure, seizure.

Run:    python step3_train_xgboost.py
Input:  pipeline/features/train.npz  +  val.npz  +  test.npz
Output: pipeline/xgboost_model.json
Next:   python step4_evaluate_xgboost.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import xgboost as xgb
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from config import NUM_CLASSES, FEATURES_DIR, XGB_MODEL_PATH


def load_features(split):
    data = np.load(os.path.join(FEATURES_DIR, f"{split}.npz"),
                   allow_pickle=True)
    return data['X'], data['y']


def print_results(y_true, y_pred, y_prob, split_name):
    print(f"\n── {split_name} Results ──────────────────────────────────────")
    print(classification_report(
        y_true, y_pred,
        target_names=["Normal", "Pre-seizure", "Seizure"],
        zero_division=0, digits=4
    ))
    cm = confusion_matrix(y_true, y_pred)
    print("Confusion matrix:")
    print(f"  {'':12} {'Normal':>8} {'Pre-sz':>8} {'Seizure':>8}")
    for i, name in enumerate(["Normal", "Pre-sz", "Seizure"]):
        row = cm[i] if i < len(cm) else [0, 0, 0]
        print(f"  {name:12} {row[0]:>8} {row[1]:>8} {row[2]:>8}")

    if len(np.unique(y_true)) > 1:
        try:
            auc = roc_auc_score(y_true, y_prob, multi_class='ovr')
            print(f"ROC-AUC (OvR): {auc:.4f}")
        except Exception:
            pass

    if len(cm) > 2:
        sz_row   = cm[2]
        total_sz = int((y_true == 2).sum())
        caught   = sz_row[2]
        missed   = sz_row[0] + sz_row[1]
        print(f"\nSeizure: {caught}/{total_sz} caught "
              f"({100*caught/max(total_sz,1):.1f}%)")


def main():
    print("=" * 60)
    print("STEP 3 — XGBoost Training")
    print("=" * 60)

    print("\nLoading features...")
    X_train, y_train = load_features("train")
    X_val,   y_val   = load_features("val")
    X_test,  y_test  = load_features("test")
    print(f"  Train: {X_train.shape} | Val: {X_val.shape} | "
          f"Test: {X_test.shape}")

    counts         = np.bincount(y_train, minlength=NUM_CLASSES).astype(float)
    weights        = np.where(counts > 0, 1.0 / counts, 0.0)
    sample_weights = weights[y_train]

    print("\nTraining XGBoost...")
    model = xgb.XGBClassifier(
        n_estimators     = 500,
        max_depth        = 6,
        learning_rate    = 0.05,
        subsample        = 0.8,
        colsample_bytree = 0.8,
        reg_alpha        = 0.1,
        reg_lambda       = 1.0,
        objective        = 'multi:softprob',
        num_class        = NUM_CLASSES,
        eval_metric      = 'mlogloss',
        use_label_encoder= False,
        random_state     = 42,
        n_jobs           = -1,
        verbosity        = 1,
    )

    model.fit(
        X_train, y_train,
        sample_weight = sample_weights,
        eval_set      = [(X_val, y_val)],
        verbose       = 50,
    )

    val_pred  = model.predict(X_val)
    val_prob  = model.predict_proba(X_val)
    test_pred = model.predict(X_test)
    test_prob = model.predict_proba(X_test)

    print_results(y_val,  val_pred,  val_prob,  "Validation")
    print_results(y_test, test_pred, test_prob, "Test")

    print("\n── Top 20 Most Important Features ────────────────────────────")
    importance = model.feature_importances_
    top_idx    = np.argsort(importance)[::-1][:20]
    channel_names = ['ECG'] + [f'MOV-{i}' for i in range(12)]
    feat_names_per_ch = [
        'mean', 'std', 'var', 'min', 'max', 'ptp',
        'skew', 'kurt', 'rms', 'zcr',
        'fft_0-5hz', 'fft_5-15hz', 'fft_15-30hz', 'dom_freq'
    ]
    all_feat_names = [
        f"{ch}_{feat}"
        for ch in channel_names
        for feat in feat_names_per_ch
    ]
    for rank, idx in enumerate(top_idx):
        name = all_feat_names[idx] if idx < len(all_feat_names) else f"feat_{idx}"
        print(f"  {rank+1:2}. {name:30} importance: {importance[idx]:.4f}")

    os.makedirs(os.path.dirname(XGB_MODEL_PATH), exist_ok=True)
    model.save_model(XGB_MODEL_PATH)
    print(f"\nModel saved → {XGB_MODEL_PATH}")
    size_mb = os.path.getsize(XGB_MODEL_PATH) / 1e6
    print(f"Model size : {size_mb:.1f} MB")


if __name__ == "__main__":
    main()