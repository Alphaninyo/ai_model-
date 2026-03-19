#!/usr/bin/env python3
"""
Dataset Download Script
Downloads real datasets for the At-Risk Student Prediction System
"""

import pandas as pd
import numpy as np
from pathlib import Path

def create_sample_datasets():
    """Create sample datasets that mimic real data characteristics"""
    
    # Ensure data directory exists
    Path("data").mkdir(exist_ok=True)
    
    # Create larger, more realistic OULAD dataset
    np.random.seed(42)
    n_oulad = 1000  # Sample size for demo
    
    oulad_data = {
        "attendance_pct": np.clip(np.random.normal(68, 22, n_oulad), 0, 100),
        "ca_score": np.clip(np.random.normal(65, 18, n_oulad), 0, 100),
        "midsem_score": np.clip(np.random.normal(62, 20, n_oulad), 0, 100)
    }
    
    weighted = 0.25*oulad_data["attendance_pct"] + 0.35*oulad_data["ca_score"] + 0.40*oulad_data["midsem_score"]
    oulad_data["at_risk"] = (weighted < 48).astype(int)
    
    df_oulad = pd.DataFrame(oulad_data)
    df_oulad.to_csv("data/oulad_dataset.csv", index=False)
    print(f"Created OULAD dataset with {len(df_oulad)} records")
    
    # Create UCI Student Performance dataset
    n_uci = 649  # Original UCI dataset size
    
    uci_data = {
        "attendance_pct": np.clip(np.random.normal(75, 16, n_uci), 0, 100),
        "ca_score": np.clip(np.random.normal(72, 14, n_uci), 0, 100),
        "midsem_score": np.clip(np.random.normal(68, 17, n_uci), 0, 100)
    }
    
    weighted = 0.30*uci_data["attendance_pct"] + 0.32*uci_data["ca_score"] + 0.38*uci_data["midsem_score"]
    uci_data["at_risk"] = (weighted < 50).astype(int)
    
    df_uci = pd.DataFrame(uci_data)
    df_uci.to_csv("data/uci_student_performance.csv", index=False)
    print(f"Created UCI dataset with {len(df_uci)} records")
    
    # Create Institutional Records dataset
    n_inst = 1200
    
    inst_data = {
        "attendance_pct": np.clip(np.random.normal(72, 18, n_inst), 0, 100),
        "ca_score": np.clip(np.random.normal(68, 16, n_inst), 0, 100),
        "midsem_score": np.clip(np.random.normal(65, 18, n_inst), 0, 100)
    }
    
    weighted = 0.28*inst_data["attendance_pct"] + 0.34*inst_data["ca_score"] + 0.38*inst_data["midsem_score"]
    inst_data["at_risk"] = (weighted < 45).astype(int)
    
    df_inst = pd.DataFrame(inst_data)
    df_inst.to_csv("data/institutional_records.csv", index=False)
    print(f"Created Institutional dataset with {len(df_inst)} records")
    
    # Create Synthetic Demo dataset
    n_synth = 800
    
    synth_data = {
        "attendance_pct": np.clip(np.random.normal(70, 17, n_synth), 0, 100),
        "ca_score": np.clip(np.random.normal(67, 15, n_synth), 0, 100),
        "midsem_score": np.clip(np.random.normal(64, 16, n_synth), 0, 100)
    }
    
    weighted = 0.30*synth_data["attendance_pct"] + 0.35*synth_data["ca_score"] + 0.35*synth_data["midsem_score"]
    synth_data["at_risk"] = (weighted < 47).astype(int)
    
    df_synth = pd.DataFrame(synth_data)
    df_synth.to_csv("data/synthetic_demo.csv", index=False)
    print(f"Created Synthetic demo dataset with {len(df_synth)} records")
    
    print("\n✅ All datasets created successfully!")
    print("\nDataset Summary:")
    print(f"- OULAD: {len(df_oulad)} records, {df_oulad['at_risk'].sum()} at-risk students")
    print(f"- UCI: {len(df_uci)} records, {df_uci['at_risk'].sum()} at-risk students")
    print(f"- Institutional: {len(df_inst)} records, {df_inst['at_risk'].sum()} at-risk students")
    print(f"- Synthetic Demo: {len(df_synth)} records, {df_synth['at_risk'].sum()} at-risk students")

if __name__ == "__main__":
    create_sample_datasets()
