"""
STEP 5 — Mobile Distillation (TensorFlow Lite)
Trains a lightweight TF mobile model by learning from
the PyTorch CNN-LSTM cloud model, exports as .tflite.

Run: python step5_distill.py
Input:  saved_model_cnnlstm.pt  +  pipeline/sequences_splits.npz
Output: mobile_model.tflite
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import torch
import tensorflow as tf
from torch.utils.data import Dataset, DataLoader

from config import (CNNLSTM_SPLITS_PATH, CNNLSTM_MODEL_PATH,
                    BATCH_SIZE, NUM_CLASSES, TOTAL_CHANNELS,
                    WINDOW_SIZE, TARGET_SFREQ, SEQ_LEN)
from model_cnnlstm import get_cnnlstm_model, get_mobile_cnnlstm

DISTILL_EPOCHS = 20
LEARNING_RATE  = 1e-3
TEMPERATURE    = 4
ALPHA          = 0.5
TFLITE_PATH    = 'mobile_model.tflite'
TF_SAVED_PATH  = 'mobile_model_tf'
TIME_STEPS     = int(WINDOW_SIZE * TARGET_SFREQ)  # 128


class SequenceDataset(Dataset):
    """Dataset for CNN-LSTM sequences. X: (n, SEQ_LEN, 13, 128)"""
    def __init__(self, X, y):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.long)

    def __len__(self):
        return len(self.y)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


def build_tf_mobile_model():
    """Lightweight CNN in TensorFlow matching MobileCNNLSTM."""
    inputs = tf.keras.Input(
        shape=(TOTAL_CHANNELS, TIME_STEPS), name='input'
    )
    x = tf.keras.layers.Permute((2, 1))(inputs)
    x = tf.keras.layers.Conv1D(16, kernel_size=7, padding='same',
                                activation='relu')(x)
    x = tf.keras.layers.BatchNormalization()(x)
    x = tf.keras.layers.MaxPooling1D(2)(x)
    x = tf.keras.layers.Conv1D(32, kernel_size=5, padding='same',
                                activation='relu')(x)
    x = tf.keras.layers.BatchNormalization()(x)
    x = tf.keras.layers.MaxPooling1D(2)(x)
    x = tf.keras.layers.Dropout(0.2)(x)
    x = tf.keras.layers.GlobalAveragePooling1D()(x)
    outputs = tf.keras.layers.Dense(
        NUM_CLASSES, activation='softmax', name='output'
    )(x)
    return tf.keras.Model(inputs=inputs, outputs=outputs,
                          name='mobile_seizure_cnn')


def get_teacher_probs(teacher, X_np, device):
    """Get soft labels from PyTorch CNN-LSTM teacher."""
    teacher.eval()
    all_probs = []
    ds     = SequenceDataset(X_np, np.zeros(len(X_np), dtype=np.int64))
    loader = DataLoader(ds, batch_size=16, shuffle=False)
    with torch.no_grad():
        for X_batch, _ in loader:
            logits = teacher(X_batch.to(device))
            probs  = torch.softmax(logits / TEMPERATURE, dim=1)
            all_probs.append(probs.cpu().numpy())
    return np.vstack(all_probs)


def distillation_loss(y_true_hard, y_pred, teacher_soft):
    y_onehot  = tf.one_hot(tf.cast(y_true_hard, tf.int32), NUM_CLASSES)
    hard_loss = tf.keras.losses.categorical_crossentropy(y_onehot, y_pred)
    soft_loss = tf.keras.losses.kullback_leibler_divergence(
        teacher_soft, y_pred
    )
    return ALPHA * hard_loss + (1 - ALPHA) * soft_loss


def main():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print("=" * 60)
    print("STEP 5 — Mobile Distillation (TensorFlow Lite)")
    print("=" * 60)
    print(f"PyTorch device : {device}")
    print(f"TF version     : {tf.__version__}")

    # Load sequences
    data    = np.load(CNNLSTM_SPLITS_PATH)
    X_train = data['X_train']
    y_train = data['y_train']
    X_val   = data['X_val']
    y_val   = data['y_val']
    print(f"\nTrain: {len(y_train):,} | Val: {len(y_val):,}")
    print(f"Sequence shape: {X_train.shape[1:]}")

    # Load teacher
    checkpoint = torch.load(CNNLSTM_MODEL_PATH, map_location=device)
    teacher    = get_cnnlstm_model().to(device)
    teacher.load_state_dict(checkpoint['model_state_dict'])
    print(f"Teacher loaded from {CNNLSTM_MODEL_PATH}")

    # Get soft labels from teacher
    print("\nGenerating soft labels from teacher...")
    train_soft = get_teacher_probs(teacher, X_train, device)
    val_soft   = get_teacher_probs(teacher, X_val,   device)

    # Build TF mobile model
    print("\nBuilding TF mobile model...")
    mobile = build_tf_mobile_model()
    mobile.summary()

    optimizer = tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE)

    # Note: mobile model takes single windows (13, 128) not sequences
    # We flatten sequences to windows for distillation
    n_train, seq, ch, t = X_train.shape
    X_train_flat = X_train.reshape(n_train * seq, ch, t)
    y_train_flat = np.repeat(y_train, seq)
    soft_flat    = np.repeat(train_soft, seq, axis=0)

    n_val, seq, ch, t = X_val.shape
    X_val_flat   = X_val.reshape(n_val * seq, ch, t)
    y_val_flat   = np.repeat(y_val, seq)
    val_soft_flat= np.repeat(val_soft, seq, axis=0)

    train_ds = tf.data.Dataset.from_tensor_slices(
        (X_train_flat, y_train_flat, soft_flat)
    ).shuffle(10000).batch(BATCH_SIZE)

    val_ds = tf.data.Dataset.from_tensor_slices(
        (X_val_flat, y_val_flat, val_soft_flat)
    ).batch(BATCH_SIZE)

    print(f"\n{'Epoch':>6}  {'Train Loss':>12}  {'Val Loss':>10}  {'Val Acc':>8}")
    print("-" * 45)

    best_val_loss = float('inf')
    best_weights  = None

    for epoch in range(1, DISTILL_EPOCHS + 1):
        train_losses = []
        for X_batch, y_hard, y_soft in train_ds:
            with tf.GradientTape() as tape:
                preds = mobile(X_batch, training=True)
                loss  = tf.reduce_mean(
                    distillation_loss(y_hard, preds, y_soft)
                )
            grads = tape.gradient(loss, mobile.trainable_variables)
            optimizer.apply_gradients(
                zip(grads, mobile.trainable_variables)
            )
            train_losses.append(float(loss))

        val_losses, correct, total = [], 0, 0
        for X_batch, y_hard, y_soft in val_ds:
            preds = mobile(X_batch, training=False)
            loss  = tf.reduce_mean(
                distillation_loss(y_hard, preds, y_soft)
            )
            val_losses.append(float(loss))
            correct += int(tf.reduce_sum(tf.cast(
                tf.argmax(preds, axis=1) == tf.cast(y_hard, tf.int64),
                tf.int32
            )))
            total += len(y_hard)

        train_loss = np.mean(train_losses)
        val_loss   = np.mean(val_losses)
        val_acc    = correct / max(total, 1)
        marker     = " ←" if val_loss < best_val_loss else ""

        print(f"{epoch:>6}  {train_loss:>12.4f}  "
              f"{val_loss:>10.4f}  {val_acc:>8.4f}{marker}")

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_weights  = mobile.get_weights()

    mobile.set_weights(best_weights)
    mobile.save(TF_SAVED_PATH)
    print(f"\nTF model saved → {TF_SAVED_PATH}/")

    print("Converting to TFLite...")
    converter = tf.lite.TFLiteConverter.from_saved_model(TF_SAVED_PATH)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()

    with open(TFLITE_PATH, 'wb') as f:
        f.write(tflite_model)

    size_mb = os.path.getsize(TFLITE_PATH) / 1e6
    print(f"TFLite model saved → {TFLITE_PATH}  ({size_mb:.2f} MB)")

    print("\nTesting TFLite model...")
    interpreter = tf.lite.Interpreter(model_path=TFLITE_PATH)
    interpreter.allocate_tensors()
    inp = interpreter.get_input_details()
    out = interpreter.get_output_details()
    print(f"  Input shape  : {inp[0]['shape']}")
    print(f"  Output shape : {out[0]['shape']}")

    test_input = np.random.rand(
        1, TOTAL_CHANNELS, TIME_STEPS
    ).astype(np.float32)
    interpreter.set_tensor(inp[0]['index'], test_input)
    interpreter.invoke()
    result = interpreter.get_tensor(out[0]['index'])
    print(f"  Test output  : {result}")
    print(f"  Predicted    : {np.argmax(result)} "
          f"(0=normal 1=pre-seizure 2=seizure)")

    print("\n" + "=" * 60)
    print("STEP 5 COMPLETE")
    print(f"  TFLite model : {TFLITE_PATH}  ({size_mb:.2f} MB)")
    print("  Ready for Android / iOS deployment")
    print("=" * 60)


if __name__ == "__main__":
    main()