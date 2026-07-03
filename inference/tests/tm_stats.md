# 📊 Teachable Machine Model Evaluation Report

This report summarizes the performance of the Teachable Machine model on the sign language dataset.

> [!NOTE]
> The evaluation uses HSV skin color segmentation for preprocessing. Images without a clear hand region (contour area < 2000 pixels) are automatically skipped, matching the inference preprocessing pipeline.

## 📈 Executive Summary

| Metric | Value |
| :--- | :--- |
| **Total Images in Dataset** | 7196 |
| **Valid Images (Processed)** | 7192 |
| **Skipped Images (No Hand Detected)** | 4 (0.06%) |
| **Overall Accuracy (on Valid Images)** | **37.49%** |
| **Total Preprocessing Time** | 6.40s |
| **Total Inference Time** | 39.08s |
| **Avg Inference Time per Image** | 5.43 ms |

---

## 🔀 Top 10 Misclassifications

These are the most common letter confusion errors made by the model.

| Rank | True Label | Predicted Label | Error Count |
| :---: | :---: | :---: | :---: |
| 1 | **N** | **M** | 259 |
| 2 | **U** | **M** | 211 |
| 3 | **I** | **M** | 181 |
| 4 | **E** | **M** | 160 |
| 5 | **A** | **M** | 158 |
| 6 | **R** | **S** | 124 |
| 7 | **G** | **S** | 124 |
| 8 | **Z** | **J** | 106 |
| 9 | **Y** | **Z** | 101 |
| 10 | **R** | **M** | 95 |

---

## 📋 Per-Class Performance Breakdown

Detailed statistics for each class directory.

| Class | Total Images | Skipped | Valid | Correct | Accuracy (Valid) | Precision | Recall | F1-Score |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | 246 | 0 | 246 | 79 | 32.11% | 0.919 | 0.321 | 0.476 |
| **B** | 255 | 0 | 255 | 0 | 0.00% | 0.000 | 0.000 | 0.000 |
| **C** | 254 | 0 | 254 | 89 | 35.04% | 0.957 | 0.350 | 0.513 |
| **D** | 273 | 0 | 273 | 53 | 19.41% | 0.746 | 0.194 | 0.308 |
| **E** | 299 | 0 | 299 | 61 | 20.40% | 0.565 | 0.204 | 0.300 |
| **F** | 281 | 0 | 281 | 23 | 8.19% | 0.147 | 0.082 | 0.105 |
| **H** | 299 | 0 | 299 | 153 | 51.17% | 0.657 | 0.512 | 0.575 |
| **I** | 310 | 0 | 310 | 2 | 0.65% | 0.667 | 0.006 | 0.013 |
| **K** | 307 | 0 | 307 | 53 | 17.26% | 0.654 | 0.173 | 0.273 |
| **L** | 309 | 0 | 309 | 288 | 93.20% | 0.776 | 0.932 | 0.847 |
| **M** | 328 | 0 | 328 | 328 | 100.00% | 0.158 | 1.000 | 0.273 |
| **N** | 274 | 0 | 274 | 9 | 3.28% | 0.150 | 0.033 | 0.054 |
| **O** | 272 | 0 | 272 | 96 | 35.29% | 0.793 | 0.353 | 0.489 |
| **P** | 283 | 0 | 283 | 84 | 29.68% | 0.519 | 0.297 | 0.378 |
| **Q** | 309 | 0 | 309 | 199 | 64.40% | 0.713 | 0.644 | 0.677 |
| **R** | 302 | 0 | 302 | 12 | 3.97% | 0.364 | 0.040 | 0.072 |
| **T** | 287 | 0 | 287 | 259 | 90.24% | 0.423 | 0.902 | 0.576 |
| **U** | 328 | 0 | 328 | 19 | 5.79% | 0.731 | 0.058 | 0.107 |
| **V** | 275 | 0 | 275 | 142 | 51.64% | 0.793 | 0.516 | 0.626 |
| **W** | 314 | 0 | 314 | 269 | 85.67% | 0.721 | 0.857 | 0.783 |
| **X** | 312 | 0 | 312 | 19 | 6.09% | 1.000 | 0.061 | 0.115 |
| **Y** | 311 | 0 | 311 | 91 | 29.26% | 1.000 | 0.293 | 0.453 |
| **G** | 192 | 0 | 192 | 2 | 1.04% | 0.012 | 0.010 | 0.011 |
| **S** | 200 | 0 | 200 | 177 | 88.50% | 0.165 | 0.885 | 0.279 |
| **J** | 202 | 4 | 198 | 168 | 84.85% | 0.313 | 0.848 | 0.457 |
| **Z** | 174 | 0 | 174 | 21 | 12.07% | 0.114 | 0.121 | 0.117 |

---

