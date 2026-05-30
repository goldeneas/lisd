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

    def get_mediapipe_keypoints(self, landmark, window_w, window_h):
        if self.model_type == "Hand":
            vector = []
            for markers in landmark:
                for mark in markers:
                    vector.append(mark.x * window_w)
                    vector.append(mark.y * window_h)
            return vector
        return []

    def process_images(self, image_data):
        """
        image_data: List of (image_path, label) tuples.
        """
        current_label = None
        self.output_vectors = []
        self.output_classes = []
        
        for img_path, label in image_data:
            # If label changes and we have data, save current batch
            if current_label is not None and label != current_label:
                if self.output_vectors:
                    self.save_outputs(current_label)
                    self.output_vectors = []
                    self.output_classes = []
            
            current_label = label
            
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
            
            if results.hand_landmarks:
                vector = self.get_mediapipe_keypoints(results.hand_landmarks, cv2image.shape[1], cv2image.shape[0])
                self.output_vectors.append(vector)
                self.output_classes.append(label)
                print(f"Processed {img_path}: Hand detected with label '{label}'.")
            else:
                print(f"Processed {img_path}: No hand detected.")
        
        # Save the last batch
        if self.output_vectors:
            self.save_outputs(current_label)
        else:
            print("No vectors captured in the final batch, nothing to save.")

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
