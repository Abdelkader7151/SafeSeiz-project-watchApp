"""
CNN-LSTM Model for Seizure Detection and Prediction.

Input:  (batch, 60, 13, 128) — 60 consecutive 2-second windows
Output: (batch, 3) — normal / pre-seizure / seizure

Architecture:
  CNN  → extracts 128-dim feature vector from each window
  LSTM → reads sequence of 60 feature vectors, learns temporal trends
  Head → classifies current moment based on 60 seconds of history
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import torch
import torch.nn as nn
from config import (TOTAL_CHANNELS, WINDOW_SIZE, TARGET_SFREQ,
                    NUM_CLASSES, SEQ_LEN,
                    LSTM_HIDDEN_1, LSTM_HIDDEN_2, LSTM_DROPOUT)

TIME_STEPS = int(WINDOW_SIZE * TARGET_SFREQ)  # 2 × 64 = 128


class WindowCNN(nn.Module):
    """
    CNN that processes one 2-second window.
    Input:  (batch, 13, 128)
    Output: (batch, 128) — feature vector
    """
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            # Block 1 — low-level waveform shapes
            nn.Conv1d(TOTAL_CHANNELS, 32, kernel_size=7, padding=3),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Dropout(0.2),

            # Block 2 — mid-level patterns
            nn.Conv1d(32, 64, kernel_size=5, padding=2),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Dropout(0.2),

            # Block 3 — high-level seizure signatures
            nn.Conv1d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Dropout(0.3),
        )
        self.gap = nn.AdaptiveAvgPool1d(1)

    def forward(self, x):
        # x: (batch, 13, 128)
        x = self.features(x)
        x = self.gap(x)
        return x.squeeze(-1)  # (batch, 128)


class SeizureCNNLSTM(nn.Module):
    """
    Full CNN-LSTM model.
    Input:  (batch, 60, 13, 128)
    Output: (batch, 3)

    The CNN processes each of 60 windows → (batch, 60, 128)
    The LSTM reads this sequence → learns how signals change over time
    Output is based on all 60 seconds of history
    """
    def __init__(self):
        super().__init__()

        self.cnn = WindowCNN()

        # LSTM 1 — captures medium-term temporal patterns
        self.lstm1 = nn.LSTM(
            input_size   = 128,
            hidden_size  = LSTM_HIDDEN_1,
            num_layers   = 2,
            batch_first  = True,
            dropout      = LSTM_DROPOUT,
            bidirectional= False
        )

        # LSTM 2 — captures longer-term trends
        self.lstm2 = nn.LSTM(
            input_size  = LSTM_HIDDEN_1,
            hidden_size = LSTM_HIDDEN_2,
            num_layers  = 1,
            batch_first = True
        )

        # Classifier head
        self.classifier = nn.Sequential(
            nn.Linear(LSTM_HIDDEN_2, 32),
            nn.ReLU(),
            nn.Dropout(0.4),
            nn.Linear(32, NUM_CLASSES)
        )

    def forward(self, x):
        # x: (batch, seq_len, 13, 128)
        batch_size = x.size(0)
        seq_len    = x.size(1)

        # Process all windows through CNN simultaneously
        # Reshape: (batch × seq_len, 13, 128)
        x = x.view(batch_size * seq_len, TOTAL_CHANNELS, TIME_STEPS)
        cnn_out = self.cnn(x)                    # (batch × seq_len, 128)

        # Reshape back to sequence
        cnn_out = cnn_out.view(batch_size, seq_len, 128)
        # shape: (batch, 60, 128) — 60 feature vectors in temporal order

        # LSTM 1 — reads temporal sequence
        lstm1_out, _ = self.lstm1(cnn_out)       # (batch, 60, 128)

        # LSTM 2 — deeper temporal modeling
        lstm2_out, _ = self.lstm2(lstm1_out)     # (batch, 60, 64)

        # Take only the final timestep
        # This represents the current moment informed by all 60s of history
        final = lstm2_out[:, -1, :]              # (batch, 64)

        return self.classifier(final)            # (batch, 3)


class MobileCNNLSTM(nn.Module):
    """
    Lightweight CNN-LSTM for mobile deployment.
    Trained via knowledge distillation from SeizureCNNLSTM.
    Input:  (batch, 60, 13, 128)
    Output: (batch, 3)
    """
    def __init__(self):
        super().__init__()

        self.cnn = nn.Sequential(
            nn.Conv1d(TOTAL_CHANNELS, 16, kernel_size=7, padding=3),
            nn.BatchNorm1d(16),
            nn.ReLU(),
            nn.MaxPool1d(2),

            nn.Conv1d(16, 32, kernel_size=5, padding=2),
            nn.BatchNorm1d(32),
            nn.ReLU(),
            nn.MaxPool1d(2),
            nn.Dropout(0.2),
        )
        self.gap  = nn.AdaptiveAvgPool1d(1)
        self.lstm = nn.LSTM(32, 32, batch_first=True)
        self.head = nn.Linear(32, NUM_CLASSES)

    def forward(self, x):
        batch_size = x.size(0)
        seq_len    = x.size(1)

        x    = x.view(batch_size * seq_len, TOTAL_CHANNELS, TIME_STEPS)
        x    = self.cnn(x)
        x    = self.gap(x).squeeze(-1)
        x    = x.view(batch_size, seq_len, 32)
        out, _ = self.lstm(x)
        return self.head(out[:, -1, :])


def get_cnnlstm_model():
    return SeizureCNNLSTM()


def get_mobile_cnnlstm():
    return MobileCNNLSTM()