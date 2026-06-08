# master branch
# commit other branches, then merge

# import all packages
# install first

import torch    # used in another pack
import numpy as np
from pathlib import Path
import os
import aicspylibczi as asczi
import cv2        # via opencv
from PIL import Image, PngImagePlugin
import sqlite3
import math
from ultralytics import YOLO
import sys

# test to create from phone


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
import programs.yolo.yolo as yolo
import programs.coords.coords as coords

# create/activate database
# cd programs

# conn = sqlite3.connect('czi_imgs_tiles.db')
# cur = conn.cursor()


#%% czi part

# preparing directory to find czi



# save czi in database

def czi_in_db():
    try:
        db.look_czis_list()             # fails without existing, jumps to except
        
        print('Is your czi in the list?')
        check = input('If no, press 0 : ')
        if check == '0':
    
            czi_name = input('Your czis name : ')   # doesnt need string input
            db.new_czi(czi_name)
            
        else:
            return

    except:                 # for if db.look_czis_list fails bc the db doesnt exist
        czi_name = input('Your czis name : ')   # creates a new db if needed
        db.new_czi(czi_name)
        
    else:
        return




# choose czi from list


def display_channels_main(data_path):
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
        czi_name = display_channels_main(data_path)
        channel = int(input('Which channel? '))
        take_path = data_path/('pics_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = yolo.build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        rgb_split.rgbsplitsave(take_path, save_path)     # happens if it doesnt exist
        break


#%% Pic-Split-Part


def pic_split_main(data_path):
    while True:
        czi_name = display_channels_main(data_path)
        channel = int(input('Which channel? '))
        take_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = yolo.build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        pic_split.split_directory(take_path, save_path, channel, czi_name)
        break




#%% YOLO

def yolo_main(data_path):
    while True:
        czi_name = db.choose_czi()
        channel = 2
        take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('yolo_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = yolo.build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        listed_pics = sorted(os.listdir(take_path))
        
        # mby use other train
        train61 = path/'programs/yolo/yolomodelle/train61/weights/last.pt'    # .pt == pretrained
        model = YOLO(train61)
        class_labels = ['mitosis', 'apoptosis']

        for pic in listed_pics:     # each pic needs an os.mkdir
            pic_take = take_path/pic
            pic_save = save_path/pic
            yolo.draw_boxes(pic_take, pic_save, model, class_labels)
        
        break




#%% coords


def coords_main(data_path):
    while True:
        czi_name = db.choose_czi()
        channel = 2
        take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('marked_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = yolo.build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        listed_pics = sorted(os.listdir(take_path))
        
        
        









#%% all in one go, no save

# every regular .py without the print/save
#   only return
# choose a czi?

# needed in row(path):
    # data_path = path
    # czi_in_db()
    # czi_read_main(path)
    # rgb_split_main()
    # pic_split_main()
    # yolo_main()
    # coords_main()
    # save coords_db


# czi_read

# czisave(czi_name, data_path):
    
czi_name = 'B2+CTRL_d2x2-FAv-Spy650.czi'
czi_path = data_path/'czi_data'/str(czi_name)
czi_here = asczi.CziFile(str(czi_path))
num_channels = czi_here.get_dims_shape()[0]['C'][1]
time = czi_here.get_dims_shape()[0]['T'][1]
czi_part, _ = czi_here.read_image()
czi_id = db.get_czis_id(czi_name)


#%% read_czi-test

czi_readed = czi_read.read_czi(czi_name, path)





#%%




def czi_to_tiles(czi_name, data_path):
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_namelist = os.listdir(data_path/'czi_data')
    channel = int(input('Which channel? '))-1
    img_list = []
    all_splitted = []
    czi_here = asczi.CziFile(str(czi_path))
    time = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list = []
    img_id_list = []
    
    
    if czi_name in czi_namelist:
        
        for t in range(time):
            # img = imgarr_all[t]#*100
            img = imgarr_all[t]*100 # Image.fromarray(imgarr_all[t]*100)
            img_name = ('pic_'+str(int(t+1)).zfill(2))
            img_here = tuple([czi_name, channel, img_name])
            # img_id = db.get_img_id(img_here)
            img_list.append(img)
            # img_id_list.append(img_id)
            
            
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays

    all_splitted = []

    for t in range(len(rgb_list)):
        img = rgb_list[t]
        img_id = img_id_list[t]

        splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, channel, img_id)
        
        # need to get splitted into image
        
        # db.set_img_czi(img_id, czi_id)
        all_splitted.append(splitted)

        coord_pairing = []
        for n in range(len(tile_names)):
            coord_pairing.append([tile_names[n], tile_coords_all[n]])   # same format in czi


    czi_tile_list = []

    # image, first tuple thing	# first in itself, second tuple thing
    for times in all_splitted:
        t = times[0]
        img_tile_list = []
        for col in range(len(t)):
            for line in range(len(t[0])):
                tile_here = t[col][line][:]
                tile_img = Image.fromarray(tile_here, 'RGB')
                # tile = []
                # tile.append(tile_img)
                img_tile_list.append(tile_img)
        czi_tile_list.append(img_tile_list)


    return(czi_tile_list, coord_pairing)        # list of PIL, list of [name, start_coords]




def czi_to_coords(czi_name, data_path):
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    czi_namelist = os.listdir(data_path/'czi_data')
    channel = int(input('Which channel? '))-1
    time = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    # czi_id = db.get_czis_id(czi_name)
    
    img_list = []
    img_id_list = []

    try:
        for t in range(time):
            img = imgarr_all[t]*100
            img_name = ('pic_'+str(int(t+1)).zfill(2))
            img_here = tuple([czi_name, channel, img_name])
            img_id = db.get_img_id(img_here)
            # db.set_img_czi(img_id, czi_id)
            img_list.append(img)
            img_id_list.append(img_id)

    except sqlite3.OperationalError as IndexError:
        for t in range(time):
            img = imgarr_all[t]*100
            img_name = ('pic_'+str(int(t+1)).zfill(2))
            db.new_img(img_name, channel, czi_name)
            img_here = tuple([czi_name, channel, img_name])
            img_id = db.get_img_id(img_here)
            # db.set_img_czi(img_id, czi_id)
            img_list.append(img)
            img_id_list.append(img_id)
            
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays

    # state: large image in rgb

    all_splitted = []

    for t in range(len(rgb_list)):
        img = rgb_list[t]
        img_id = img_id_list[t]

        splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, channel, img_id)

        
        # db.set_img_czi(img_id, czi_id)
        all_splitted.append(splitted)

    # state: tiles in rgb

    coord_pairing = []
    for n in range(len(tile_names)):
        coord_pairing.append([tile_names[n], tile_coords_all[n]])   # same format in czi


    # yolo-part

    train61 = data_path/'yolo_data/yolomodels/train61/weights/last.pt'    # .pt == pretrained
    # later change to own
    model = YOLO(train61)


    results_imgs = coords.img_coords_list(all_splitted, coord_pairing, model)    # needs array
    # maybe need all_splitted again

    coords_by_img = []

    for img in range(len(results_imgs)):
        full_img_coords = []
        for tile in range(len(results_imgs[img])):
            tile_coords = results_imgs[img][tile][1]
            full_img_coords = full_img_coords + list(tile_coords)
            img_coords_sorted = sorted(full_img_coords, key=lambda full_img_coords : full_img_coords[1])
        coords_by_img.append(img_coords_sorted)

    # cut doubles
    for img in coords_by_img:       # ==in range 67
        for c in range(len(img) - 1, 0, -1):       # c = any coord_pair
            if img[c][0] in range(img[c-1][0]-50,img[c-1][0]+50) and img[c][1] in range(img[c-1][1]-50,img[c-1][1]+50):
                del(img[c])   
 
    return(coords_by_img, tile_names)       # list of imgs


#%% load new channel




(czi_name, data_path, coords_by_img)



# start like splitting
czi_path = data_path/'czi_data'/str(czi_name)
czi_namelist = os.listdir(data_path/'czi_data')
channel = int(input('Which channel? '))-1
img_list = []
all_splitted = []
czi_here = asczi.CziFile(str(czi_path))
time = czi_here.get_dims_shape()[0]['T'][1]
czi_part, _ = czi_here.read_image()
imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
# czi_id = db.get_czis_id(czi_name)

img_list = []

if czi_name in czi_namelist:
    
    for t in range(time):
        # img = imgarr_all[t]#*100
        img = imgarr_all[t]*100 # Image.fromarray(imgarr_all[t]*100)
        img_name = ('pic_'+str(int(t+1)).zfill(2))
        img_here = tuple([czi_name, channel, img_name])
        # img_id = db.get_img_id(img_here)
        img_list.append(img)
        # img_id_list.append(img_id)




# circle
radius = 50     # later input

for t in range(time):

img_here = img_list[t]
coords_in_img = np.array(coords_by_img[t])     # list of arrays
img_areas = []
y , x = np.ogrid[-radius:radius+1, -radius:radius+1]    # circle mask to overlay
mask = x**2 + y**2 <= radius**2     # circle

for cs in range(len(coords_in_img)):
    
    cx, cy = coords_in_img[cs][0] , coords_in_img[cs][1]		# center, whole array being a [100,100]

    area = img_here[cy-radius:cy+radius+1, cx-radius:cx+radius+1]
    
    values = area[mask]      # = in circle
    
    img_areas.append(values)




#%% GUI



