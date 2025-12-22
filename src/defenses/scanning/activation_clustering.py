"""
Activation Clustering for Backdoor Detection

This module implements the Activation Clustering defense, which analyzes 
neural network activations to identify segments of data that may be poisoned.

References:
- Chen et al., "Activation Clustering: Detecting Backdoor Attacks in Deep Neural Networks," 2018.
"""

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from src.defenses.base_defense import BaseDefense

class ActivationClustering(BaseDefense):
    """
    Activation Clustering scanner for identifying poisoned samples in a dataset.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize Activation Clustering.
        
        Args:
            config: Configuration dictionary.
                   Keys: num_clusters, pca_components
        """
        if config is None:
            config = {
                "num_clusters": 2,
                "pca_components": 10
            }
            
        super().__init__(config)
        
        self.num_clusters = config.get("num_clusters", 2)
        self.pca_components = config.get("pca_components", 10)
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def get_activations(
        self, 
        model: nn.Module, 
        dataloader: torch.utils.data.DataLoader,
        layer_name: Optional[str] = None
    ) -> np.ndarray:
        """
        Extract activations from the model.
        Usually the layer before the final softmax.
        """
        model.eval()
        model.to(self.device)
        
        activations = []
        
        def hook(module, input, output):
            activations.append(output.detach().cpu().numpy())
            
        # If no layer name provided, we try to guess the last layer
        if layer_name is None:
            # For many models, the last module is the FC layer
            target_layer = list(model.modules())[-2] if len(list(model.modules())) > 1 else list(model.modules())[-1]
        else:
            target_layer = dict(model.named_modules())[layer_name]
            
        handle = target_layer.register_forward_hook(hook)
        
        with torch.no_grad():
            for images, _ in dataloader:
                _ = model(images.to(self.device))
                
        handle.remove()
        
        # Flatten and concatenate
        act_array = np.concatenate([a.reshape(a.shape[0], -1) for a in activations], axis=0)
        return act_array

    def analyze_activations(self, activations: np.ndarray) -> Dict[str, Any]:
        """
        Perform PCA and K-Means clustering on activations.
        """
        # PCA for dimensionality reduction
        pca = PCA(n_components=min(self.pca_components, activations.shape[1]))
        reduced_acts = pca.fit_transform(activations)
        
        # K-Means clustering
        kmeans = KMeans(n_clusters=self.num_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(reduced_acts)
        
        # Analyze clusters
        counts = np.bincount(labels)
        cluster_0_size = counts[0]
        cluster_1_size = counts[1] if len(counts) > 1 else 0
        
        # Heuristic: Small cluster often indicates poisoning
        ratio = min(cluster_0_size, cluster_1_size) / (max(cluster_0_size, cluster_1_size) + 1e-8)
        
        return {
            "labels": labels,
            "cluster_sizes": counts.tolist(),
            "ratio": ratio,
            "is_suspicious": ratio < 0.1 # Example threshold
        }

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        # This is a dataset/batch-level defense
        return False

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        return input_data

if __name__ == "__main__":
    print("Testing Activation Clustering...")
    
    class DummyModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.fc1 = nn.Linear(3*32*32, 64)
            self.fc2 = nn.Linear(64, 10)
        def forward(self, x):
            x = torch.relu(self.fc1(x.view(x.size(0), -1)))
            return self.fc2(x)
            
    model = DummyModel()
    
    # 90 clean samples, 10 poisoned samples (outliers)
    data = torch.randn(100, 3, 32, 32)
    dataset = torch.utils.data.TensorDataset(data, torch.zeros(100))
    dataloader = torch.utils.data.DataLoader(dataset, batch_size=20)
    
    ac = ActivationClustering()
    activations = ac.get_activations(model, dataloader)
    results = ac.analyze_activations(activations)
    print(f"Cluster sizes: {results['cluster_sizes']}")
    print(f"Is suspicious: {results['is_suspicious']}")
