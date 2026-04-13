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
import czitools
import sys

# create directories

path = Path(__file__).resolve().parent.parent
sys.path.append(str(path))
programs = path/'programs/'
data_path = path/'data/'

# import own programs

import programs.databases.database as db
import programs.read_czi.czi_read as czi_read
import programs.rgb_split.rgb_split as rgb_split
import programs.pic_split.pic_split as pic_split
# import yolo.yolo
# import coords.coords

# create/activate database
# cd programs

conn = sqlite3.connect('czi_imgs_tiles.db')
cur = conn.cursor()


#%% czi part

# preparing directory to find czi



# save czi in database

def czi_in_db():
    try:
        db.look_czis_list()
        print('Is your czi in the list?')
        check = input('If no, press 0 : ')
        if check == '0':
    
            czi_name = input('Your czis name : ')   # doesnt need string input
            db.new_czi(czi_name)
            
        else:
            return

    except:
        czi_name = input('Your czis name : ')   # doesnt need string input
        db.new_czi(czi_name)
        
    else:
        return

# choose czi from list

def choose_czi():

    cur.execute("SELECT czi_name FROM czis")        # benötigt vorher bereits ein new_czi
    conn.commit()
    result = cur.fetchall()
    
    for (i, row) in enumerate(result, start=1):
        print(i, row[0])
    
    n = int(input('Which czi-file? '))
    
    return(result[n-1][0])          # returns name
    
# czi_name = 'B3+CHIR_d2x2-FAv-Spy650.czi'        # here to test

def display_channels_main():
    path_czi = data_path/'czi_data/' # Ordnerpfad zu den czi
    czi_name = db.choose_czi()
    czi_read.display_channels(czi_name, path_czi)
    return czi_name

# read new czi to img

def czi_read_main(path):
    czi_name = db.choose_czi()
    czi_read.czisave(czi_name , path)     # erste czi auslesen


#%% RGB-Part


def rgb_split_main(data_path):
    while True:
        czi_name = display_channels_main()
        channel = int(input('Which channel? '))
        take_path = data_path/('pics_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        try:        
            try:
                os.mkdir(save_path)         # full path
            except:
                os.mkdir(data_path/('rgb_data/' + czi_name))        # step before full image path, needs czi
                os.mkdir(save_path)
        except:
            exist = 1
            print(str(save_path) + ' exists')
    
        if exist == 1:
            print('Need to overwrite rgb-images?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
                
        rgb_split.imsplitsave(take_path, save_path)     # happens if it doesnt exist
        break


#%% Pic-Split-Part


def pic_split_main(data_path):
    while True:
        czi_name = display_channels_main()
        channel = int(input('Which channel? '))
        take_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        try:        
            try:
                os.mkdir(save_path)
            except:
                os.mkdir(data_path/('split_data/' + czi_name))
                os.mkdir(save_path)
        except:
            exist = 1
            print(str(save_path) + ' exists')
    
        if exist == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
                
        pic_split.split_directory(take_path, save_path, channel, czi_name)
        break










