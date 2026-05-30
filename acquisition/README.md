# acqTool
acqTool is a simple tool for self-labeling.

## :books: Usage

![acqTool Interface](./images/acqToolPic.PNG)

The Tool have the main window (left) and setting window (right).

#### :arrow_right: Main Window

In this window it is possible to choose the label to be assigned to the key points during the acquisition.
The start button enables the point saving process.
The process ends with the stop button.
Below a text panel for the output messages.

#### :arrow_right: Setting Window

In the setting window you can:
- change the output path of the files,
- change the output type (pkl or json),
- change the saving sequence. At each stop or when the app closes,
- enable the maximum number of acquisitions for each "start".
To save the changes, press the Save button.

#### :arrow_right: Output format

#### :small_blue_diamond: pkl
  
  - Keypoints vector output: ![](https://latex.codecogs.com/svg.image?[[x_{1},y_{1},...,x_{n},y_{n}]_{1},...,[x_{1},y_{1},...,x_{n},y_{n}]_{k}]) 
  
  - Class vector output: ![](https://latex.codecogs.com/svg.image?[c_{1},...,c_{n}])
  
#### :small_blue_diamond: json
  
  - Non implemented yet.

## :rocket: Launch

### GUI Mode
```bash
python py/acqMain.py
```
The tool will open the main GUI for live acquisition from the camera.

### Batch Mode
```bash
python py/acqMain.py -i path/to/image1.jpg path/to/image2.png -l my_label
```
Or process an entire directory:
```bash
python py/acqMain.py -i path/to/images_dir/
```
- `-i`, `--images`: List of image paths or a directory containing images (.jpg, .jpeg, .png).
- `-l`, `--label`: (Optional) The label to assign to the detected keypoints. 
    - If provided, this label is used for all images.
    - If omitted and a directory is provided, the **subdirectory names** within that directory will be used as labels (e.g., `images_dir/classA/img.jpg` will be labeled `classA`).
    - Images in the root of the provided directory default to `batch_processed`.

The results will be saved in the `output/` directory as `.pkl` files.

__Note__: The current version support only [_Mediapipe_](https://github.com/google/mediapipe) model and [_Hand_](https://google.github.io/mediapipe/solutions/hands) type.

## :hammer: Technologies
- python 3.8.11
- tkinter 8.6
- opencv 4.5.5
- mediapipe
- threading
- os
- pickle

## :mag: Project status 
#### v0.1.1
- Added interface and a mediapipe support for hand detection.
#### v0.1.12
- Bugfix.
#### v0.2
- Removed bug on keypoint acquisition
- Added recap window after save new settings
___

## :page_facing_up: License

This project is released under the [GNU General Public License v3.0](LICENSE)
