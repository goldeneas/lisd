import os
import shutil
import glob
import cv2
import numpy as np
import time
import concurrent.futures
import matplotlib.pyplot as plt
from sklearn.metrics import (confusion_matrix, ConfusionMatrixDisplay, 
                             accuracy_score, precision_recall_fscore_support)
from keras.models import load_model

def preprocess_hand(frame):
    """
    Isolates the hand using HSV colors, crops it, and applies a black background.
    Matches the logic in tm_hand_predictor.py.
    """
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Skin color range in HSV
    lower_skin = np.array([0, 20, 70], dtype=np.uint8)
    upper_skin = np.array([20, 255, 255], dtype=np.uint8)

    # Create mask
    mask = cv2.inRange(hsv, lower_skin, upper_skin)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)

    # Contours
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return None

    # Largest contour
    max_contour = max(contours, key=cv2.contourArea)

    if cv2.contourArea(max_contour) < 2000:
        return None

    # Bounding Box and margin
    x, y, w, h = cv2.boundingRect(max_contour)
    margin = 20
    h_img, w_img, _ = frame.shape
    x_min = max(0, x - margin)
    y_min = max(0, y - margin)
    x_max = min(w_img, x + w + margin)
    y_max = min(h_img, y + h + margin)

    # Crop and apply mask
    cropped_frame = frame[y_min:y_max, x_min:x_max]
    cropped_mask = mask[y_min:y_max, x_min:x_max]
    final_processed_hand = cv2.bitwise_and(cropped_frame, cropped_frame, mask=cropped_mask)

    return final_processed_hand

def process_single_image(img_path):
    """
    Reads, preprocesses, and resizes a single image for the TM model.
    Returns the preprocessed image array or None if hand detection failed.
    """
    try:
        frame = cv2.imread(img_path)
        if frame is None:
            return None, "read_error"
        
        processed = preprocess_hand(frame)
        if processed is None:
            return None, "no_hand"
            
        resized = cv2.resize(processed, (224, 224), interpolation=cv2.INTER_AREA)
        img_array = np.asarray(resized, dtype=np.float32)
        img_array = (img_array / 127.5) - 1.0
        
        return img_array, None
    except Exception as e:
        return None, f"error: {str(e)}"

def run_evaluation(dataset_dir, models_dir, output_plot_path, output_stats_path, artifact_plot_path=None, artifact_stats_path=None):
    # 1. Setup Models Directory and Copy Files if necessary
    src_model_dir = os.path.join(os.path.dirname(models_dir), "tm_model")
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)
        print(f"Created model directory: {models_dir}")
        
    for filename in ["keras_model.h5", "labels.txt"]:
        src_file = os.path.join(src_model_dir, filename)
        dest_file = os.path.join(models_dir, filename)
        if os.path.exists(src_file) and not os.path.exists(dest_file):
            shutil.copy2(src_file, dest_file)
            print(f"Copied {filename} to {models_dir}")
            
    model_path = os.path.join(models_dir, "keras_model.h5")
    labels_path = os.path.join(models_dir, "labels.txt")
    
    if not os.path.exists(model_path) or not os.path.exists(labels_path):
        raise FileNotFoundError(f"Model or labels file not found in {models_dir} or {src_model_dir}.")

    # 2. Read Labels
    labels_map = {}
    with open(labels_path, "r") as f:
        for line in f:
            parts = line.strip().split(" ", 1)
            if len(parts) == 2:
                idx, name = parts
                labels_map[name.lower()] = int(idx)
                
    ordered_labels = [k for k, v in sorted(labels_map.items(), key=lambda item: item[1])]
    print(f"Model classes: {ordered_labels}")

    # 3. Find Images
    valid_extensions = ('.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff', '.gif')
    image_paths_with_labels = []
    
    for root, _, files in os.walk(dataset_dir):
        for f in files:
            if f.lower().endswith(valid_extensions):
                # Class name is the immediate parent directory name
                true_label = os.path.basename(root).lower()
                if true_label in labels_map:
                    image_paths_with_labels.append((os.path.join(root, f), true_label))
                    
    if not image_paths_with_labels:
        print(f"No valid images found in {dataset_dir} matching model classes.")
        return

    print(f"Found {len(image_paths_with_labels)} total images matching labels.")
    
    # 4. Load Model
    print("Loading Teachable Machine Keras model...")
    t_start = time.time()
    model = load_model(model_path, compile=False)
    print(f"Model loaded in {time.time() - t_start:.2f} seconds.")

    # 5. Process in Chunks to save RAM (avoiding Out-Of-Memory with 18k images)
    chunk_size = 1000
    y_true = []
    y_pred = []
    
    skipped_stats = {"read_error": 0, "no_hand": 0, "other_error": 0}
    skipped_by_class = {label: 0 for label in ordered_labels}
    total_by_class = {label: 0 for label in ordered_labels}
    
    num_chunks = (len(image_paths_with_labels) + chunk_size - 1) // chunk_size
    print(f"Processing in {num_chunks} chunks of {chunk_size} images using ThreadPoolExecutor...")
    
    total_preprocess_time = 0.0
    total_inference_time = 0.0
    
    for i in range(0, len(image_paths_with_labels), chunk_size):
        chunk = image_paths_with_labels[i:i + chunk_size]
        print(f"Chunk {i//chunk_size + 1}/{num_chunks}...")
        
        t0_chunk = time.time()
        chunk_imgs = []
        chunk_y_true = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
            futures = {
                executor.submit(process_single_image, path): (path, true_label)
                for path, true_label in chunk
            }
            
            for future in concurrent.futures.as_completed(futures):
                path, true_label = futures[future]
                total_by_class[true_label] += 1
                try:
                    img_array, error_type = future.result()
                    if error_type is None:
                        chunk_imgs.append(img_array)
                        chunk_y_true.append(true_label)
                    else:
                        if error_type == "read_error":
                            skipped_stats["read_error"] += 1
                        elif error_type == "no_hand":
                            skipped_stats["no_hand"] += 1
                            skipped_by_class[true_label] += 1
                        else:
                            skipped_stats["other_error"] += 1
                except Exception as e:
                    skipped_stats["other_error"] += 1
                    
        total_preprocess_time += (time.time() - t0_chunk)
        
        if chunk_imgs:
            X_batch = np.array(chunk_imgs, dtype=np.float32)
            
            t0_inf = time.time()
            preds = model(X_batch, training=False).numpy()
            total_inference_time += (time.time() - t0_inf)
            
            pred_indices = np.argmax(preds, axis=1)
            for idx, pred_idx in enumerate(pred_indices):
                pred_label = ordered_labels[pred_idx]
                y_pred.append(pred_label)
                y_true.append(chunk_y_true[idx])
                
            del X_batch
        del chunk_imgs
        del chunk_y_true

    print("\nEvaluation completed!")
    total_processed = len(y_true)
    total_skipped = skipped_stats["read_error"] + skipped_stats["no_hand"] + skipped_stats["other_error"]
    print(f"Total Images: {len(image_paths_with_labels)}")
    print(f"Processed (Valid): {total_processed}")
    print(f"Skipped: {total_skipped} (No hand: {skipped_stats['no_hand']}, Read errors: {skipped_stats['read_error']}, Others: {skipped_stats['other_error']})")
    
    if not y_true:
        print("No valid predictions obtained. Cannot compute confusion matrix or statistics.")
        return

    # 6. Compute Metrics
    accuracy = accuracy_score(y_true, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=ordered_labels, zero_division=0
    )
    
    # Per-class detailed stats
    class_stats = {}
    for idx, label in enumerate(ordered_labels):
        correct = sum(1 for yt, yp in zip(y_true, y_pred) if yt == label and yp == label)
        tot = total_by_class[label]
        skip = skipped_by_class[label]
        val = tot - skip
        
        class_stats[label] = {
            "total": tot,
            "skipped": skip,
            "valid": val,
            "correct": correct,
            "accuracy": (correct / val) if val > 0 else 0.0,
            "precision": precision[idx],
            "recall": recall[idx],
            "f1": f1[idx]
        }

    # Top misclassified pairs
    misclassifications = {}
    for yt, yp in zip(y_true, y_pred):
        if yt != yp:
            pair = (yt, yp)
            misclassifications[pair] = misclassifications.get(pair, 0) + 1
    sorted_misclass = sorted(misclassifications.items(), key=lambda x: x[1], reverse=True)

    # 7. Generate & Save Confusion Matrix Plot
    cm = confusion_matrix(y_true, y_pred, labels=ordered_labels)
    fig, ax = plt.subplots(figsize=(15, 15), dpi=300)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=ordered_labels)
    # Default plot style without custom cmap
    disp.plot(ax=ax, xticks_rotation='vertical')
    ax.grid(False)
    plt.xlabel("Predicted Label", fontsize=14, fontweight='bold', labelpad=10)
    plt.ylabel("True Label", fontsize=14, fontweight='bold', labelpad=10)
    plt.tight_layout()
    
    # Save local plot
    plt.savefig(output_plot_path, dpi=300)
    print(f"Saved confusion matrix plot to: {output_plot_path}")
    
    # Save artifact plot
    if artifact_plot_path:
        os.makedirs(os.path.dirname(artifact_plot_path), exist_ok=True)
        plt.savefig(artifact_plot_path, dpi=300)
        print(f"Saved artifact confusion matrix plot to: {artifact_plot_path}")
        
    plt.close()

    # 8. Generate Statistics Markdown
    avg_inf_time = (total_inference_time / total_processed) if total_processed > 0 else 0.0
    skip_rate = (total_skipped / len(image_paths_with_labels)) * 100
    
    md_content = f"""# 📊 Teachable Machine Model Evaluation Report

This report summarizes the performance of the Teachable Machine model on the sign language dataset.

> [!NOTE]
> The evaluation uses HSV skin color segmentation for preprocessing. Images without a clear hand region (contour area < 2000 pixels) are automatically skipped, matching the inference preprocessing pipeline.

## 📈 Executive Summary

| Metric | Value |
| :--- | :--- |
| **Total Images in Dataset** | {len(image_paths_with_labels)} |
| **Valid Images (Processed)** | {total_processed} |
| **Skipped Images (No Hand Detected)** | {total_skipped} ({skip_rate:.2f}%) |
| **Overall Accuracy (on Valid Images)** | **{accuracy * 100:.2f}%** |
| **Total Preprocessing Time** | {total_preprocess_time:.2f}s |
| **Total Inference Time** | {total_inference_time:.2f}s |
| **Avg Inference Time per Image** | {avg_inf_time * 1000:.2f} ms |

---

## 🔀 Top 10 Misclassifications

These are the most common letter confusion errors made by the model.

| Rank | True Label | Predicted Label | Error Count |
| :---: | :---: | :---: | :---: |
"""
    
    for idx, (pair, count) in enumerate(sorted_misclass[:10]):
        md_content += f"| {idx+1} | **{pair[0].upper()}** | **{pair[1].upper()}** | {count} |\n"
        
    md_content += """
---

## 📋 Per-Class Performance Breakdown

Detailed statistics for each class directory.

| Class | Total Images | Skipped | Valid | Correct | Accuracy (Valid) | Precision | Recall | F1-Score |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
"""

    for label in ordered_labels:
        stats = class_stats[label]
        md_content += (f"| **{label.upper()}** | {stats['total']} | {stats['skipped']} | {stats['valid']} | "
                       f"{stats['correct']} | {stats['accuracy']*100:.2f}% | {stats['precision']:.3f} | "
                       f"{stats['recall']:.3f} | {stats['f1']:.3f} |\n")
        
    md_content += "\n---\n\n"
    
    # Save local markdown stats
    with open(output_stats_path, "w") as f:
        f.write(md_content)
    print(f"Saved stats report to: {output_stats_path}")
    
    # Save artifact markdown stats
    if artifact_stats_path:
        os.makedirs(os.path.dirname(artifact_stats_path), exist_ok=True)
        with open(artifact_stats_path, "w") as f:
            f.write(md_content)
        print(f"Saved artifact stats report to: {artifact_stats_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    workspace_dir = os.path.dirname(base_dir)
    
    dataset_dir = os.path.join(workspace_dir, "dataset")
    models_dir = os.path.join(base_dir, "tm_models")
    
    output_plot = os.path.join(base_dir, "tm_confusion_matrix.png")
    output_stats = os.path.join(base_dir, "tm_stats.md")
    
    # Artifact paths using the current conversation ID
    artifact_id = "68152913-2236-4bf3-bd45-288c2198c534"
    artifact_dir = f"/Users/nicola/.gemini/antigravity-cli/brain/{artifact_id}"
    artifact_plot = os.path.join(artifact_dir, "tm_confusion_matrix.png")
    artifact_stats = os.path.join(artifact_dir, "tm_stats.md")
    
    print("Starting evaluation...")
    run_evaluation(
        dataset_dir=dataset_dir,
        models_dir=models_dir,
        output_plot_path=output_plot,
        output_stats_path=output_stats,
        artifact_plot_path=artifact_plot,
        artifact_stats_path=artifact_stats
    )
