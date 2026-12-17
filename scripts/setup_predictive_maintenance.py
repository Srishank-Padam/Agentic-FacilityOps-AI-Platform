"""Script to initialize database, seed telemetry, and train ML benchmark model."""
import sys
import os
from pathlib import Path

# Add project root to sys.path
root_dir = str(Path(__file__).resolve().parent.parent)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

print("Starting setup script...", flush=True)

from database.database import init_db
from modules.data_loader import ensure_telemetry_seeded
from modules.failure_prediction import train_ai4i_benchmark_model

print("1. Initializing SQLite Database...", flush=True)
init_db()
print("   Database initialized successfully.", flush=True)

print("2. Ensuring telemetry is seeded...", flush=True)
ensure_telemetry_seeded()
print("   Telemetry seeded successfully.", flush=True)

print("3. Training AI4I Benchmark ML Model...", flush=True)
metrics = train_ai4i_benchmark_model(force_retrain=True)
print(f"   Model trained successfully!")
print(f"   Accuracy: {metrics['accuracy']}%")
print(f"   Precision: {metrics['precision']}%")
print(f"   Recall: {metrics['recall']}%")
print(f"   F1-Score: {metrics['f1_score']}%")
print(f"   ROC-AUC: {metrics['roc_auc']}")

print("Setup completed successfully!", flush=True)
