"""
Metrics Utility

This module provides common metrics for evaluating attacks, defenses,
and perception models in autonomous vehicle security research.

Author: AV-Security-Data-Poisoning Team
Date: 2025-01-05
"""

import numpy as np
import torch
from typing import Dict, List, Tuple, Optional, Union
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    roc_auc_score,
    average_precision_score
)


class AttackMetrics:
    """
    Metrics for evaluating attack effectiveness.

    Example:
        >>> predictions_clean = [0, 1, 2, 3]
        >>> predictions_attacked = [1, 1, 1, 3]
        >>> asr = AttackMetrics.attack_success_rate(predictions_clean, predictions_attacked)
        >>> print(f"Attack Success Rate: {asr:.2%}")
    """

    @staticmethod
    def attack_success_rate(
        predictions_clean: Union[List, np.ndarray, torch.Tensor],
        predictions_attacked: Union[List, np.ndarray, torch.Tensor]
    ) -> float:
        """
        Calculate attack success rate (percentage of changed predictions).

        Args:
            predictions_clean: Predictions on clean data
            predictions_attacked: Predictions on attacked data

        Returns:
            Attack success rate as float in [0, 1]
        """
        predictions_clean = np.array(predictions_clean)
        predictions_attacked = np.array(predictions_attacked)

        if len(predictions_clean) == 0:
            return 0.0

        changed = np.sum(predictions_clean != predictions_attacked)
        return changed / len(predictions_clean)

    @staticmethod
    def targeted_attack_success_rate(
        predictions_attacked: Union[List, np.ndarray, torch.Tensor],
        target_class: int
    ) -> float:
        """
        Calculate targeted attack success rate.

        Args:
            predictions_attacked: Predictions on attacked data
            target_class: Target class for the attack

        Returns:
            Targeted attack success rate as float in [0, 1]
        """
        predictions_attacked = np.array(predictions_attacked)

        if len(predictions_attacked) == 0:
            return 0.0

        success = np.sum(predictions_attacked == target_class)
        return success / len(predictions_attacked)

    @staticmethod
    def misclassification_rate(
        predictions: Union[List, np.ndarray, torch.Tensor],
        ground_truth: Union[List, np.ndarray, torch.Tensor]
    ) -> float:
        """
        Calculate misclassification rate.

        Args:
            predictions: Model predictions
            ground_truth: True labels

        Returns:
            Misclassification rate as float in [0, 1]
        """
        predictions = np.array(predictions)
        ground_truth = np.array(ground_truth)

        if len(predictions) == 0:
            return 0.0

        incorrect = np.sum(predictions != ground_truth)
        return incorrect / len(predictions)

    @staticmethod
    def confidence_drop(
        confidences_clean: Union[List, np.ndarray, torch.Tensor],
        confidences_attacked: Union[List, np.ndarray, torch.Tensor]
    ) -> float:
        """
        Calculate average confidence drop due to attack.

        Args:
            confidences_clean: Confidence scores on clean data
            confidences_attacked: Confidence scores on attacked data

        Returns:
            Average confidence drop
        """
        confidences_clean = np.array(confidences_clean)
        confidences_attacked = np.array(confidences_attacked)

        if len(confidences_clean) == 0:
            return 0.0

        drop = confidences_clean - confidences_attacked
        return np.mean(drop)


class DefenseMetrics:
    """
    Metrics for evaluating defense effectiveness.

    Example:
        >>> clean_labels = [0, 0, 0, 0, 0]  # All clean
        >>> attack_labels = [1, 1, 1, 1, 1]  # All attacked
        >>> detected = [0, 1, 1, 1, 1]  # Defense predictions
        >>> metrics = DefenseMetrics.compute_detection_metrics(
        ...     clean_labels + attack_labels,
        ...     detected + detected
        ... )
        >>> print(f"Detection Rate: {metrics['detection_rate']:.2%}")
    """

    @staticmethod
    def compute_detection_metrics(
        true_labels: Union[List, np.ndarray, torch.Tensor],
        predicted_labels: Union[List, np.ndarray, torch.Tensor]
    ) -> Dict[str, float]:
        """
        Compute comprehensive detection metrics.

        Args:
            true_labels: True labels (0=clean, 1=attacked)
            predicted_labels: Predicted labels (0=clean, 1=attacked)

        Returns:
            Dictionary with metrics: accuracy, precision, recall, f1,
            detection_rate, false_positive_rate
        """
        true_labels = np.array(true_labels)
        predicted_labels = np.array(predicted_labels)

        # Basic metrics
        accuracy = accuracy_score(true_labels, predicted_labels)
        precision = precision_score(true_labels, predicted_labels, zero_division=0)
        recall = recall_score(true_labels, predicted_labels, zero_division=0)
        f1 = f1_score(true_labels, predicted_labels, zero_division=0)

        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(true_labels, predicted_labels).ravel()

        # Detection rate (True Positive Rate)
        detection_rate = tp / (tp + fn) if (tp + fn) > 0 else 0.0

        # False positive rate
        false_positive_rate = fp / (fp + tn) if (fp + tn) > 0 else 0.0

        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "detection_rate": detection_rate,
            "false_positive_rate": false_positive_rate,
            "true_positives": int(tp),
            "false_positives": int(fp),
            "true_negatives": int(tn),
            "false_negatives": int(fn)
        }

    @staticmethod
    def compute_roc_auc(
        true_labels: Union[List, np.ndarray, torch.Tensor],
        predicted_scores: Union[List, np.ndarray, torch.Tensor]
    ) -> float:
        """
        Compute ROC-AUC score.

        Args:
            true_labels: True labels (0=clean, 1=attacked)
            predicted_scores: Predicted probability scores

        Returns:
            ROC-AUC score
        """
        true_labels = np.array(true_labels)
        predicted_scores = np.array(predicted_scores)

        try:
            return roc_auc_score(true_labels, predicted_scores)
        except ValueError:
            return 0.0


class PerceptionMetrics:
    """
    Metrics for evaluating perception model performance.

    Example:
        >>> # Object detection evaluation
        >>> pred_boxes = [[10, 10, 50, 50], [60, 60, 100, 100]]
        >>> gt_boxes = [[12, 12, 52, 52], [65, 65, 105, 105]]
        >>> iou = PerceptionMetrics.compute_iou(pred_boxes[0], gt_boxes[0])
        >>> print(f"IoU: {iou:.3f}")
    """

    @staticmethod
    def compute_iou(
        box1: Union[List, np.ndarray],
        box2: Union[List, np.ndarray]
    ) -> float:
        """
        Compute Intersection over Union (IoU) for two bounding boxes.

        Args:
            box1: Bounding box [x1, y1, x2, y2]
            box2: Bounding box [x1, y1, x2, y2]

        Returns:
            IoU score
        """
        box1 = np.array(box1)
        box2 = np.array(box2)

        # Intersection
        x1 = max(box1[0], box2[0])
        y1 = max(box1[1], box2[1])
        x2 = min(box1[2], box2[2])
        y2 = min(box1[3], box2[3])

        intersection = max(0, x2 - x1) * max(0, y2 - y1)

        # Union
        area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
        area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
        union = area1 + area2 - intersection

        return intersection / union if union > 0 else 0.0

    @staticmethod
    def compute_map(
        predictions: List[Dict],
        ground_truths: List[Dict],
        iou_threshold: float = 0.5
    ) -> float:
        """
        Compute mean Average Precision (mAP) for object detection.

        Args:
            predictions: List of predictions [{boxes, scores, labels}]
            ground_truths: List of ground truths [{boxes, labels}]
            iou_threshold: IoU threshold for positive match

        Returns:
            mAP score

        Note:
            This is a simplified implementation. For production, use
            torchvision.ops or pycocotools.
        """
        # Simplified mAP calculation
        # TODO: Implement full COCO mAP calculation
        return 0.0

    @staticmethod
    def compute_pixel_accuracy(
        predictions: Union[np.ndarray, torch.Tensor],
        ground_truth: Union[np.ndarray, torch.Tensor]
    ) -> float:
        """
        Compute pixel-wise accuracy for semantic segmentation.

        Args:
            predictions: Predicted segmentation map
            ground_truth: Ground truth segmentation map

        Returns:
            Pixel accuracy
        """
        if isinstance(predictions, torch.Tensor):
            predictions = predictions.cpu().numpy()
        if isinstance(ground_truth, torch.Tensor):
            ground_truth = ground_truth.cpu().numpy()

        correct = np.sum(predictions == ground_truth)
        total = predictions.size

        return correct / total if total > 0 else 0.0

    @staticmethod
    def compute_miou(
        predictions: Union[np.ndarray, torch.Tensor],
        ground_truth: Union[np.ndarray, torch.Tensor],
        num_classes: int
    ) -> float:
        """
        Compute mean Intersection over Union (mIoU) for segmentation.

        Args:
            predictions: Predicted segmentation map
            ground_truth: Ground truth segmentation map
            num_classes: Number of classes

        Returns:
            Mean IoU across all classes
        """
        if isinstance(predictions, torch.Tensor):
            predictions = predictions.cpu().numpy()
        if isinstance(ground_truth, torch.Tensor):
            ground_truth = ground_truth.cpu().numpy()

        ious = []
        for cls in range(num_classes):
            pred_mask = predictions == cls
            gt_mask = ground_truth == cls

            intersection = np.logical_and(pred_mask, gt_mask).sum()
            union = np.logical_or(pred_mask, gt_mask).sum()

            if union > 0:
                ious.append(intersection / union)

        return np.mean(ious) if ious else 0.0


class PerformanceMetrics:
    """
    Metrics for evaluating system performance (latency, throughput, etc.).

    Example:
        >>> import time
        >>> start = time.time()
        >>> # ... run inference ...
        >>> latency = (time.time() - start) * 1000
        >>> print(f"Latency: {latency:.2f} ms")
    """

    @staticmethod
    def compute_fps(
        num_samples: int,
        elapsed_time: float
    ) -> float:
        """
        Compute frames per second (FPS).

        Args:
            num_samples: Number of samples processed
            elapsed_time: Elapsed time in seconds

        Returns:
            FPS
        """
        return num_samples / elapsed_time if elapsed_time > 0 else 0.0

    @staticmethod
    def compute_overhead_percentage(
        baseline_time: float,
        defense_time: float
    ) -> float:
        """
        Compute overhead percentage of defense.

        Args:
            baseline_time: Baseline inference time (no defense)
            defense_time: Inference time with defense

        Returns:
            Overhead percentage
        """
        if baseline_time == 0:
            return 0.0

        overhead = ((defense_time - baseline_time) / baseline_time) * 100
        return max(0.0, overhead)


# Convenience functions
def compute_attack_metrics(
    predictions_clean: np.ndarray,
    predictions_attacked: np.ndarray
) -> Dict[str, float]:
    """
    Compute all attack metrics.

    Args:
        predictions_clean: Predictions on clean data
        predictions_attacked: Predictions on attacked data

    Returns:
        Dictionary with attack metrics
    """
    asr = AttackMetrics.attack_success_rate(predictions_clean, predictions_attacked)

    return {
        "attack_success_rate": asr,
        "misclassification_rate": AttackMetrics.misclassification_rate(
            predictions_attacked, predictions_clean
        )
    }


def compute_defense_metrics(
    true_labels: np.ndarray,
    predicted_labels: np.ndarray
) -> Dict[str, float]:
    """
    Compute all defense metrics.

    Args:
        true_labels: True labels (0=clean, 1=attacked)
        predicted_labels: Predicted labels

    Returns:
        Dictionary with defense metrics
    """
    return DefenseMetrics.compute_detection_metrics(true_labels, predicted_labels)
