"""
STEP 3 — CNN-LSTM Training

Trains CNN-LSTM on 60-window sequences.
Each sequence covers 60 seconds of patient history.
LSTM learns temporal trends that precede seizures.

Run:    python step3_train_cnnlstm.py
Input:  pipeline/sequences_splits.npz
Output: saved_model_cnnlstm.pt
Next:   python step4_evaluate_cnnlstm.py
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

from config import (CNNLSTM_SPLITS_PATH, CNNLSTM_MODEL_PATH,
                    WINDOW_SIZE, TARGET_SFREQ,
                    TOTAL_CHANNELS, BATCH_SIZE, EPOCHS,
                    LEARNING_RATE, NUM_CLASSES, SEQ_LEN)
from model_cnnlstm import get_cnnlstm_model

SEQ_BATCH_SIZE = 16  # smaller batch — sequences are much larger than windows


class SequenceDataset(Dataset):
    """
    Dataset for CNN-LSTM sequences.
    X shape: (n_sequences, SEQ_LEN, 13, 128)
    y shape: (n_sequences,)
    """
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


def train_epoch(model, loader, optimizer, criterion, device):
    model.train()
    total_loss = 0
    for X_batch, y_batch in loader:
        X_batch, y_batch = X_batch.to(device), y_batch.to(device)
        optimizer.zero_grad()
        loss = criterion(model(X_batch), y_batch)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        total_loss += loss.item()
    return total_loss / len(loader)


def val_epoch(model, loader, criterion, device):
    model.eval()
    total_loss = 0
    with torch.no_grad():
        for X_batch, y_batch in loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            total_loss += criterion(model(X_batch), y_batch).item()
    return total_loss / len(loader)


def main():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print("=" * 60)
    print("STEP 3 — CNN-LSTM Training")
    print("=" * 60)
    print(f"Device         : {device}")
    print(f"Sequence length: {SEQ_LEN} windows ({SEQ_LEN} seconds)")
    print(f"Batch size     : {SEQ_BATCH_SIZE} sequences")
    print(f"Epochs         : {EPOCHS}")

    # Load sequences — NOT window splits
    print(f"\nLoading {CNNLSTM_SPLITS_PATH}...")
    data    = np.load(CNNLSTM_SPLITS_PATH)
    X_train = data['X_train']
    y_train = data['y_train']
    X_val   = data['X_val']
    y_val   = data['y_val']

    print(f"  Train : {len(y_train):,} sequences")
    print(f"  Val   : {len(y_val):,} sequences")
    print(f"  Sequence shape: {X_train.shape[1:]}")
    print(f"  normal: {int((y_train==0).sum()):,} | "
          f"pre-sz: {int((y_train==1).sum()):,} | "
          f"seizure: {int((y_train==2).sum()):,}")

    train_loader = DataLoader(
        SequenceDataset(X_train, y_train),
        batch_size=SEQ_BATCH_SIZE, shuffle=True, num_workers=0
    )
    val_loader = DataLoader(
        SequenceDataset(X_val, y_val),
        batch_size=SEQ_BATCH_SIZE, shuffle=False, num_workers=0
    )

    model = get_cnnlstm_model().to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"\nModel parameters: {n_params:,}")

    counts    = np.bincount(y_train, minlength=NUM_CLASSES).astype(float)
    weights   = 1.0 / (counts + 1e-6)
    weights   = weights / weights.sum() * NUM_CLASSES
    criterion = nn.CrossEntropyLoss(
        weight=torch.tensor(weights, dtype=torch.float32).to(device)
    )

    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, patience=5, factor=0.5
    )

    print(f"\n{'Epoch':>6}  {'Train Loss':>10}  {'Val Loss':>10}")
    print("-" * 35)

    best_val_loss    = float('inf')
    best_model_state = None

    for epoch in range(1, EPOCHS + 1):
        train_loss = train_epoch(model, train_loader,
                                 optimizer, criterion, device)
        val_loss   = val_epoch(model, val_loader, criterion, device)
        scheduler.step(val_loss)

        marker = " ←" if val_loss < best_val_loss else ""
        print(f"{epoch:>6}  {train_loss:>10.4f}  "
              f"{val_loss:>10.4f}{marker}")

        if val_loss < best_val_loss:
            best_val_loss    = val_loss
            best_model_state = {k: v.clone()
                                for k, v in model.state_dict().items()}

    torch.save({
        'model_state_dict': best_model_state,
        'model_config': {
            'window_size':    WINDOW_SIZE,
            'target_sfreq':   TARGET_SFREQ,
            'total_channels': TOTAL_CHANNELS,
            'num_classes':    NUM_CLASSES,
            'seq_len':        SEQ_LEN,
        }
    }, CNNLSTM_MODEL_PATH)

    print(f"\nBest val loss : {best_val_loss:.4f}")
    print(f"Model saved   → {CNNLSTM_MODEL_PATH}")
    print("\nNext step: python step4_evaluate_cnnlstm.py")


if __name__ == "__main__":
    main()