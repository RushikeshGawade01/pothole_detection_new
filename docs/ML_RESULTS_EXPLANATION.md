# ML Results Explanation (Simple)

After training and evaluation, you will get:

- `ml_model/artifacts/best.pt`: your trained YOLOv8 model
- `ml_model/artifacts/training_logs.csv`: epoch-wise training logs
- `ml_model/artifacts/confusion_matrix.png`: confusion matrix image
- `ml_model/artifacts/evaluation_metrics.json`: accuracy, precision, recall, F1

## Confusion Matrix meaning
The confusion matrix has 4 boxes:
- True Positive (TP): model correctly said pothole
- True Negative (TN): model correctly said no pothole
- False Positive (FP): model said pothole but actually no pothole
- False Negative (FN): model missed a real pothole

## Metrics
- Accuracy: overall correct predictions
- Precision: among predicted potholes, how many are truly potholes
- Recall: among true potholes, how many the model found
- F1-score: balance between precision and recall

Formula:

- Accuracy = (TP + TN) / (TP + TN + FP + FN)
- Precision = TP / (TP + FP)
- Recall = TP / (TP + FN)
- F1 = 2 * (Precision * Recall) / (Precision + Recall)

In simple terms:
- High precision = fewer false alarms
- High recall = fewer missed potholes
- High F1 = good balance for real-world use
