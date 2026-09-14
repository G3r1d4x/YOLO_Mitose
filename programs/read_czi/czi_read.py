# changes only in branch 01_czi_read

import aicspylibczi as asczi
import matplotlib.pyplot as plt
import os
from PIL import Image
import mysql.connector

def half_size(image_arr):           # to display faster
    
    y, x = image_arr.shape[-2:]
    
    x_even = x//2*2
    y_even = y//2*2
    x_small = int(x_even/2)
    y_small = int(y_even/2)
    
    # https://stackoverflow.com/questions/4624112/grouping-2d-numpy-array-in-average/4624923#4624923
    image_arr_small = image_arr[..., :y_small, :x_small]
    img_small = image_arr_small.reshape(*image_arr_small.shape[:-2], int(y_small), int(x_small))
    return img_small

def channel_img(czi_name, data_path):
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    num_channels = czi_here.get_dims_shape()[0]['C'][1]
    czi_part, _ = czi_here.read_image()
    channel_images = []
    for c in range(num_channels):
        channel_imgarr = czi_part[0, 0, 0, c, 0, :, ]    # dims = HSTCZYX
        channel_images.append(channel_imgarr)
    display_images = []
    for img in channel_images:
        img_small = half_size(img)
        img_channel = Image.fromarray(img_small*100) 
        # img_channel.show() # title = (str('channel ' + str(channel_images.index(img)))))
        display_images.append(img_channel)
    return(display_images, num_channels)

def display_channels(czi_name, data_path):          # path to /czi_data
    display_images, num_channels = channel_img(czi_name, data_path)
    n = 1
    plt.figure(figsize=(54, 10))
    for img in display_images:
        plt.subplot(1, num_channels, n)
        plt.imshow(img, cmap='gray')
        plt.title(czi_name + ' / channel ' + str(n))
        plt.axis('off')
        plt.show(block=False)
        n+=1
    plt.show()
        
def czi_read(czi_name, data_path):
    czi_path = data_path/'czi_data'/str(czi_name)
    czi_here = asczi.CziFile(str(czi_path))
    num_channels = czi_here.get_dims_shape()[0]['C'][1]
    time_here = czi_here.get_dims_shape()[0]['T'][1]
    czi_part, _ = czi_here.read_image()
    
    import programs.databases.database as db
    
    czi_id = db.get_czis_id(czi_name)

    for c in range(num_channels):
        channel = c+1
        print('channel : ', channel)
        while True:
            for t in range(time_here):
                try:
                    # print('t : ', t+1)
                    img_name = ('pic_'+str(int(t+1)).zfill(4))
                    db.new_img(img_name, channel, t, czi_name, czi_id)
                    img_here = tuple([czi_name, channel, img_name])
                    img_id = db.get_img_id(img_here)
                    print('saved ', img_name)
                except mysql.connector.errors.IntegrityError:
                    print('aready saved ', img_name)
            break
        break

def czisave_gui(czi_name, data_path):
    while True:        
        czi_path = data_path/'czi_data'/str(czi_name)
        save_path = data_path/'small_data/pics_data'/czi_name
        
        while True:
            try:
                os.mkdir(save_path)
            except FileExistsError:
                print(str(czi_name) + ' is saved')
                
                
            czi_here = asczi.CziFile(str(czi_path))
            num_channels = czi_here.get_dims_shape()[0]['C'][1]
            time = czi_here.get_dims_shape()[0]['T'][1]
            czi_part, _ = czi_here.read_image()
            
            import programs.databases.database as db
            
            czi_id = db.get_czis_id(czi_name)
            
            for c in range(num_channels):
                while True:
                    channel_imgarr_all = czi_part[0, 0, :, c, 0, :, ]  # correct (69, 1557, 2290)
                    channel = c+1
                    channel_name = '/channel_' + str(channel)
                    channel_path = str(save_path) + channel_name
                    try:
                        os.mkdir(channel_path)
                    except FileExistsError: 
                        print(str(channel_name) + ' is saved')
                    
                    for t in range(time):
                        img = Image.fromarray(channel_imgarr_all[t]*100)
                        img_name = ('frame_'+str(int(t+1)).zfill(4))
                        save_name = ('/' + img_name + '.png')
                        img.save(str(channel_path) +  save_name)
                        db.new_img(img_name, channel, t, czi_name, czi_id)
                        img_here = tuple([czi_name, channel, img_name])
                        img_id = db.get_img_id(img_here)
                        db.set_img_czi(img_id, czi_id)
                        print('saved ', img_name)
                    break
                print('saved channel', channel)
            break
        break
    return



def czisave(czi_name, data_path):
    while True:        
        czi_path = data_path/str(czi_name)
        save_path = data_path/'small_data/pics_data'/czi_name
        
        while True:
            try:
                os.mkdir(save_path)
            except FileExistsError:
                print(str(czi_name) + ' saved')
                if input('needs change (0 = no) ? ') == str(0):
                    break
                
            czi_here = asczi.CziFile(str(czi_path))
            num_channels = czi_here.get_dims_shape()[0]['C'][1]
            time = czi_here.get_dims_shape()[0]['T'][1]
            czi_part, _ = czi_here.read_image()
            
            import programs.databases.database as db
            
            czi_id = db.get_czis_id(czi_name)
            
            for c in range(num_channels):
                while True:
                    channel_imgarr_all = czi_part[0, 0, :, c, 0, :, ]  # correct (69, 1557, 2290)
                    channel = c+1
                    channel_name = '/channel_' + str(channel)
                    channel_path = str(save_path) + channel_name
                    try:
                        os.mkdir(channel_path)
                    except FileExistsError: 
                        print(str(channel_name) + ' is saved')
                        if input('needs change (0 = no) ? ') == str(0):
                            break
                    
                    for t in range(time):
                        img = Image.fromarray(channel_imgarr_all[t]*100)
                        img_name = ('pic_'+str(int(t+1)).zfill(4))
                        save_name = ('/' + img_name + '.png')
                        img.save(str(channel_path) +  save_name)
                        db.new_img(img_name, channel, t, czi_name, czi_id)
                        img_here = tuple([czi_name, channel, img_name])
                        img_id = db.get_img_id(img_here)
                        db.set_img_czi(img_id, czi_id)
                        print('saved ', img_name)
                    break
                        
                        
            



#%% unused


# from pathlib import Path
# from ultralytics import YOLO
# import czifile
# import numpy as np

# path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
# os.chdir(path)
# import programs.databases.database as db
# import pic_split.pic_split as pic_split
# import rgb_split.rgb_split as rgb_split
# import coords.coords as coords

# conn = sqlite3.connect('czi_imgs_tiles.db')
# cur = db.conn.cursor()


# cur.execute("SELECT czi_name FROM czis")
# result = cur.fetchall()
# for row in result:
#     czi_namelist.append(str(row[0]))        # have list of existing read czis

# def read_czi(czi_name, path):
#     czi_path = path/'data/czi_data'
#     czi_namelist = os.listdir(czi_path)
#     while True:
#         # if not in namelist:
        
#         if czi_name in czi_namelist:

#             czi_here = asczi.CziFile(str(czi_path) +'/' + str(czi_name))
#             czi_part, _ = czi_here.read_image()
            
#             return czi_part
            
#             break
        
#         else:
            
#             import programs.databases.database as db # to use in main

#             # czi_namelist.append(czi_name)
        
#             db.new_czi(str(czi_name))           # needs to be in if or be not in namelist bc UNIQUE rule
            
#             czi_here = asczi.CziFile(str(czi_path) + '/' + str(czi_name))
#             czi_part, _ = czi_here.read_image()

#             return czi_part

# def imarr(tile, time, channel):
#     # print('tile = ', tile)
#     imgarr = tile[0, 0, time, channel, 0, :, ]    # dims = HSTCZYX
   
     
# cur.execute("SELECT czi_name FROM czis")
# result = cur.fetchall()
# for row in result:
#     czi_namelist.append(str(row[0]))        # have list of existing read czis

# def read_czi(czi_name, path):
#     czi_path = path/'data/czi_data'
#     czi_namelist = os.listdir(czi_path)
#     while True:
#         # if not in namelist:
        
#         if czi_name in czi_namelist:

#             czi_here = asczi.CziFile(str(czi_path) +'/' + str(czi_name))
#             czi_part, _ = czi_here.read_image()
            
#             return czi_part
            
#             break
        
#         else:
            
#             import programs.databases.database as db # to use in main

#             # czi_namelist.append(czi_name)
        
#             db.new_czi(str(czi_name))           # needs to be in if or be not in namelist bc UNIQUE rule
            
#             czi_here = asczi.CziFile(str(czi_path) + '/' + str(czi_name))
#             czi_part, _ = czi_here.read_image()

#             return czi_part


 # def imarr(tile, time, channel):
 #     # print('tile = ', tile)
 #     imgarr = tile[0, 0, time, channel, 0, :, ]    # dims = HSTCZYX

# def imarr_time(tile, time, channel):
#     imgarr = tile[0, 0, time, channel-1, 0, :, ]    # dims = HSTCZYX
#     return imgarr

# def single_im(czi_name, number, path, channel):
#     single_im = imarr_time(read_czi(czi_name, path), number, channel)*100    # Verstärkt zum sichtbar machen, hoher kontrast jetzt
#     return single_im

# def zeitlist():
#     von = int(input('Aufnahme von Bild : '))
#     bis = int(input('Aufnahme bis Bild : '))
#     nums = np.linspace(von-1, bis-1, num=bis-von+1)     # pic-nummern zu list-index
#     return nums

# def list_ims(czi_name, path):
#     czi_here = asczi.CziFile(czi_name)
#     # used_czi = read_czi(czi_name)       # read_czi gibt nur tile, benötigt noch imarr auf alle angewandt
#     time = czi_here.get_dims_shape()[0]['T'][1]     # T zeigt (0,69)
#     print('Gesamtaufnahmen : ', time)
#     channel = int(input('Which channel to detect? '))
#     im_list = []
#     nums = zeitlist()
#     for n in nums:
#         im_list.append(single_im(czi_name, int(n), path, channel-1)) 
#     return im_list, nums, channel        # https://www.geeksforgeeks.org/python/g-fact-41-multiple-return-values-in-python/
       
# 23.01.2026
# def imsave(czi_name, path):             
    
#     data_path = path/'data/czi_data'            # appends path itself
#     czi_path = data_path/str(czi_name)
#     save_path = path/'data/pics_data'/czi_name
#     if not os.path.exists(save_path):
#         os.makedirs(save_path)
         
#     imlist, nums, channel = list_ims(czi_path, path)
    
#     x = 0
#     for t in nums:
#         img = Image.fromarray(imlist[x])
        
#         img.save((save_path) / ('pic_'+str(int(t+1)).zfill(2)+'.png'))  # zfill für 0X_ im Name, für sortiert bei RGB_split
#         x += 1
   
        
# def get_meta(czi_path):
#     czi = asczi.CziFile(czi_path)
#     czi_meta = czi.meta
    
#     for elem in czi_meta.iter():
#         if elem.text and elem.text.strip():
#             print(elem.tag, ":", elem.text)
        

# def czi_to_imgs(czi_name, data_path, channel):
#     czi_path = data_path/'czi_data'/str(czi_name)
#     czi_namelist = os.listdir(data_path/'czi_data')
#     img_list = []
#     czi_here = asczi.CziFile(str(czi_path))
#     # num_channels = czi_here.get_dims_shape()[0]['C'][1]
#     time = czi_here.get_dims_shape()[0]['T'][1]
#     czi_part, _ = czi_here.read_image()
#     imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
#     czi_id = db.get_czis_id(czi_name)
    
#     if czi_name in czi_namelist:

#         for t in range(time):
#             img = imgarr_all[t]#*100
#             img_name = ('pic_'+str(int(t+1)).zfill(2))
#             img_here = tuple([czi_name, channel, img_name])
#             img_id = db.get_img_id(img_here)
#             db.set_img_czi(img_id, czi_id)

    
#         for c in range(num_channels):
#             channel_imgarr_all = czi_part[0, 0, :, c, 0, :, ]  # correct (69, 1557, 2290)
#             channel_name = '/channel_' + str(c+1)
#             channel_path = str(save_path) + channel_name
#             try:
#                 os.mkdir(channel_path)
#             except FileExistsError: 
#                 print(str(channel_name) + ' saved')
#                 if input('needs change (0 = no) ? ') == str(0):
#                     return
            
#             for t in range(time):
#                 img = Image.fromarray(channel_imgarr_all[t]*100)
#                 img_name = ('pic_'+str(int(t+1)).zfill(2))
#                 save_name = ('/' + img_name + '.png')
#                 img.save(str(channel_path) +  save_name)
#                 db.new_img(img_name, c, czi_name)
        
#         # save all imgs         
#             img_list.append(img)
    
#     else:
        
#         for t in range(time):
#             img = imgarr_all[t]*100
#             img_name = ('pic_'+str(int(t+1)).zfill(2))
#             db.new_img(img_name, channel, czi_name)
#             img_here = tuple([czi_name, channel, img_name])
#             img_id = db.get_img_id(img_here)
#             db.set_img_czi(img_id, czi_id)
#             img_list.append(img)
                
#     return(img_list)    # array
    



# len = 1
# len[0] = 1
# len[0][0] = 69 (need to get)
# len[0][0][0] = 2 channels

# look path with
# from pathlib import Path

# BASE_DIR = Path(__file__).resolve().parent.parent	# .parent = program ; .parent.parent = /head
# DATA_DIR = BASE_DIR / "data"

# used_data = DATA_DIR / "raw" / "image1.czi"		# = /head/raw/image1.czi

# czi_name = 'B3+CHIR_d2x2-FAv-Spy650.czi'

# path = Path(__file__).resolve().parent.parent.parent
# data_path = path/'data/czi_data/'
# czi_path = data_path/str(czi_name)

# tile = read_czi(path/czi_name, czi_namelist)

# imsave(czi_name, path, czi_namelist)
