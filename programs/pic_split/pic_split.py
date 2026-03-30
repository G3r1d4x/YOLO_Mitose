import numpy as np
import os
from PIL import Image
from pathlib import Path
import sqlite3



#%% spaltprozess
# Großes Bild in 640x640
# jeweils 100 überschneiden
# take 640, move 500


def load_img(img_name):
    img = Image.open(img_name)
    img = np.array(img)
    
    conn = sqlite3.connect('czi_imgs_tiles.db')
    cur = conn.cursor()
    db.new_img(img_name)

    return img


# wichti im Image : Dimensionen [y][x]

def create_tile(image, y_o, x_o, y_name, x_name):     # Eingabe: Bilddatei(czi.read_image), Startpixel, Endpixel, name für tile
    tile=[]
    x_top = x_o + 640
    y_top = y_o + 640

    for y in range(y_o , y_top):
        tilerow=[]
        for x in range(x_o, x_top):
            # print(x, y)
            tilerow.append(image[y][x])     # (640,y)-array
            
        tile.append(tilerow)                # 640 x (640,1)-array = 640 x 640

    conn = sqlite3.connect('czi_imgs_tiles.db')
    cur = conn.cursor()
    tilename = str('tile_' + str(y_o) + '_' + str(x_o) + '.png')
    db.new_tile(tilename, x_o, y_o)

    return(np.array(tile))
                    # data type (1,1,640)?


def create_line(image, y_o, y_name):     #create_tile auf steps in line
                                                        # ist array mit tiles als subarrays
    line = []
    
    x_o = 0         # für steps-loop
    x_name = 0      # für anzeige end line[y][x]
    x_max = image.shape[1]
    
    while True:
        
        if x_max - x_o < 640:
            # print('letzte diff : ', x_max-x_o)
            x_o = x_max - 640
            # print('letzter start : ', x_o)
        # print('x_o = ', x_o)
        tile = create_tile(image, y_o, x_o, y_name, x_name)   # y als line-koordinate unverändert
        line.append(tile)
        
        
        if x_max - x_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            return(np.array(line))
            
            break                   #nach ende der line und zufügen zum gesamt
        
        x_o += 540              # 100px überlappung
        # 1 step weiter

        print('end tile [', y_name , '][', x_name, ']')     # optional
        x_name += 1
        
        # ende
        # x_max soll später die gesamte breite sein
        

def create_image(image):    # Eingabe: Bilddatei(czi.read_image), rest in unterfunktionen
 
    full_im = []            # array of line-arrays of tile-array
    
    y_o = 0                 # für line-loop-start
    y_name = 0              # für anzeige end line[y][x]
    y_max = image.shape[0]
 
    while True:         # y-line Loop

        if y_max - y_o < 640:       # wie in line
            y_o = y_max - 640
    
        single_line = create_line(image, y_o, y_name)         
        full_im.append(single_line)
        
        if y_max - y_o == 640:
            # print('x-Werte ', x_o, ' über : ', x_max)
            print('end')
            print('~~~~~~~~~~~~~~~~~~~~')
            return(np.array(full_im))
            
            break                   #nach ende der line und zufügen zum gesamt
        
        y_o += 540
        
        print('end line [', y_name, ']')
        print('~~~~~~~~~~~~~~~~~~~~')

        y_name += 1


def save_img(name, take_path, save_path):
    
    img_name = str(take_path) + '/' + name + '.png'
    img = load_img(img_name)
    print('splitting : ', name)
    full_im = create_image(img)
    
    try: 
        os.mkdir((save_path) / str(name))
        
    except OSError:
        print('exists')     
    for y in range(len(full_im)):       # y-line im gesamt
        for x in range(len(full_im[y])):        # x-column in y-line
            im = Image.fromarray(full_im[y][x])
            # set_name(tile_id, 'tile_' + str(y) + '_' + str(x))
            im.save((save_path) / (str(name)) / ('tile_' + str(y) + '_' + str(x) + '.png'))
            

def split_directory(take_path, save_path):
    for pic in os.listdir(take_path):                       # name pic.png
        single_pic = str(pic[:-4])                          # name - .png
        img_name = str(take_path) + '/' + single_pic + '.png'
        
        img_name_check = Path(img_name)
        if img_name_check.is_file():
            print(single_pic, '-directory exists')
        else:
            
            img = load_img(img_name)
            full_im = create_image(img)
            save_img(full_im, save_path, single_pic)



# path = Path(__file__).resolve().parent.parent.parent

# import programs.databases.database as db

# data_path = path/'data'
# take_path = data_path/'rgb_data'
# save_path = data_path/'split_data'

# image_name = 'rgb_pic_04'

# save_img(image_name, take_path, save_path)

# split_directory(take_path, save_path)

