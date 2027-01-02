
# DoubleCheck - CNN Evaluation Experiments

## Objective

The purpose of these experiments was to compare the
baseline and fine-tuned chess piece detection models
and determine how confidence thresholds affect
detection performance.

## Experimental Environment

- Google Colab
- NVIDIA T4 GPU
- Python
- TensorFlow and Keras
- Kaggle Chess Pieces and Board Detection dataset
- Random seed: 42
- IoU threshold: 0.50

## Dataset

- Training: 8,000 images
- Validation: 1,000 images
- Testing: 1,000 images

## Experimental Results

| Metric | Baseline | Fine-tuned |
|---|---:|---:|
| mAP50 | 29.7% | 40.6% |
| Precision | 13.0% | 39.9% |
| Recall | 66.1% | 48.3% |
| F1 Score | 21.75% | 43.71% |

## Confidence Threshold Experiments

Both models were evaluated on validation data using
confidence thresholds of 0.10, 0.25, and 0.50.

The best configuration among those tested was:

- Model: Fine-tuned CNN
- Confidence threshold: 0.25
- mAP50: 42.1%
- Precision: 40.2%
- Recall: 49.4%
- F1 Score: 44.33%

## Conclusion

Fine-tuning improved overall detection performance
and substantially reduced false-positive predictions.
However, recall decreased.

The fine-tuned model with a confidence threshold
of 0.25 provided the best balance between precision
and recall among the tested configurations.

## Graphs

![Model Comparison](graphs/model_comparison.png)

![Threshold Comparison](graphs/threshold_comparison.png)

## Limitations

The repository documents seed 42 for dataset splitting.
The original training configurations of both saved
models still require confirmation.

Only three confidence thresholds were investigated.
