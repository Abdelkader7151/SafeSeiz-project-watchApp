
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import re
import numpy as np
import pandas as pd
import mne
from scipy.signal import butter, filtfilt
from config import (WINDOW_SIZE, WINDOW_STEP, TARGET_SFREQ,
                    ECG_CHANNELS, MOV_CHANNELS,
                    SENSOR_BANDS, CACHE_PATH, PRE_SEIZURE_MINS)


def bandpass_filter(signal, lowcut, highcut, fs, order=4):
    nyq  = fs / 2.0
    low  = lowcut / nyq
    high = min(highcut / nyq, 0.999)
    b, a = butter(order, [low, high], btype='band')
    return filtfilt(b, a, signal, axis=1)


def read_edf(file_path, chunk_duration_sec=300):
    """
    Load EDF file. Files over 1 GB are loaded in chunks to avoid RAM overflow.
    """
    file_size_gb = os.path.getsize(file_path) / 1e9

    if file_size_gb < 1.0:
        raw = mne.io.read_raw_edf(file_path, preload=True, verbose=False)
        if raw.info['sfreq'] != TARGET_SFREQ:
            raw.resample(TARGET_SFREQ, npad='auto')
        data = raw.get_data()
        del raw
        return data

    print(f"        Large file ({file_size_gb:.1f} GB) — loading in chunks...",
          flush=True)
    raw = mne.io.read_raw_edf(file_path, preload=False, verbose=False)
    if raw.info['sfreq'] != TARGET_SFREQ:
        raw.resample(TARGET_SFREQ, npad='auto')

    total_samps = raw.n_times
    chunk_samps = int(chunk_duration_sec * raw.info['sfreq'])
    chunks      = []
    start       = 0
    chunk_num   = 0

    while start < total_samps:
        end        = min(start + chunk_samps, total_samps)
        chunk_num += 1
        print(f"          chunk {chunk_num}: {start}–{end} / {total_samps}",
              flush=True)
        chunks.append(raw.get_data(start=start, stop=end).astype(np.float32))
        start = end

    raw.close()
    del raw
    data = np.concatenate(chunks, axis=1)
    del chunks
    print(f"        Done — shape: {data.shape}", flush=True)
    return data


def get_run_number(filename):
    match = re.search(r'run-(\d+)', filename)
    return int(match.group(1)) if match else -1


def load_events_tsv(events_path):
    df = pd.read_csv(events_path, sep='\t')
    df = df[df['onset'] != 'onset'].reset_index(drop=True)
    df['onset']    = pd.to_numeric(df['onset'],    errors='coerce')
    df['duration'] = pd.to_numeric(df['duration'], errors='coerce')
    return df.dropna(subset=['onset', 'duration'])


def pad_channels(signal, target_channels):
    c = signal.shape[0]
    if c == target_channels:
        return signal
    elif c > target_channels:
        return signal[:target_channels, :]
    else:
        pad = np.zeros((target_channels - c, signal.shape[1]))
        return np.vstack([signal, pad])


def load_sensor(folder, sensor, run_number):
    """Load and bandpass filter one sensor EDF for a given run."""
    if not os.path.exists(folder):
        return None
    for fname in os.listdir(folder):
        if fname.endswith('.edf') and get_run_number(fname) == run_number:
            fpath   = os.path.join(folder, fname)
            size_mb = os.path.getsize(fpath) / 1e6
            print(f"        Loading {sensor} run-{run_number} "
                  f"({size_mb:.0f} MB)...", end=' ', flush=True)
            try:
                sig    = read_edf(fpath)
                lo, hi = SENSOR_BANDS[sensor]
                result = bandpass_filter(sig, lo, hi, TARGET_SFREQ)
                print("done")
                return result
            except Exception as e:
                print(f"FAILED — {e}")
                return None
    return None


def load_events(patient_path, run_number):
    """Load seizure onset/offset intervals from events TSV."""
    events_path = os.path.join(
        patient_path, 'events', f'run-{run_number:02d}_events.tsv'
    )
    if not os.path.exists(events_path):
        raise FileNotFoundError(f"Events file missing for run {run_number}")

    events_df         = load_events_tsv(events_path)
    seizure_intervals = []
    for _, row in events_df.iterrows():
        if str(row.get('eventType', '')).lower().startswith('sz'):
            onset  = float(row['onset'])
            offset = onset + float(row['duration'])
            seizure_intervals.append([onset, offset])

    return np.array(seizure_intervals) if seizure_intervals \
        else np.empty((0, 2))


def process_run(patient_path, run_number):
    """
    Load ECG and MOV for one run. Returns (signal, seizure_intervals)
    or None if either sensor is missing.

    EMG is excluded: resampling to 64 Hz destroys signal above 32 Hz,
    and the smartwatch has no EMG sensor.
    """
    ecg = load_sensor(os.path.join(patient_path, 'ecg'), 'ecg', run_number)
    mov = load_sensor(os.path.join(patient_path, 'mov'), 'mov', run_number)

    missing = [name for name, sig in [('ecg', ecg), ('mov', mov)]
               if sig is None]

    if missing:
        print(f"    run-{run_number:02d}: SKIPPED — "
              f"missing sensors: {', '.join(missing)}")
        return None

    n_samples = min(ecg.shape[1], mov.shape[1])
    ecg       = pad_channels(ecg[:, :n_samples], ECG_CHANNELS)
    mov       = pad_channels(mov[:, :n_samples], MOV_CHANNELS)
    signal    = np.vstack([ecg, mov])
    del ecg, mov

    return signal, load_events(patient_path, run_number)


def process_and_cache_patient(data_path, patient_id):
    """
    Process all runs for one patient and save to cache.

    Rules:
      - Runs with any missing sensor are skipped (no fabrication)
      - Missing runs are skipped (no interpolation)
      - All windows saved without balancing — balancing is step2's job
      - Cache contains X, y, and patient_ids for group-aware splitting

    Labels: 0=normal, 1=pre-seizure, 2=seizure
    Cache shape: X=(n_windows, 13, time_steps), y=(n_windows,)
    """
    os.makedirs(CACHE_PATH, exist_ok=True)
    cache_file = os.path.join(CACHE_PATH, f"{patient_id}.npz")

    if os.path.exists(cache_file):
        print(f"  {patient_id}: loaded from cache")
        data = np.load(cache_file, allow_pickle=True)
        return data['X'], data['y']

    patient_path  = os.path.join(data_path, patient_id)
    events_folder = os.path.join(patient_path, 'events')

    all_run_numbers = sorted([
        get_run_number(f)
        for f in os.listdir(events_folder)
        if f.endswith('.tsv') and get_run_number(f) != -1
    ])

    if not all_run_numbers:
        raise RuntimeError(f"No event files found for {patient_id}")

    loaded_runs     = {}
    skipped_runs    = {}

    for run_num in all_run_numbers:
        try:
            result = process_run(patient_path, run_num)
            if result is None:
                skipped_runs[run_num] = "missing sensor(s)"
            else:
                loaded_runs[run_num] = result
        except FileNotFoundError as e:
            skipped_runs[run_num] = str(e)
            print(f"    run-{run_num:02d}: SKIPPED — {e}")
        except Exception as e:
            skipped_runs[run_num] = str(e)
            print(f"    run-{run_num:02d}: SKIPPED — {e}")

    total_runs   = len(all_run_numbers)
    success_runs = len(loaded_runs)

    print(f"\n    Data availability for {patient_id}:")
    print(f"      Runs used    : {success_runs} / {total_runs}")
    if skipped_runs:
        print(f"      Runs skipped : {sorted(skipped_runs.keys())}")
        for run_num, reason in skipped_runs.items():
            print(f"        run-{run_num:02d}: {reason}")

    if not loaded_runs:
        raise RuntimeError(f"{patient_id} skipped — no valid runs found")

    pre_sec      = PRE_SEIZURE_MINS * 60
    win_samples  = int(WINDOW_SIZE  * TARGET_SFREQ)
    step_samples = int(WINDOW_STEP  * TARGET_SFREQ)
    all_X, all_y = [], []

    for run_num in sorted(loaded_runs.keys()):
        signal, seizure_intervals = loaded_runs[run_num]
        sz = pre = n_win = 0

        for start in range(0, signal.shape[1] - win_samples + 1, step_samples):
            end           = start + win_samples
            win_start_sec = start / TARGET_SFREQ
            win_end_sec   = end   / TARGET_SFREQ
            label         = 0

            if len(seizure_intervals) > 0:
                is_seizure = np.any(
                    (seizure_intervals[:, 0] < win_end_sec) &
                    (seizure_intervals[:, 1] > win_start_sec)
                )
                is_pre = np.any(
                    (seizure_intervals[:, 0] - pre_sec < win_end_sec) &
                    (seizure_intervals[:, 0] > win_start_sec)
                )
                if is_seizure:
                    label = 2
                elif is_pre:
                    label = 1

            all_X.append(signal[:, start:end].astype(np.float32))
            all_y.append(label)
            if label == 2: sz  += 1
            if label == 1: pre += 1
            n_win += 1

        del signal
        print(f"    run-{run_num:02d}: {n_win:,} windows | "
              f"seizure: {sz} | pre-seizure: {pre}"
              f"{' ←' if sz > 0 else ''}")

    X           = np.array(all_X, dtype=np.float32)
    y           = np.array(all_y, dtype=np.int64)
    patient_ids = np.array([patient_id] * len(y))
    del all_X, all_y

    np.savez_compressed(cache_file, X=X, y=y, patient_ids=patient_ids)

    size_mb   = os.path.getsize(cache_file) / 1e6
    n_normal  = int((y == 0).sum())
    n_pre     = int((y == 1).sum())
    n_seizure = int((y == 2).sum())
    print(f"\n  → {patient_id}: {len(y):,} windows ({size_mb:.0f} MB) | "
          f"normal: {n_normal:,} | pre-seizure: {n_pre:,} | "
          f"seizure: {n_seizure:,} | runs used: {success_runs}/{total_runs}")

    return X, y