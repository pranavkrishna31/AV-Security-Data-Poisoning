"""
Sequential Anomaly Detection using LSTM

This module implements an LSTM-based detector to identify temporal 
anomalies in autonomous vehicle sensor streams (e.g., GPS trajectories, 
control command sequences).

The detector learns a model of 'normal' driving behavior and flags 
sequences that significantly deviate from predicted patterns.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Tuple, List, Optional, Dict
from src.defenses.base_defense import BaseDefense

class LSTMModel(nn.Module):
    """LSTM model for sequence prediction."""
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int, output_dim: int):
        super(LSTMModel, self).__init__()
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, output_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Initialize hidden state with zeros
        h0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim).to(x.device)
        c0 = torch.zeros(self.num_layers, x.size(0), self.hidden_dim).to(x.device)
        
        # Forward propagate LSTM
        out, _ = self.lstm(x, (h0, c0))
        
        # Decode the hidden state of the last time step
        out = self.fc(out[:, -1, :])
        return out

class LSTMDetector(BaseDefense):
    """
    LSTM-based sequential anomaly detector.
    
    Learns to predict the next state in a sequence and detects anomalies 
    based on prediction error.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize LSTM detector.
        
        Args:
            config: Configuration dictionary.
                   Keys: input_dim, hidden_dim, num_layers, seq_length, threshold_multiplier, device
        """
        if config is None:
            config = {
                "input_dim": 4,
                "hidden_dim": 64,
                "num_layers": 2,
                "seq_length": 10,
                "threshold_multiplier": 3.0,
                "device": "cpu"
            }
        
        super().__init__(config)
        
        self.input_dim = config.get("input_dim", 4)
        self.hidden_dim = config.get("hidden_dim", 64)
        self.num_layers = config.get("num_layers", 2)
        self.seq_length = config.get("seq_length", 10)
        self.threshold_multiplier = config.get("threshold_multiplier", 3.0)
        device_str = config.get("device", "cpu")
        self.device = torch.device(device_str if torch.cuda.is_available() or device_str == "cpu" else "cpu")
        
        self.model = LSTMModel(self.input_dim, self.hidden_dim, self.num_layers, self.input_dim).to(self.device)
        self.threshold = None
        self.error_history = []
        
        self.stats.update({
            "sequences_processed": 0,
            "anomalies_detected": 0
        })

    def train_model(
        self, 
        sequences: np.ndarray, 
        epochs: int = 10, 
        lr: float = 0.001, 
        batch_size: int = 32
    ):
        """
        Train the LSTM on clean sequences.
        
        Args:
            sequences: Array of shape (N, seq_length + 1, input_dim)
                       We use first 'seq_length' to predict the last one.
        """
        self.model.train()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        
        dataset = torch.utils.data.TensorDataset(
            torch.FloatTensor(sequences[:, :self.seq_length, :]),
            torch.FloatTensor(sequences[:, self.seq_length, :])
        )
        loader = torch.utils.data.DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        for epoch in range(epochs):
            total_loss = 0
            for x, y in loader:
                x, y = x.to(self.device), y.to(self.device)
                
                optimizer.zero_grad()
                output = self.model(x)
                loss = criterion(output, y)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
            
            # self.logger.info(f"Epoch {epoch+1}/{epochs}, Loss: {total_loss/len(loader):.6f}")

        # Set threshold based on training errors
        self.model.eval()
        with torch.no_grad():
            x_train = torch.FloatTensor(sequences[:, :self.seq_length, :]).to(self.device)
            y_train = torch.FloatTensor(sequences[:, self.seq_length, :]).to(self.device)
            preds = self.model(x_train)
            errors = torch.mean((preds - y_train)**2, dim=1).cpu().numpy()
            self.threshold = np.mean(errors) + self.threshold_multiplier * np.std(errors)
            self.error_history = errors.tolist()
            self.logger.info(f"Training complete. Threshold set to {self.threshold:.6f}")

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        """
        Implements BaseDefense.detect_attack.
        
        Args:
            input_data: Tensor of shape (seq_length + 1, input_dim) or (1, seq_length + 1, input_dim)
        """
        if self.threshold is None:
            raise ValueError("Model must be trained before detection.")
            
        data = input_data.cpu().numpy()
        if len(data.shape) == 3:
            data = data[0]
            
        return self.detect(data)

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Implements BaseDefense.defend.
        In this case, it returns the input if no attack, otherwise raises exception or returns zeroed tensor.
        """
        if self.detect_attack(input_data):
            self.logger.warning("Attack detected! Zeroing output for safety.")
            return torch.zeros_like(input_data)
        return input_data

    def detect(self, sequence: np.ndarray) -> bool:
        """
        Detect if the next point in a sequence is an anomaly.
        
        Args:
            sequence: Array of shape (seq_length + 1, input_dim)
        
        Returns:
            True if anomaly, False otherwise
        """
        if self.threshold is None:
            raise ValueError("Model must be trained before detection.")
            
        self.model.eval()
        x = torch.FloatTensor(sequence[:self.seq_length, :]).unsqueeze(0).to(self.device)
        y_true = torch.FloatTensor(sequence[self.seq_length, :]).unsqueeze(0).to(self.device)
        
        with torch.no_grad():
            y_pred = self.model(x)
            error = torch.mean((y_pred - y_true)**2).item()
            
        is_anomaly = error > self.threshold
        
        # Update stats
        self.update_stats(total_inputs=1, attacks_detected=1 if is_anomaly else 0)
        self.stats["sequences_processed"] += 1
        if is_anomaly:
            self.stats["anomalies_detected"] += 1
            
        return is_anomaly

    def save(self, path: str):
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'threshold': self.threshold,
            'input_dim': self.input_dim,
            'hidden_dim': self.hidden_dim,
            'num_layers': self.num_layers,
            'seq_length': self.seq_length
        }, path)

    def load(self, path: str):
        checkpoint = torch.load(path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.threshold = checkpoint['threshold']
        self.input_dim = checkpoint['input_dim']
        self.hidden_dim = checkpoint['hidden_dim']
        self.num_layers = checkpoint['num_layers']
        self.seq_length = checkpoint['seq_length']

if __name__ == "__main__":
    # Test script
    print("Testing LSTMDetector with synthetic trajectory data...")
    
    # Generate synthetic clean trajectory (sine wave)
    t = np.linspace(0, 100, 1000)
    x = np.sin(t)
    y = np.cos(t)
    data = np.stack([x, y], axis=1) # (1000, 2)
    
    seq_len = 10
    sequences = []
    for i in range(len(data) - seq_len - 1):
        sequences.append(data[i:i+seq_len+1])
    sequences = np.array(sequences)
    
    config = {
        "input_dim": 2,
        "seq_length": seq_len,
        "hidden_dim": 32,
        "num_layers": 1
    }
    detector = LSTMDetector(config=config)
    
    # Train on first 800 sequences
    detector.train_model(sequences[:800], epochs=5)
    
    # Test on remaining 200 normal sequences
    normal_anomalies = 0
    for i in range(800, 900):
        if detector.detect(sequences[i]):
            normal_anomalies += 1
    print(f"Normal sequences anomalies (False Positives): {normal_anomalies}/100")
    
    # Create anomalous sequence (sudden jump)
    anomaly_seq = sequences[900].copy()
    anomaly_seq[seq_len, 0] += 5.0 # Sudden shift in x
    
    is_anomaly = detector.detect(anomaly_seq)
    print(f"Artificial anomaly detected: {is_anomaly}")
