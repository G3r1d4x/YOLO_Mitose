import numpy as np
import math
import os
import shutil
from ultralytics import YOLO
import sys
from pathlib import Path

root_path = Path('').resolve().parent.parent.parent.parent.parent.parent
path = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(path))
programs = path/'programs/'
data_path = root_path/'mnt/mydrive/czi_detect/'
epochs = 60
#%% funcs

def give_coords(in_tile, class_labels, img_id, coords_start, czi_name, modelname, max_conf):           # point coords in 640x640 tiles
    x0 = coords_start[0]   
    y0 = coords_start[1]
    coords_all = []
    for r in in_tile:
        boxes = r.boxes
        for box in boxes:
            conf = math.ceil((box.conf[0] * 100)) / 100
            conf *= 100
            cls = int(box.cls[0])  
            label = class_labels[cls]
            if conf <= max_conf:
    
                coords_box = []
                x1, y1, x2, y2 = box.xyxy[0]                            # boxen bereits aus YOLO
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)     
                w, h = x2 - x1, y2 - y1
                mw = x2 - w/2 + x0
                coords_box.append(int(mw))
                mh = y2 - h/2 + y0
                coords_box.append(int(mh))
                coords_all.append([img_id, coords_box, str(label), czi_name, modelname, conf])     # array for later + tile_start

    return coords_all
          

def place(files, subset, img_path):
    for lf in files:
        stem = lf.rsplit('.', 1)[0]
        for ext in ['.png', '.jpg', '.jpeg']:
            img = os.path.join(img_path, stem + ext)
            if os.path.exists(img):
                shutil.copy(img, f'images/{subset}/{stem}{ext}')
                shutil.copy(f'labels/{lf}', f'labels/{subset}/{lf}')
                break



def to_train(label_path, t):
	new_t = t[10:]
	os.rename((label_path +'train/' + t), (label_path +'train/' + new_t))
	return(new_t)

def to_val(label_path, v):
	new_v = v[10:]
	os.rename((label_path +'val/' + v), (label_path +'val/' + new_v))
	return(new_v)

def create_model(data_path, epochs):
    
    yolo_path = str(data_path/'yolo_models/yolo_train/dataset')
    img_path = yolo_path + '/images'
    label_path = yolo_path + '/labels'
    
    train_long = os.listdir((label_path + '/train'))
    val_long = os.listdir((label_path + '/val'))
    train = []
    val = []
    
    for t in train_long:
        if '__' in t:
            new_t = to_train(label_path, t)
            train.append(new_t)
        else:
            train.append(t)
    for v in val_long:
        if '__' in v:
            new_v = to_val(label_path, v)
            val.append(new_v)
        else:
            val.append(v)
    
    place(train, 'train', img_path)
    place(val, 'val', img_path)
    
    model = YOLO(yolo_path + '/yolo11n.pt')
    model.train(data = (yolo_path +'/dataset.yaml'), epochs=epochs, imgsz=640, device='cuda', project=yolo_path[:-8] + '_runs')
    
    return model


def img_coords_list(splitted_img_list, tile_basics, model, modelname, min_conf, max_conf, class_labels, czi_name):  # splitted_img_list == czi_tile_list
                                        # tile_basics = [name, coords]
    results_all = []
    for i in range(len(splitted_img_list)):  # list of all images
        curr_img = splitted_img_list[i][0]      # is array
        img_id = splitted_img_list[i][1]
        results_img = []
        t = 0
        for l in range(len(curr_img)):
            for c in range(len(curr_img[0])):
                print('\n')
                print('img', i+1, 'tile', l+1, c+1)
                curr_tile = curr_img[l][c]     # needs to get tile
                
                curr_name = tile_basics[t][0]
                coords_start = np.array(tile_basics[t][1])      # arrays to eays + with coords
                
                # model.to('cuda')
                in_tile = model(curr_tile, device = 'cuda', max_det=1024, conf = (min_conf-1)/100)

                tile_coords = give_coords(in_tile, class_labels, img_id, coords_start, czi_name, modelname, max_conf)

                results_img.append([curr_name, tile_coords])    # + coords_start
                t += 1
        results_all.append(results_img)
        
    return results_all          # type = list

#%% test

# def give_coords(results, need_conf, class_labels, img_id):           # point coords in 640x640 tiles
#     coords_all = []
#     for r in results:
#         boxes = r.boxes
#         for box in boxes:
#             conf = math.ceil((box.conf[0] * 100)) / 100
#             cls = int(box.cls[0])   
#             label = class_labels[cls]    
#             if label in class_labels:
#         	    if conf > need_conf :
#                         coords_box = []
#                         x1, y1, x2, y2 = box.xyxy[0]                            # boxen bereits aus YOLO
#                         x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)     
#                         w, h = x2 - x1, y2 - y1
#                         mw = x2 - w/2
#                         coords_box.append(int(mw))
#                         mh = y2 - h/2
#                         coords_box.append(int(mh))
#                         coords_all.append(np.array(coords_box))     # array for later + tile_start
#                         db.new_point(img_id, coords_box, label)
#     return coords_all



#%% unused

# import cv2
# import os
# from PIL import Image, ImageDraw
# from ultralytics import YOLO
# from pathlib import Path

# path = Path(__file__).resolve().parent.parent.parent 
# os.chdir(path)
# import programs.databases.database as db


 
# path = Path(__file__).resolve().parent.parent.parent        # 
# data_path = path/'data/'
# long_path = 'B2+CTRL_d2x2-FAv-Spy650.czi/channel_2/rgb_pic_04'
# take_path = data_path/'yolo_data'/long_path

# train39 = path/'programs/yolo/yolomodelle/train39/weights/last.pt'    # .pt == pretrained
# train61 = path/'programs/yolo/yolomodelle/train61/weights/last.pt'    # .pt == pretrained

# model = YOLO(train61)

# img = cv2.imread(take_path)
# results = model(img)

# need_conf = 0.333
# class_labels = ['apoptosis', 'mitosis']

#%% test full list



    
    
    
# def mark_coords(img, results):      # image + results
#     coords_all = give_coords(results)       # [coords]
#     img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#     img = Image.fromarray(img_rgb)
#     draw = ImageDraw.Draw(img)
#     for c in coords_all:        # draw in coords
#         print(c)
#         # draw.circle(c, 1)
#     print('\n')    
    
    
# tile_list = sorted(os.listdir(take_path))
# full_list = []
# for t in tile_list:
# 	full_list.append(take_path/t)


# for path_i in full_list:
#     print(path_i)
#     img = cv2.imread(path_i)
#     results = model(img)
#     mark_coords(img, results)
    
    

# class_labels = ['apoptosis', 'mitosis']


# def tile_coords():
    
#     full_coords = []        # list for all coords in img

#     for tile_name in short_tilenames:
#         coords_here = db.get_coords_from_image_tile(tile_name, img_id_here)     # check x/y order
#         print(tile_name, coords_here)
#         # get results
#         for c in give_coords(results):          # gives the pairs in []
#             c = np.array(c)
#             coords_here = np.array(coords_here)
#             full_coords.append(list(c + coords_here))
    

# def img_coords(take_path):
    
    
#     tile_list = sorted(os.listdir(take_path))
#     short_tilenames = []
#     for t in tile_list:
#         short_name = t.rsplit('.', 1)[0]
#         short_tilenames.append(short_name)
    
#     full_coords = []        # list for all coords in img
    
#     img_id_here = db.choose_img_id()        # img must be chosen first
#         # dies here
#         # change in database.get_coords_from_image_tile xy[0] -> xy
    
#     for tile_name in short_tilenames:
#         coords_here = db.get_coords_from_image_tile(tile_name, img_id_here)     # check x/y order
#         print(tile_name, coords_here)
#         # get results
#         for c in give_coords(results):          # gives the pairs in []
#             c = np.array(c)
#             coords_here = np.array(coords_here)
#             full_coords.append(list(c + coords_here))
    
#     return(full_coords)
   


#%% put img together

# metadaten

# img_id_here = db.choose_img_id()          # choose img to show

# for tiles in img_here
# coord_list = db.get_coords_from_image(img_id_here)         # give all x0, y0 in list

# can only get x0, y0 from database

# read tiles as arrays

# y0, x0 + y0, x1 
# x += 540              # s. pic_split
# if y0 rises:
    # x0 = 0

# for n in range(len(give_coords):
    # [x0,y0] + give_coords[n]









