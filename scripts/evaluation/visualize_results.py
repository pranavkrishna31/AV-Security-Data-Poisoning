"""
Final Visualization Tools

This module generates publication-quality plots and charts for the 
final project report.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

def plot_attack_success_vs_defense(df: pd.DataFrame, output_path: str = "results/plots/asr_vs_defense.png"):
    """
    Generate bar chart comparing Attack Success Rate (ASR) with and without defenses.
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    plt.figure(figsize=(10, 6))
    sns.set_theme(style="whitegrid")
    
    # Process data
    # (Assuming columns: attack, defense_enabled, successful_attack)
    sns.barplot(data=df, x="attack", y="safety_violation", hue="defense_active")
    
    plt.title("Attack Impact: Baseline vs. Defended", fontsize=16)
    plt.ylabel("Safety Violation Rate (%)", fontsize=12)
    plt.xlabel("Attack Vector", fontsize=12)
    plt.ylim(0, 1.0)
    
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"Generated plot: {output_path}")

def plot_latency_distribution(df: pd.DataFrame, output_path: str = "results/plots/latency_dist.png"):
    """
    Generate plot showing system latency distribution.
    """
    plt.figure(figsize=(10, 6))
    sns.histplot(df['latency_ms'], kde=True, color='blue')
    
    plt.axvline(x=100.0, color='red', linestyle='--', label='Real-time Constraint (100ms)')
    plt.title("System Latency Distribution", fontsize=16)
    plt.xlabel("Latency (ms)", fontsize=12)
    plt.legend()
    
    plt.savefig(output_path, dpi=300)
    plt.close()
    print(f"Generated plot: {output_path}")

if __name__ == "__main__":
    # Test visualization with dummy data
    dummy_data = {
        "attack": ["Patch", "Patch", "GPS", "GPS"],
        "defense_active": [False, True, False, True],
        "safety_violation": [0.95, 0.05, 0.80, 0.10],
    }
    df = pd.DataFrame(dummy_data)
    
    # Note: latency needs its own DF or specific column mapping
    latency_df = pd.DataFrame({"latency_ms": np.random.normal(8.0, 2.0, 1000)})
    
    plot_attack_success_vs_defense(df)
    plot_latency_distribution(latency_df)
