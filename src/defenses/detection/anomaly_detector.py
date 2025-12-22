"""
Anomaly Detection Defense

This module implements anomaly detection to identify poisoned samples in datasets.
Uses statistical methods and clustering to detect outliers that may be poisoned.

Methods implemented:
1. Statistical outlier detection (Z-score, IQR)
2. DBSCAN clustering
3. Isolation Forest
4. Activation clustering (on model features)

References:
- Detecting Backdoor Attacks: Wang et al., 2019
- Spectral Signatures in Backdoor Attacks: Tran et al., 2018
"""

import numpy as np
import torch
import torch.nn as nn
from typing import Tuple, Optional, Dict, List, Any
from sklearn.ensemble import IsolationForest
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from src.defenses.base_defense import BaseDefense


class AnomalyDetector(BaseDefense):
    """
    Anomaly detection for identifying poisoned samples.

    Uses multiple methods to detect outliers in the dataset that may
    indicate data poisoning attacks.
    """

    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize anomaly detector.

        Args:
            config: Configuration dictionary.
                   Keys: method, contamination, threshold
        """
        if config is None:
            config = {
                "method": "isolation_forest",
                "contamination": 0.1,
                "threshold": None
            }
            
        super().__init__(config)
        
        self.method = config.get("method", "isolation_forest")
        self.contamination = config.get("contamination", 0.1)
        self.threshold = config.get("threshold", None)
        self.detector = None

        self.stats.update({
            "detected_samples": 0,
            "contamination": self.contamination
        })

    def fit(self, features: np.ndarray):
        """
        Fit anomaly detector on clean (or potentially poisoned) data.

        Args:
            features: Feature vectors (N, D) where N=samples, D=dimensions
        """
        if self.method == "isolation_forest":
            self.detector = IsolationForest(
                contamination=self.contamination,
                random_state=42
            )
            self.detector.fit(features)

        elif self.method == "dbscan":
            # DBSCAN doesn't have a fit method, we'll use it in detect()
            pass

        elif self.method == "statistical":
            # Calculate mean and std for z-score
            self.mean = np.mean(features, axis=0)
            self.std = np.std(features, axis=0) + 1e-8

        elif self.method == "pca":
            # Use PCA reconstruction error
            self.pca = PCA(n_components=min(50, features.shape[1]))
            self.pca.fit(features)

            # Calculate reconstruction errors on training data
            reconstructed = self.pca.inverse_transform(self.pca.transform(features))
            errors = np.mean((features - reconstructed) ** 2, axis=1)

            # Set threshold as mean + k*std
            if self.threshold is None:
                self.threshold = np.mean(errors) + 3 * np.std(errors)

    def detect(self, features: np.ndarray) -> np.ndarray:
        """
        Detect anomalies in features.

        Args:
            features: Feature vectors (N, D)

        Returns:
            Boolean array (N,) indicating anomalies (True = anomaly)
        """
        n_samples = len(features)

        if self.method == "isolation_forest":
            # Predict: -1 for outliers, 1 for inliers
            predictions = self.detector.predict(features)
            is_anomaly = predictions == -1

        elif self.method == "dbscan":
            # Use DBSCAN clustering
            clustering = DBSCAN(eps=0.5, min_samples=5)
            labels = clustering.fit_predict(features)

            # Points with label -1 are outliers
            is_anomaly = labels == -1

        elif self.method == "statistical":
            # Z-score based detection
            z_scores = np.abs((features - self.mean) / self.std)
            max_z = np.max(z_scores, axis=1)

            # Threshold for anomaly
            threshold = self.threshold if self.threshold else 3.0
            is_anomaly = max_z > threshold

        elif self.method == "pca":
            # PCA reconstruction error
            reconstructed = self.pca.inverse_transform(self.pca.transform(features))
            errors = np.mean((features - reconstructed) ** 2, axis=1)

            is_anomaly = errors > self.threshold

        else:
            raise ValueError(f"Unknown method: {self.method}")

        # Update statistics
        self.update_stats(total_inputs=len(features), attacks_detected=np.sum(is_anomaly))
        self.stats["detected_samples"] = np.sum(is_anomaly)

        return is_anomaly

    def detect_attack(self, input_data: torch.Tensor, **kwargs) -> bool:
        """
        Implementation of BaseDefense.detect_attack.
        """
        features = input_data.cpu().numpy().reshape(1, -1)
        return self.detect(features)[0]

    def defend(self, input_data: torch.Tensor, **kwargs) -> torch.Tensor:
        """
        Implementation of BaseDefense.defend.
        """
        if self.detect_attack(input_data):
            self.logger.warning("Anomaly detected in input!")
            # Example response: zero out or flag
            return torch.zeros_like(input_data)
        return input_data

    def detect_from_images(
        self,
        images: np.ndarray,
        feature_extractor: Optional[nn.Module] = None,
        device: str = "cpu"
    ) -> np.ndarray:
        """
        Detect anomalies directly from images using feature extraction.

        Args:
            images: Image array (N, C, H, W)
            feature_extractor: Model to extract features (if None, use simple features)
            device: Device for computation

        Returns:
            Boolean array indicating anomalies
        """
        if feature_extractor is not None:
            # Extract features using model
            feature_extractor.eval()
            features_list = []

            with torch.no_grad():
                for img in images:
                    img_tensor = torch.FloatTensor(img).unsqueeze(0).to(device)
                    features = feature_extractor(img_tensor)
                    features_list.append(features.cpu().numpy().flatten())

            features = np.array(features_list)

        else:
            # Use simple statistical features
            features = self._extract_simple_features(images)

        # Detect anomalies
        return self.detect(features)

    def _extract_simple_features(self, images: np.ndarray) -> np.ndarray:
        """
        Extract simple statistical features from images.

        Args:
            images: Image array (N, C, H, W)

        Returns:
            Feature array (N, D)
        """
        n_samples = len(images)
        features_list = []

        for img in images:
            # Flatten and compute statistics
            flat = img.flatten()

            feat = [
                np.mean(flat),           # Mean pixel value
                np.std(flat),            # Std pixel value
                np.min(flat),            # Min value
                np.max(flat),            # Max value
                np.median(flat),         # Median
                np.percentile(flat, 25), # Q1
                np.percentile(flat, 75), # Q3
            ]

            # Per-channel statistics
            for c in range(img.shape[0]):
                channel = img[c].flatten()
                feat.extend([
                    np.mean(channel),
                    np.std(channel)
                ])

            features_list.append(feat)

        return np.array(features_list)

    def evaluate(
        self,
        detected_anomalies: np.ndarray,
        true_poison_indices: np.ndarray,
        total_samples: int
    ) -> Dict[str, float]:
        """
        Evaluate detection performance.

        Args:
            detected_anomalies: Boolean array of detected anomalies
            true_poison_indices: Indices of actually poisoned samples
            total_samples: Total number of samples

        Returns:
            Dictionary with detection metrics
        """
        # Create ground truth array
        true_labels = np.zeros(total_samples, dtype=bool)
        true_labels[true_poison_indices] = True

        # Calculate metrics
        tp = np.sum(detected_anomalies & true_labels)        # True positives
        fp = np.sum(detected_anomalies & ~true_labels)       # False positives
        tn = np.sum(~detected_anomalies & ~true_labels)      # True negatives
        fn = np.sum(~detected_anomalies & true_labels)       # False negatives

        # Metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        accuracy = (tp + tn) / total_samples
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
        detection_rate = recall  # Same as recall

        metrics = {
            "detection_rate": detection_rate,
            "false_positive_rate": fpr,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "accuracy": accuracy,
            "true_positives": int(tp),
            "false_positives": int(fp),
            "true_negatives": int(tn),
            "false_negatives": int(fn)
        }

        return metrics

    def get_config(self) -> Dict:
        """Get detector configuration."""
        return {
            "defense_type": self.defense_type,
            "method": self.method,
            "contamination": self.contamination,
            "threshold": self.threshold
        }


# Example usage
if __name__ == "__main__":
    print("="*60)
    print("Anomaly Detection Defense Demonstration")
    print("="*60)

    # Create synthetic data
    n_clean = 900
    n_poison = 100
    n_features = 20

    # Clean samples (from normal distribution)
    clean_features = np.random.randn(n_clean, n_features)

    # Poisoned samples (shifted distribution)
    poison_features = np.random.randn(n_poison, n_features) + 2.0

    # Combine
    all_features = np.vstack([clean_features, poison_features])
    true_poison_indices = np.arange(n_clean, n_clean + n_poison)

    # Test different detection methods
    methods = ["isolation_forest", "statistical", "pca", "dbscan"]

    for method in methods:
        print(f"\n{'='*60}")
        print(f"Method: {method}")
        print("="*60)

        # Create detector
        detector = AnomalyDetector(config={"method": method, "contamination": 0.1})

        # Fit on all data (in practice, fit on clean data only)
        detector.fit(all_features)

        # Detect anomalies
        detected = detector.detect(all_features)

        # Evaluate
        metrics = detector.evaluate(detected, true_poison_indices, len(all_features))

        print(f"✅ Detection Results:")
        print(f"   - Detection Rate: {metrics['detection_rate']:.2%}")
        print(f"   - False Positive Rate: {metrics['false_positive_rate']:.2%}")
        print(f"   - Precision: {metrics['precision']:.2%}")
        print(f"   - Recall: {metrics['recall']:.2%}")
        print(f"   - F1-Score: {metrics['f1_score']:.2%}")
        print(f"   - Accuracy: {metrics['accuracy']:.2%}")

    print("\n" + "="*60)
    print("✅ Anomaly detection demonstration complete!")
    print("="*60)
