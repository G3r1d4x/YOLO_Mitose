import numpy as np
import os
from PIL import Image


#%% spaltprozess
# Großes Bild in 640x640
# jeweils 100 überschneiden
# take 640, move 500
# wichti im Image : Dimensionen [y][x]

def load_img(img_name):
    # import programs.databases.database as db
    
    img = Image.open(img_name)
    img = np.array(img)

    return img

def create_tile(image, y_o, x_o, y_name, x_name, img_id, channel):     # Eingabe: Bilddatei(czi.read_image), Startpixel, Endpixel, name für tile , y_name, x_name
    tile=[]
    x_top = x_o + 640
    y_top = y_o + 640

    for y in range(y_o , y_top):
        tilerow=[]
        for x in range(x_o, x_top):
            # print(x, y)
            tilerow.append(image[y][x])     # (640,y)-array
            
        tile.append(tilerow)                # 640 x (640,1)-array = 640 x 640

    import programs.databases.database as db
    tilename = str(str(img_id) + 'tile_' + str(y_name) + '_' + str(x_name) + '.png')
    
    db.new_tile(tilename, x_o, y_o, channel, img_id)       # needs img_id

    return(np.array(tile))
                    # data type (1,1,640)?

def create_tile_exist(image, y_o, x_o, y_name, x_name, img_id, channel):
    tile=[]
    x_top = x_o + 640
    y_top = y_o + 640

    for y in range(y_o , y_top):
        tilerow=[]
        for x in range(x_o, x_top):
            # print(x, y)
            tilerow.append(image[y][x])     # (640,y)-array
            
        tile.append(tilerow)                # 640 x (640,1)-array = 640 x 640

    return(np.array(tile))
    

def create_line(image, y_o, y_name, img_id, channel):     #create_tile auf steps in line
                                                        # ist array mit tiles als subarrays
    line = []
    tile_coords = []
    
    x_o = 0         # für steps-loop
    x_name = 0      # für anzeige end line[y][x]
    x_max = image.shape[1]
    
    while True:
        
        if x_max - x_o < 640:
            # print('letzte diff : ', x_max-x_o)
            x_o = x_max - 640
            # print('letzter start : ', x_o)
        # print('x_o = ', x_o)

        tile = create_tile(image, y_o, x_o, y_name, x_name, img_id, channel)   # y als line-koordinate unverändert
        line.append(tile)
        tile_coords.append([x_o, y_o])
        
        # print('end tile [', y_name , '][', x_name, ']')     # optional
        
        if x_max - x_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            return(np.array(line), tile_coords)
            
            break                   #nach ende der line und zufügen zum gesamt
        
        x_o += 590              # 50px überlappung
        # 1 step weiter
        x_name += 1
        
        # ende
        # x_max soll später die gesamte breite sein
        
def create_line_exist(image, y_o, y_name, img_id, channel):     #create_tile auf steps in line
                                                        # ist array mit tiles als subarrays
    line = []
    tile_coords = []
    
    x_o = 0         # für steps-loop
    x_name = 0      # für anzeige end line[y][x]
    x_max = image.shape[1]
    
    while True:
        
        if x_max - x_o < 640:
            # print('letzte diff : ', x_max-x_o)
            x_o = x_max - 640
            # print('letzter start : ', x_o)
        # print('x_o = ', x_o)

        tile = create_tile_exist(image, y_o, x_o, y_name, x_name, img_id, channel)   # y als line-koordinate unverändert
        line.append(tile)
        tile_coords.append([x_o, y_o])
        
        # print('end tile [', y_name , '][', x_name, ']')     # optional
        
        if x_max - x_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            return(np.array(line), tile_coords)
            
            break                   #nach ende der line und zufügen zum gesamt
        
        x_o += 590              # 50px überlappung
        # 1 step weiter
        x_name += 1
        

def create_image(image, img_id, channel):    # Eingabe: Bilddatei(czi.read_image), rest in unterfunktionen
 
    full_im = []            # array of line-arrays of tile-array
    tile_coords_all = []
    
    y_o = 0                 # für line-loop-start
    y_name = 0              # für anzeige end line[y][x]
    y_max = image.shape[0]
 
    while True:         # y-line Loop

        if y_max - y_o < 640:       # wie in line
            y_o = y_max - 640
    
        single_line, tile_coords = create_line(image, y_o, y_name, img_id, channel)         
        full_im.append(single_line)
        
        # print('end line [', y_name, ']')
        # print('~~~~~~~~~~~~~~~~~~~~')
        
        for coord in tile_coords:
            tile_coords_all.append(coord)
        
        if y_max - y_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            # print('end image ', img_id)
            # print('~~~~~~~~~~~~~~~~~~~~')
            return(full_im, tile_coords_all)
            
            break                   #nach ende der line und zufügen zum gesamt
        
        y_o += 590
        y_name += 1

def create_image_exist(image, img_id, channel):    # Eingabe: Bilddatei(czi.read_image), rest in unterfunktionen
 
    full_im = []            # array of line-arrays of tile-array
    tile_coords_all = []
    
    y_o = 0                 # für line-loop-start
    y_name = 0              # für anzeige end line[y][x]
    y_max = image.shape[0]
 
    while True:         # y-line Loop

        if y_max - y_o < 640:       # wie in line
            y_o = y_max - 640
    
        single_line, tile_coords = create_line_exist(image, y_o, y_name, img_id, channel)         
        full_im.append(single_line)
        
        # print('end line [', y_name, ']')
        # print('~~~~~~~~~~~~~~~~~~~~')
        
        for coord in tile_coords:
            tile_coords_all.append(coord)
        
        if y_max - y_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            # print('end image ', img_id)
            # print('~~~~~~~~~~~~~~~~~~~~')
            return(full_im, tile_coords_all)
            
            break                   #nach ende der line und zufügen zum gesamt
        
        y_o += 590
        y_name += 1


def save_img(img, name, take_path, save_path, img_id, channel):
    
    # print('splitting : ', name)
    full_im = create_image(img, img_id, channel)

    for y in range(len(full_im[0])):       # y-line im gesamt
        for x in range(len(full_im[0][y])):        # x-column in y-line
            im = Image.fromarray(full_im[0][y][x])
            # set_name(tile_id, 'tile_' + str(y) + '_' + str(x))
            
            im.save(str(save_path) + (f'/{img_id}_tile_' + str(y) + '_' + str(x) + '.png'))
            

def split_directory(take_path, save_path, channel, czi_name):
    import programs.databases.database as db # needed in main
    listed_pics = sorted(os.listdir(take_path))
    
    while True:
        try:
            os.mkdir(save_path)
        except FileExistsError: 
            break
        
    for pic in listed_pics:                       # name pic.png
        single_pic_name = str(pic)
        img_name = str(take_path) + '/' + single_pic_name
        dir_name = str(save_path) + '/' + single_pic_name[4:-4]
        
        while True:
            try:
                os.mkdir(dir_name)
            except FileExistsError: 
                break
        
        img = load_img(img_name)
        
        database_name = single_pic_name[4:-4]
        
        print([czi_name, channel, database_name])
        img_here = tuple([czi_name, channel, database_name])
        img_id = db.get_img_id(img_here)
        
        # print('image tiles created')
        save_img(img, single_pic_name, take_path, dir_name, img_id, channel)

        # print('image saved')

def split_directory_by_czi(take_path, save_path, channel, czi_name):
    import programs.databases.database as db
    listed_pics = sorted(db.img_names_by_czi(czi_name))
    listed_pics = listed_pics[:-2]
    
    while True:
        try:
            os.mkdir(save_path)
        except FileExistsError: 
            break
        
    for pic in listed_pics[:-2]:
        pic = pic[0]
        single_pic_name = str(pic)
        rgb_name = f'rgb_{single_pic_name}.png'
        img_name = str(take_path) + '/' + rgb_name
        dir_name = str(save_path) + '/' + rgb_name[4:-4]
        
        while True:
            try:
                os.mkdir(dir_name)
            except FileExistsError: 
                break
        
        img = load_img(img_name)
                
        print([czi_name, channel, single_pic_name])
        img_here = tuple([czi_name, channel, single_pic_name])
        img_id = db.get_img_id(img_here)
        
        # print('image tiles created')
        save_img(img, single_pic_name, take_path, dir_name, img_id, channel)


def split_directory_imgs(take_path, save_path, channel, czi_name, img_id):
    import programs.databases.database as db
    listed_pics = sorted(db.img_names_by_czi(czi_name))
    for pic in listed_pics:                       # name pic.png
        single_pic_name = str(pic)                          # name - .png
        img_name = str(take_path) + '/' + single_pic_name # + '.png'
        
        
        # img_name_check = Path(img_name)
        # if img_name_check.is_file():
        #     print(single_pic, '-directory exists')
        # else:
            
        img = load_img(img_name)
        
        # print('image tiles created')
        save_img(img, single_pic_name, take_path, save_path, img_id, channel)
# other/similar to use in czi_read with im given

def tiles_from_czi(img, czi_name, channel, img_id): # , img_id
    # all_splitted = []
    tile_names = []

    full_im, tile_coords_all = create_image(img, img_id, channel)    # 2 for no db
    # full_im = full_im[0]      # why?
    
    # all_splitted.append(full_im)
                
    for y in range(len(full_im)):       # y-line im gesamt
      	for x in range(len(full_im[0])):          
              tile_names.append(str('tile_' + str(y) + '_' + str(x) + '.png'))
                
        
    return(full_im, tile_names, tile_coords_all)        # list arrays



#%% unused

# from pathlib import Path

# path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
# os.chdir(path)
# import programs.databases.database as db

# data_path = path/'data'
# czi_example = 'B2+CTRL_d2x2-FAv-Spy650.czi/channel_2'
# take_path = data_path/'rgb_data'/czi_example
# save_path = data_path/'split_data'/czi_example


# def save_img_name(name, take_path, save_path):
    
#     img_name = str(take_path) + '/' + name + '.png'
#     print('splitting : ', name)
#     img = load_img(img_name)
#     full_im = create_image(img)
    
#     try: 
#         os.mkdir((save_path) / str(name))
        
#     except OSError:
#         print('exists')     
#     for y in range(len(full_im)):       # y-line im gesamt
#         for x in range(len(full_im[y])):        # x-column in y-line
#             im = Image.fromarray(full_im[y][x])
#             # set_name(tile_id, 'tile_' + str(y) + '_' + str(x))
#             im.save((save_path) / (str(name)) / ('tile_' + str(y) + '_' + str(x) + '.png'))
            


# def give_imgs(img_list, czi_name, channel):
#     all_splitted = []
#     tile_names = []
#     p = 1
#     for img in img_list:
#         # splitted = []
        
#         img_name = 'pic_' + str(p)
        
#         img_here = tuple([czi_name, channel, img_name])
#         img_id = db.get_img_id(img_here)
        
#         full_im = create_image(img, img_id)
        
#         # for y in range(len(full_im)):       # y-line im gesamt
#         # 	for x in range(len(full_im[y])):
#                     # im = Image.fromarray(full_im[y][x])
#                     # splitted.append(im)
                    
#         for y in range(len(full_im)):       # y-line im gesamt
#           	for x in range(len(full_im[y])):          
#                   tile_names.append(str('tile_' + str(y) + '_' + str(x) + '.png'))
        
#         all_splitted.append(full_im)
                    
        
        
#         p += 1
#     for y in range(len(full_im)):       # y-line im gesamt
#       	for x in range(len(full_im[0])):          
#               tile_names.append(str('tile_' + str(y) + '_' + str(x) + '.png'))
        
#     return(all_splitted, tile_names)        # list PIL.Images



# image_name = 'rgb_pic_04'

# save_img(image_name, take_path, save_path)

# split_directory(take_path, save_path)

