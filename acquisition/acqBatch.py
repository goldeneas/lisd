#!/usr/bin/env python
# coding: utf-8

import cv2
import os
import pickle
import datetime
import mediapipe as mp
from MediapipeModels import MediapipeHandModel
from mediapipe.tasks.python import vision

class BatchProcessor:
    def __init__(self, m_type='Hand'):
        self.model_type = m_type
        if m_type == 'Hand':
            self.mp_class = MediapipeHandModel(running_mode=vision.RunningMode.IMAGE)
            self.mp_model = self.mp_class.return_hand_model()
        else:
            raise ValueError(f"Model type {m_type} not supported for batch processing.")
        
        self.output_vectors = []
        self.output_classes = []
        self.prev_len = None

    def get_flattened_array(self, landmark):
        if self.model_type == "Hand":
            vector = []
            for markers in landmark:
                for mark in markers:
                    vector.append(mark.x)
                    vector.append(mark.y)
            return vector
        return []

    def process_images(self, image_data):
        """
        image_data: List of (image_path, label) tuples.
        """
        current_label = None
        self.output_vectors = []
        self.output_classes = []

        total_skipped = 0
        
        for img_path, label in image_data:
            # If label changes and we have data, save current batch
            if current_label is not None and label != current_label:
                if self.output_vectors:
                    self.save_outputs(current_label)
                    self.output_vectors = []
                    self.output_classes = []
            
            if not os.path.exists(img_path):
                print(f"Warning: Image not found at {img_path}")
                continue
                
            frame = cv2.imread(img_path)
            if frame is None:
                print(f"Warning: Could not read image at {img_path}")
                continue
                
            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2image)
            
            results = self.mp_model.detect(mp_image)

            if current_label != label:
                print(f"Processing label {label}...")

            current_label = label
            
            if results.hand_landmarks:
                vector = self.get_flattened_array(results.hand_landmarks)

                curr_len = len(vector)
                if not self.prev_len:
                    self.prev_len = curr_len

                if self.prev_len != curr_len:
                    print("\nWARNING! Found mismatching lengths")
                    print(f"Path is: {img_path}")
                    print(f"Current image landmark length: {curr_len}")
                    print(f"Was expecting length: {self.prev_len}")
                    print("SKIPPING...\n")
                    total_skipped += 1
                else:
                    self.output_vectors.append(vector)
                    self.output_classes.append(label)
            else:
                print(f"Processed {img_path}: No hand detected.")
        
        # Save the last batch
        if self.output_vectors:
            self.save_outputs(current_label)
        else:
            print("No vectors captured in the final batch, nothing to save.")

        print(f"Skipped a total of {total_skipped} images")

    def save_outputs(self, label, output_path="."):
        str_id = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        # Save in a subdirectory named after the label
        output_dir = os.path.join(output_path, "output", label)
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        vectors_out = os.path.join(output_dir, f"vectors_{str_id}_{len(self.output_vectors)}.pkl")
        classes_out = os.path.join(output_dir, f"classes_{str_id}_{len(self.output_vectors)}.pkl")

        with open(vectors_out, "wb") as v_outfile:
            pickle.dump(self.output_vectors, v_outfile)
        with open(classes_out, "wb") as c_outfile:
            pickle.dump(self.output_classes, c_outfile)
            
        print(f"Results for label '{label}' saved to {output_dir}")
        print(f"Vectors: {vectors_out}")
        print(f"Classes: {classes_out}")
