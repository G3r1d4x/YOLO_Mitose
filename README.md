# YOLO_Mitose
The git for the current Master Thesis of Horst Gerhard Reglich. The path from czi to detected mitosis in one of its many pictures, seen by YOLO.

Download this, put programs/ and data/ next to each other. Use main.py. Its path leads it to the directory above programs and data.

Currently without czi-file in the czi_data folder, because it is too large to upload. 

How to use:
1. Use czi_read.imsave on a czi file, stores single images in the pics_data directory
2. Use rgb_split.imsplitsave on the pics_data, needs 3 following images to combine the RGB-channels. Saves the combined image in the rgb_data directory
3. use pic_split on a png, splits it in 640x640 px pngs for further use in YOLO. Currently under construction to add in own folders and save the metadata for later use.

## Needed packages

### conda-verion:
conda create --name yolo-mitosis

conda install python 	# includes os, sqlite3, math, sys  
conda install pytorch::pytorch  
conda install anaconda::numpy  
conda install conda-forge::pathlib  
conda install conda-forge::aicspylibczi  
conda install conda-forge::opencv  
conda install conda-forge::pillow  
conda install conda-forge::ultralytics  

conda activate yolo-mitosis


### pip-version:  
pip install python 	# includes os, sqlite3, math, sys  
pip install pytorch  
pip install numpy  
pip install pathlib  
pip install aicspylibczi  
pip install opencv  
pip install pillow  
pip install ultralytics  


### docker
sudo docker build -t docker-image . 

sudo docker run -it --rm --name main docker-image





