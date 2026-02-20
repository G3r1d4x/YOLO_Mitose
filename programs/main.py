# master branch
# commit other branches, then merge

# import all packages

import numpy as np
from pathlib import Path
import inspect
import os
import aicspylibczi as asczi
from PIL import Image, PngImagePlugin
from pathlib import Path
import cv2
import sqlite3
import math
import cvzone
from ultralytics import YOLO


# import own programs

import czi_read
import rgb_split
import pic_split
import yolo
import coords




# create directories

path = Path(__file__).resolve().parent.parent
data_path = path/'data'







#%% preparing directory to find czi



path_files = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe()))) + '/CZI_Files/' # Ordnerpfad zu den czi
files = []
for file in os.listdir(path_files):
    if file.endswith('.czi'):
        files.append(file)      # czi-namen

# print(files)


# aus data-ordner






#%% import own programs from others with __init__.py in it

# from folder import py


#%% czi-part
from P01_CZI import czi_look_test
# from P02_RGB_Split import RGB_split_test
# from P04_PIC_Split import pic_split_test

czi_look_test.imsave(path_files + files[0], path_files)     # erste czi auslesen


#%% RGB-Part

















#%% Pic-Split-Part














