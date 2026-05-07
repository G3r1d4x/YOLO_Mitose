# YOLO_Mitose
The git for the current Master Thesis of Horst Gerhard Reglich. The path from czi to detected mitosis in one of its many pictures, seen by YOLO.

Download this, put programs/ and data/ next to each other. Use main.py. Its path leads it to the directory above programs and data.

Currently without czi-file in the czi_data folder, because it is too large to upload. 

How to use:
1. Use czi_read.imsave on a czi file, stores single images in the pics_data directory
2. Use rgb_split.imsplitsave on the pics_data, needs 3 following images to combine the RGB-channels. Saves the combined image in the rgb_data directory
3. use pic_split on a png, splits it in 640x640 px pngs for further use in YOLO. Currently under construction to add in own folders and save the metadata for later use.
