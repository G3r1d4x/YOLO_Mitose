# master branch

from pathlib import Path
import os
import aicspylibczi as asczi
from ultralytics import YOLO
import sys
import mysql.connector
# import sqlite3
from PIL import Image
# import cv2
import numpy as np
# import csv
# import torch
from openpyxl import Workbook
import datetime
import gc

# create directories

path = Path(__file__).resolve().parent.parent
sys.path.append(str(path))
programs = path/'programs/'
data_path = path/'data'
db_name = 'czi_imgs_tiles'

# import own programs

import programs.databases.database as db
import programs.read_czi.czi_read as czi_read
import programs.rgb_split.rgb_split as rgb_split
import programs.pic_split.pic_split as pic_split
# import programs.yolo.yolo as yolo
import programs.coords.coords as coords
import programs.read_areas.read_areas as read_areas


czi_name = 'B3+CHIR_d2x2-FAv-Spy650.czi'
read_channel = 2
look_channel = 1
confi_min = 45
confi_max = 55
modelname = 'model_final.pt'
train_name = 'yolo_models/' + modelname
train_path = data_path/train_name
model = YOLO(train_path)
class_labels = []

for i in range(len(model.names)):
    class_labels.append(model.names[i])
    
radius = 3
timespan = 7
chosen_area = 'czi'

def build_direc(save_path):
    while True:
        try:
            os.mkdir(str(save_path).rsplit('/',1)[0].rsplit('/',1)[0])  # save_path-2
        except FileExistsError:
            try:
                os.mkdir(str(save_path).rsplit('/',1)[0])  # save_path-1
            except FileExistsError:
                try:
                    os.mkdir(str(save_path))
                    break
                except FileExistsError:
                    break




#%% czi part

def czi_in_db():
    try:
        czi_list = db.look_czis_list()             # fails without existing, jumps to except
        # print('id, name')
        # for row in czi_list:
        #     print(row)
            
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

def display_channels_main(data_path):
    path_czi = data_path/'czi_data/' # Ordnerpfad zu den czi
    czi_name = db.choose_czi()
    czi_read.display_channels(czi_name, path_czi)
    return czi_name

# read new czi to img

def czi_read_main(path):
    czi_name = db.choose_czi()
    czi_read.czisave(czi_name , data_path)     # erste czi auslesen


#%% RGB-Part


def rgb_split_main(data_path):
    while True:
        czi_name = display_channels_main(data_path)
        channel = int(input('Which channel? '))
        take_path = data_path/('pics_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = build_direc(save_path)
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
        exist = build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        pic_split.split_directory(take_path, save_path, channel, czi_name)
        break




#%% YOLO

# def yolo_main(data_path):
#     while True:
#         czi_name = db.choose_czi()
#         channel = 2
#         take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
#         save_path = data_path/('yolo_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
#         exist = build_direc(save_path)
#         if int(exist) == 1:
#             print('Need to overwrite tiles?')
#             check = input('If no, press 0 : ')
#             if check == '0':
#                 break       # to leave before second
#         listed_pics = sorted(os.listdir(take_path))
        
#         # mby use other train
#         train61 = path/'programs/yolo/yolomodelle/train61/weights/last.pt'    # .pt == pretrained
#         model = YOLO(train61)
#         class_labels = ['mitosis', 'apoptosis']

#         for pic in listed_pics:     # each pic needs an os.mkdir
#             pic_take = take_path/pic
#             pic_save = save_path/pic
#             yolo.draw_boxes(pic_take, pic_save, model, class_labels)
        
#         break




#%% coords


def coords_main(data_path):
    while True:
        czi_name = db.choose_czi()
        channel = 2
        take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('marked_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        exist = build_direc(save_path)
        if int(exist) == 1:
            print('Need to overwrite tiles?')
            check = input('If no, press 0 : ')
            if check == '0':
                break       # to leave before second
        listed_pics = sorted(os.listdir(take_path))
        


#%% big functions

# czi_name = 'B2+CTRL_d2x2-FAv-Spy650.czi'

def list_imgs(tiem, imgarr_all, czi_name, czi_id, channel):
    img_list = []
    img_id_list = []
    # img_here = None

    try:
        for t in range(tiem):
            img = imgarr_all[t]*42
            img_name = ('frame_'+str(int(t+1)).zfill(4))
            db.new_img(img_name, channel, t, czi_name, czi_id)
            img_here = tuple([czi_name, channel, img_name])
            img_id = db.get_img_id(img_here)
            img_list.append(img)
            img_id_list.append(img_id)

    except (mysql.connector.errors.ProgrammingError, mysql.connector.errors.IntegrityError, IndexError, mysql.connector.errors.DatabaseError, mysql.connector.errors.InternalError):
        for t in range(tiem):
            img = imgarr_all[t]*10
            img_name = ('frame_'+str(int(t+1)).zfill(4))
            img_here = tuple([czi_name, channel, img_name])
            img_id = db.get_img_id(img_here)
            img_list.append(img)
            img_id_list.append(img_id)
    
    return(list(img_list), list(img_id_list))


def czi_to_tiles(czi_name, data_path):
    while True:
        try:
            print('Current czis : ')
            db.look_czis_list()
            break
        except mysql.connector.errors.ProgrammingError:
            czi_name = input('Your czis name : ')
            db.new_czi(czi_name)
            czi_read.czisave(czi_name , data_path.parent)
            break
    
    print('Need to read a new CZI?')
    check = input('If yes, press 1 : ')
    
    if check == '1':

        # czi_in_db()
        czi_name = input('Your czis name : ')
        db.new_czi(czi_name)
        czi_read.czisave(czi_name , data_path.parent)

    print('Work on which CZI ?')
    czi_name = display_channels_main(data_path)
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))

    channel = int(input('Read which channel? '))-1
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list, img_id_list = list_imgs(tiem, imgarr_all, czi_name, czi_id, channel)            
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays

    # state: large image in rgb

    all_splitted = []

    for t in range(len(rgb_list)):
        img = rgb_list[t]
        img_id = img_id_list[t]

        splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, channel, img_id) # , img_id

        # db.set_img_czi(img_id, czi_id)
        all_splitted.append(splitted)       # splitted = all_splitted of img
    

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




def czi_to_coords(data_path):
    # coords by img
    while True:
        try:
            print('Current czis : ')
            db.look_czis_list()
            break
        except mysql.connector.errors.ProgrammingError:
            czi_name = input('Your czis name : ')
            db.new_czi(czi_name)
            czi_read.czisave(czi_name , data_path.parent)
            break
    
    print('Need to read a new CZI?')
    check = input('If yes, press 1 : ')
    
    if check == '1':
    
        # czi_in_db()
        czi_name = input('Your czis name : ')
        db.new_czi(czi_name)
        czi_read.czisave(czi_name , data_path.parent)
    
    print('Work on which CZI ?')
    czi_name = display_channels_main(data_path)
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    
    channel = int(input('Read which channel? '))-1
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list, img_id_list = list_imgs(tiem, imgarr_all, czi_name, czi_id, channel)
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays
    
    # state: large image in rgb
    
    splitted_img_list = []
    
    for t in range(len(rgb_list)):
        img = rgb_list[t]
        img_id = img_id_list[t]
    
        splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, channel, img_id) # , img_id
    
        # db.set_img_czi(img_id, czi_id)
        splitted_img_list.append([splitted, img_id])       # splitted = all_splitted of img
        
    # state: tiles in rgb
    
    
    tile_basics = []
    for n in range(len(tile_names)):
        tile_basics.append([tile_names[n], tile_coords_all[n]])   # same format in czi
    
    # yolo-part
    
    need_conf = int(input('How correct classification in % ? '))/100
    
    results_imgs = coords.img_coords_list(splitted_img_list, tile_basics, model, need_conf, class_labels)    # needs array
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
                
    return(coords_by_img)

    # save as txt for later read




def area_means(coords_by_img):
    czi_name = display_channels_main(data_path)
    channel = int(input('Which channel? '))-1
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    # czi_namelist = os.listdir(data_path/'czi_data')
    tiem = czi_here.get_dims_shape()[0]['T'][1]-2       # -2 from the rgb-overlay
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list, img_id_list = list_imgs(tiem, imgarr_all, czi_name, czi_id, channel)
            
    areae = read_areas.area_detecting(coords_by_img, img_list, channel)

    return(areae)

    # save the areas


def full_process(data_path, model, class_labels):
    # coords by img
    while True:
        try:
            print('Current czis : ')
            db.look_czis_list()
            break
        except mysql.connector.errors.ProgrammingError:
            czi_name = input('Your czis name : ')
            db.new_czi(czi_name)
            czi_read.czisave(czi_name , data_path.parent)
            break
    
    print('Need to read a new CZI?')
    check = input('If yes, press 1 : ')
    
    if check == '1':

        # czi_in_db()
        czi_name = input('Your czis name : ')
        db.new_czi(czi_name)
        czi_read.czisave(czi_name , data_path.parent)

    print('Work on which CZI ?')
    czi_name = display_channels_main(data_path)
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))

    channel = int(input('Read which channel? '))-1
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list, img_id_list = list_imgs(tiem, imgarr_all, czi_name, czi_id, channel)
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays

    # state: large image in rgb

    splitted_img_list = []

    for t in range(len(rgb_list)):
        img = rgb_list[t]
        img_id = img_id_list[t]

        splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, channel, img_id) # , img_id

        # db.set_img_czi(img_id, czi_id)
        splitted_img_list.append([splitted, img_id])       # splitted = all_splitted of img
        
    # state: tiles in rgb
    

    tile_basics = []
    for n in range(len(tile_names)):
        tile_basics.append([tile_names[n], tile_coords_all[n]])   # same format in czi

    # yolo-part

    need_conf = int(input('How correct classification in % ? '))/100

    results_imgs = coords.img_coords_list(splitted_img_list, tile_basics, model, need_conf, class_labels)    # needs array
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
 
    
    # other channel

    print(' \n ~~~~~~~~~~~~~~~~~~~~ \n ')
    channel = int(input('Detect on which channel? '))-1
    czi_path = data_path/'czi_data'/str(czi_name)

    imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
            
    areae = read_areas.area_detecting(coords_by_img, img_list, img_id_list)

    return(areae)





#%% for GUI


def czi_read_gui(data_path, czi_name):
    czi_read.czi_read(czi_name, data_path)     # erste czi auslesen
    db.new_czi(czi_name)
    

def rgb_split_gui(data_path, czi_name, channel):
    while True:
        take_path = data_path/('pics_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        build_direc(save_path)
        rgb_split.rgbsplitsave(take_path, save_path)     # happens if it doesnt exist
        break

def pic_split_gui(data_path, czi_name, channel):
    while True:
        take_path = data_path/('rgb_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        build_direc(save_path)
        pic_split.split_directory(take_path, save_path, channel, czi_name)
        break

# def yolo_main_gui(data_path, czi_name, channel, model, class_labels):
#     while True:
#         take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
#         save_path = data_path/('yolo_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
#         build_direc(save_path)
#         listed_pics = sorted(os.listdir(take_path))

#         for pic in listed_pics:     # each pic needs an os.mkdir
#             pic_take = take_path/pic
#             pic_save = save_path/pic
#             yolo.draw_boxes(pic_take, pic_save, model, class_labels)
#         break


def coords_main_gui(data_path, czi_name, channel):
    while True:
        take_path = data_path/('split_data/' + czi_name + '/channel_' + str(channel))              # takes everything, needs specific img/czi
        save_path = data_path/('marked_data/' + czi_name + '/channel_' + str(channel))      # add mkdir
        build_direc(save_path)
        listed_pics = sorted(os.listdir(take_path))




























# czi_name = 'B2+CTRL_d2x2-FAv-Spy650.czi'

def czi_to_coords_gui(data_path, czi_name, read_channel, confi_min, confi_max, model, modelname):

    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    
    try:
        db.new_czi(czi_name, czi_here)
        
    except (mysql.connector.errors.ProgrammingError, mysql.connector.errors.IntegrityError):
        print('already saved czi')
    
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = list(czi_part[0, 0, :, (int(read_channel)-1), 0, :, ])  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list_read, img_id_list_read = list_imgs(tiem, imgarr_all, czi_name, czi_id, read_channel)
    
    rgb_list = rgb_split.rgb_split(img_list_read)    # arrays
    
    # state: large image in rgb
    
    splitted_img_list = []
    
    for t in range(len(rgb_list)):
        try:
            img = rgb_list[t]
            img_id = img_id_list_read[t]
            splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, read_channel, img_id)
            splitted_img_list.append([splitted, img_id])       # splitted = all_splitted of img
            
        except mysql.connector.errors.IntegrityError:
            img = rgb_list[t]
            img_id = img_id_list_read[t]
            splitted, tile_coords_all = pic_split.create_image_exist(img, img_id, read_channel)
            tile_names = db.get_tiles_from_image(img_id)
            splitted_img_list.append([splitted, img_id])
    
    # state: tiles in rgb
    
    tile_basics = []
    for n in range(len(tile_names)):
        tile_basics.append([tile_names[n], tile_coords_all[n]])   # same format in czi
    
    # yolo-part

    results_imgs = coords.img_coords_list(splitted_img_list, tile_basics, model, modelname, confi_min, confi_max, class_labels, czi_name)    # needs array
    # list of [tile_name, [new_point_list]]
    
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
                if img[c][1][0] in range(img[c-1][1][0]-50,img[c-1][1][0]+50) and img[c][1][1] in range(img[c-1][1][1]-50,img[c-1][1][1]+50):
                    print(img[c])
                    del(img[c])
    
    coords_of_all = []
    
    i = 1
    for coordlist in coords_by_img:
        for c in coordlist:
            try:
                db.new_point(c[0], c[1], c[2], c[3], c[4], c[5])
                coords_of_all.append(c)
            except mysql.connector.errors.IntegrityError:
                print('already saved point ', i)
                i += 1
                break
                
    db.create_table_points()
    
    return(coords_of_all, img_list_read, img_id_list_read)
    print('finished coords from', czi_name)



def coords_to_timeseries_gui(data_path, czi_name, look_channel, read_channel, radius, timespan, class_labels):
    
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    
    try:
        db.new_czi(czi_name, czi_here)
        
    except (mysql.connector.errors.ProgrammingError, mysql.connector.errors.IntegrityError):
        print('already saved czi')
    
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    czi_id = db.get_czis_id(czi_name)
    
    coords_of_all = db.coords_from_czi(czi_name)
    
    imgarr_read = list(czi_part[0, 0, :, (int(read_channel)-1), 0, :, ])
    imgarr_look = list(czi_part[0, 0, :, (int(look_channel)-1), 0, :, ])
    img_list_read, img_id_list_read = list_imgs(tiem, imgarr_read, czi_name, czi_id, read_channel)
    img_list_look, img_id_list_look = list_imgs(tiem, imgarr_look, czi_name, czi_id, look_channel)

    radius = int(radius)
    timeseries_read = read_areas.area_fulltime_czi(img_list_read, radius, img_id_list_read, czi_name, read_channel, read_channel)
    timeseries_look = read_areas.area_fulltime_czi(img_list_look, radius, img_id_list_look, czi_name, read_channel, look_channel)

    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    today = datetime.datetime.today().strftime('%Y%m%d')
    slide_types = ['info', 'channel_read', 'channel_look']

    # xlsx
    wb = Workbook()
    wb.remove(wb.active)    # del 'Sheet'
    point_id_list = db.get_csv_point_list(czi_name)
    for slide_name in slide_types:
        if slide_name == 'info': 
            ws_info = wb.create_sheet(slide_name)
            ws_info.append(['point id', 'czi', 'frame', 'coord x','y', 'type', 'confidence', 'rating'])
            point_list = db.points_for_list(czi_name)
            for point_id, point in zip(point_id_list, point_list):
                ws_info.append([point_id] + point)
        
        elif slide_name == 'channel_read': 
            ws_read = wb.create_sheet(slide_name)
            ws_read.append(['point id', 'coord x','y', 'grey values'])
            for point_id, coord, row in zip(point_id_list, coords_of_all, timeseries_read):
                german_row = [f'{x:.2f}'.replace('.', ',') for x in row]    # for german | . to , | , to ;
                ws_read.append([point_id, coord[0] , coord[1]] + german_row)
            
        elif slide_name == 'channel_look': 
            ws_look = wb.create_sheet(slide_name)
            ws_look.append(['point id', 'coord x','y', 'grey values'])
            for point_id, coord, row in zip(point_id_list, coords_of_all, timeseries_look):
                german_row = [f'{x:.2f}'.replace('.', ',') for x in row]    # for german | . to , | , to ;
                ws_look.append([point_id, coord[0] , coord[1]] + german_row)
    wb.save(str(csv_name_base + today + '.xlsx'))

    read_areas.timespan_czi(img_list_read, img_id_list_read, radius, timespan, class_labels, czi_name, 'read' , read_channel, today)
    read_areas.timespan_czi(img_list_look, img_id_list_read, radius, timespan, class_labels, czi_name, 'look' , read_channel, today)         
    
    gc.collect()
    return(timeseries_look)



def czi_to_area_gui(data_path, czi_name, read_channel, look_channel, confi_min, confi_max, model, modelname, class_labels, radius, timespan, czi_img_area):
    
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = czi_part[0, 0, :, (read_channel-1), 0, :, ]  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list, img_id_list = list_imgs(tiem, imgarr_all, czi_name, czi_id, read_channel)
            
    rgb_list = rgb_split.rgb_split(img_list)    # arrays
    
    # state: large image in rgb
    
    splitted_img_list = []
    
    for t in range(len(rgb_list)):
        try:
            img = rgb_list[t]
            img_id = img_id_list[t]
            splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, read_channel, img_id)
            splitted_img_list.append([splitted, img_id])       # splitted = all_splitted of img
            
        except mysql.connector.errors.IntegrityError:
            img = rgb_list[t]
            img_id = img_id_list[t]
            splitted, tile_coords_all = pic_split.create_image_exist(img, img_id, read_channel)
            tile_names = db.get_tiles_from_image(img_id)
            splitted_img_list.append([splitted, img_id])
    
    # state: tiles in rgb
    
    tile_basics = []
    for n in range(len(tile_names)):
        tile_basics.append([tile_names[n], tile_coords_all[n]])   # same format in czi
    
    # yolo-part

    results_imgs = coords.img_coords_list(splitted_img_list, tile_basics, model, modelname, confi_min, confi_max, class_labels, czi_name)    # needs array
    # list of [tile_name, [new_point_list]]
    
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
                if img[c][1][0] in range(img[c-1][1][0]-50,img[c-1][1][0]+50) and img[c][1][1] in range(img[c-1][1][1]-50,img[c-1][1][1]+50):
                    print(img[c])
                    del(img[c])
    
    coords_of_all = []
    
    i = 1
    for coordlist in coords_by_img:
        for c in coordlist:
            try:
                db.new_point(c[0], c[1], c[2], c[3], c[4], c[5])
                coords_of_all.append(c)
            except mysql.connector.errors.IntegrityError:
                print('already saved point ', i)
                i += 1
                break
                
    db.create_table_points()
    
    print('finished coords from', czi_name)
    # other channel
    print('now searching in channel', look_channel)
    imgarr_all = czi_part[0, 0, :, look_channel, 0, :, ]  # correct (69, 1557, 2290)    
        
    radius = int (radius)
    
    if czi_img_area == 'czi':
        areae = read_areas.timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, class_labels)

    elif czi_img_area == 'img':
        areae = read_areas.timespan_image(coords_by_img, img_list, radius, img_id, timespan, class_labels)
        
    elif czi_img_area == 'area':
        areae = read_areas.timespan_area(coords, img_list, radius, img_id, timespan)
    
    return(areae)




def czi_to_timeseries_gui(data_path, czi_name, read_channel, look_channel, confi_min, confi_max, model, modelname, class_labels, radius, timespan):
    
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    
    try:
        db.new_czi(czi_name, czi_here)
        
    except (mysql.connector.errors.ProgrammingError, mysql.connector.errors.IntegrityError):
        print('already saved czi')
    
    tiem = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    imgarr_all = list(czi_part[0, 0, :, (int(read_channel)-1), 0, :, ])  # correct (69, 1557, 2290)
    czi_id = db.get_czis_id(czi_name)
    
    img_list_read, img_id_list_read = list_imgs(tiem, imgarr_all, czi_name, czi_id, read_channel)
    
    rgb_list = rgb_split.rgb_split(img_list_read)    # arrays
    
    # state: large image in rgb
    
    splitted_img_list = []
    
    for t in range(len(rgb_list)):
        try:
            img = rgb_list[t]
            img_id = img_id_list_read[t]
            splitted, tile_names, tile_coords_all = pic_split.tiles_from_czi(img, czi_name, read_channel, img_id)
            splitted_img_list.append([splitted, img_id])       # splitted = all_splitted of img
            
        except mysql.connector.errors.IntegrityError:
            img = rgb_list[t]
            img_id = img_id_list_read[t]
            splitted, tile_coords_all = pic_split.create_image_exist(img, img_id, read_channel)
            tile_names = db.get_tiles_from_image(img_id)
            splitted_img_list.append([splitted, img_id])
    
    # state: tiles in rgb
    
    tile_basics = []
    for n in range(len(tile_names)):
        tile_basics.append([tile_names[n], tile_coords_all[n]])   # same format in czi
    
    # yolo-part

    results_imgs = coords.img_coords_list(splitted_img_list, tile_basics, model, modelname, confi_min, confi_max, class_labels, czi_name)    # needs array
    # list of [tile_name, [new_point_list]]
    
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
                if img[c][1][0] in range(img[c-1][1][0]-50,img[c-1][1][0]+50) and img[c][1][1] in range(img[c-1][1][1]-50,img[c-1][1][1]+50):
                    print(img[c])
                    del(img[c])
    
    coords_of_all = []
    
    i = 1
    for coordlist in coords_by_img:
        for c in coordlist:
            try:
                db.new_point(c[0], c[1], c[2], c[3], c[4], c[5])
                coords_of_all.append(c)
            except mysql.connector.errors.IntegrityError:
                print('already saved point ', i)
                i += 1
                break
                
    db.create_table_points()
    
    
    
    # other channel

    # czi_path_look = data_path/'czi_data'/str(czi_name)

    # imgarr_all_look = czi_part[0, 0, :, look_channel, 0, :, ]  # correct (69, 1557, 2290)

    # get in csv
    imgarr_look = list(czi_part[0, 0, :, (int(look_channel)-1), 0, :, ])
    img_list_look, img_id_list_look = list_imgs(tiem, imgarr_look, czi_name, czi_id, look_channel)

    radius = int(radius)
    timeseries_read = read_areas.area_fulltime_czi(img_list_read, radius, img_id_list_read, czi_name, read_channel, read_channel)
    timeseries_look = read_areas.area_fulltime_czi(img_list_look, radius, img_id_list_look, czi_name, read_channel, look_channel)

    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    today = datetime.datetime.today().strftime('%Y%m%d')
    slide_types = ['info', 'channel_read', 'channel_look']

    # xlsx
    wb = Workbook()
    wb.remove(wb.active)    # del 'Sheet'
    point_id_list = db.get_csv_point_list(czi_name)
    for slide_name in slide_types:
        if slide_name == 'info': 
            ws_info = wb.create_sheet(slide_name)
            ws_info.append(['point id', 'czi', 'frame', 'coord x','y', 'type', 'confidence', 'rating'])
            point_list = db.points_for_list(czi_name)
            for point_id, point in zip(point_id_list, point_list):
                ws_info.append([point_id] + point)
        
        elif slide_name == 'channel_read': 
            ws_read = wb.create_sheet(slide_name)
            ws_read.append(['point id', 'coord x','y', 'grey values'])
            for point_id, coord, row in zip(point_id_list, coords_of_all, timeseries_read):
                german_row = [f'{x:.2f}'.replace('.', ',') for x in row]    # for german | . to , | , to ;
                ws_read.append([point_id, coord[1][0] , coord[1][1]] + german_row)
            
        elif slide_name == 'channel_look': 
            ws_look = wb.create_sheet(slide_name)
            ws_look.append(['point id', 'coord x','y', 'grey values'])
            for point_id, coord, row in zip(point_id_list, coords_of_all, timeseries_look):
                german_row = [f'{x:.2f}'.replace('.', ',') for x in row]    # for german | . to , | , to ;
                ws_look.append([point_id, coord[1][0] , coord[1][1]] + german_row)
    wb.save(str(csv_name_base + today + '.xlsx'))

    read_areas.timespan_czi(img_list_read, img_id_list_read, radius, timespan, class_labels, czi_name, 'read' , read_channel, today)
    read_areas.timespan_czi(img_list_look, img_id_list_read, radius, timespan, class_labels, czi_name, 'look' , read_channel, today)        
    
    
    
    print('saved ', czi_name)
    gc.collect()
    return(timeseries_look)


def mult_czi_to_timeseries_gui(data_path, czi_name, read_channel, look_channel, confi, model, modelname, class_labels, radius, timespan):
    czi_namelist = sorted(os.listdir(data_path/'czi_data'))
    for czi_name in czi_namelist:
        print('now reading ', czi_name)
        czi_to_timeseries_gui(data_path, czi_name, read_channel, look_channel, confi, model, modelname, class_labels, radius, timespan)
        

