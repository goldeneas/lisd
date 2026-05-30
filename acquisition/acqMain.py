#!/usr/bin/env python
# coding: utf-8

# In[3]:


import argparse
import os

def get_image_data(input_paths, provided_label):
    image_data = []
    default_label = provided_label if provided_label else "batch_processed"
    
    for path in input_paths:
        if os.path.isdir(path):
            # If label is provided, use it for all images in this directory
            # If not, use subdirectory names as labels
            for root, dirs, files in os.walk(path):
                for f in files:
                    if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                        img_path = os.path.join(root, f)
                        if provided_label:
                            label = provided_label
                        else:
                            rel_path = os.path.relpath(root, path)
                            if rel_path == ".":
                                label = "batch_processed"
                            else:
                                # Use the name of the subdirectory immediately inside 'path'
                                label = rel_path.split(os.sep)[0]
                        image_data.append((img_path, label))
        elif os.path.isfile(path):
            image_data.append((path, default_label))
            
    return image_data

def main():
    parser = argparse.ArgumentParser(description="Acquisition tool for keypoints.")
    parser.add_argument("-i", "--images", nargs='*', help="List of image paths or a directory for batch processing.")
    parser.add_argument("-l", "--label", type=str, default=None, help="Label for batch processed images. If omitted and -i is a directory, subdirectory names are used as labels.")
    args = parser.parse_args()

    if args.images:
        image_data = get_image_data(args.images, args.label)
        
        if image_data:
            from acqBatch import BatchProcessor
            bp = BatchProcessor(m_type="Hand")
            bp.process_images(image_data)
        else:
            print("No valid images found for processing.")
    else:
        from acqInterface import Interface
        g = Interface('python acquisition tool', 600, 400)
        g.set_mediapipe_model("Hand")
        g.__initGUI__()

if __name__ == '__main__':
    main()


# In[ ]:




