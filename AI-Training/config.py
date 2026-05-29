import os

# ── Paths ─────────────────────────────────────────────────────────────────────
DATA_PATH       = "data/SeizeIT2"
CACHE_PATH      = "cache"           # flat cache for SVM + XGBoost
RUN_CACHE_PATH  = "cache_runs"      # per-run cache for CNN-LSTM

# Tree model outputs
FEATURES_DIR    = "pipeline/features"

# CNN-LSTM outputs
CNNLSTM_MODEL_PATH  = "saved_model_cnnlstm.pt"
CNNLSTM_SPLITS_PATH = "pipeline/sequences_splits.npz"
CNNLSTM_NORM_PATH   = "pipeline/sequences_norm_stats.npz"

# SVM outputs
SVM_MODEL_PATH  = "pipeline/svm_model.joblib"
SVM_SCALER_PATH = "pipeline/svm_scaler.joblib"

# XGBoost outputs
XGB_MODEL_PATH  = "pipeline/xgboost_model.json"

# Legacy paths — used by step2_balance.py
SPLITS_PATH     = "pipeline/splits.npz"
NORM_STATS_PATH = "pipeline/norm_stats.npz"

# ── Patients ──────────────────────────────────────────────────────────────────
PATIENTS = sorted([
    p for p in os.listdir(DATA_PATH)
    if os.path.isdir(os.path.join(DATA_PATH, p))
])

# ── Signal settings ───────────────────────────────────────────────────────────
WINDOW_SIZE  = 2      # seconds per window
WINDOW_STEP  = 1      # stride in seconds
TARGET_SFREQ = 64.0   # Hz — Nyquist = 32 Hz

# ── Channel counts ────────────────────────────────────────────────────────────
# EMG excluded: resampling to 64 Hz destroys signal above 32 Hz,
# and smartwatch has no EMG sensor
ECG_CHANNELS   = 1
MOV_CHANNELS   = 12
TOTAL_CHANNELS = ECG_CHANNELS + MOV_CHANNELS  # 13

# ── Classification ────────────────────────────────────────────────────────────
NUM_CLASSES      = 3   # 0=normal, 1=pre-seizure, 2=seizure
PRE_SEIZURE_MINS = 5   # used by flat cache preprocessing (step1)

# ── CNN-LSTM sequence settings ────────────────────────────────────────────────
SEQ_LEN          = 60  # 60 consecutive windows = 60 seconds of history
SEQ_STRIDE_TRAIN = 5   # new sequence every 5 seconds during training
PRE_SEIZURE_SECS = 30  # pre-seizure label: 30 seconds before onset

# ── CNN-LSTM model architecture ───────────────────────────────────────────────
LSTM_HIDDEN_1 = 128
LSTM_HIDDEN_2 = 64
LSTM_DROPOUT  = 0.3

# ── Training ──────────────────────────────────────────────────────────────────
BATCH_SIZE    = 32
EPOCHS        = 50     # increase for AWS GPU training
LEARNING_RATE = 0.001

# ── Inference thresholds ──────────────────────────────────────────────────────
PRE_SEIZURE_THRESHOLD = 0.6
SEIZURE_THRESHOLD     = 0.7

# ── Bandpass filter ranges — both valid at 64 Hz (Nyquist = 32 Hz) ───────────
SENSOR_BANDS = {
    'ecg': (0.5, 30.0),
    'mov': (0.1, 20.0),
}

# ── Patient split ratios ──────────────────────────────────────────────────────
VAL_RATIO  = 0.15
TEST_RATIO = 0.20

# ── Balancing ─────────────────────────────────────────────────────────────────
NORMAL_RATIO = 10  # normal windows/sequences per seizure window