import numpy as np
import os
from PIL import Image, PngImagePlugin
from pathlib import Path


#%% spaltprozess
# Großes Bild in 640x640
# jeweils 100 überschneiden
# take 640, move 500


def load_img(img_name):
    img = Image.open(img_name)
    img = np.array(img)
    tile_id = new_tile()
    return img, tile_id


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
    # 10.02.2026        
    set_x(tile_id, x_o)
    set_y(tile_id, y_o)
    name = 'tile_' + str(y_name) + '_' + str(x_name)
    set_name(tile_id, name)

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
    img, tile_id = load_img(img_name)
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
            
            img, tile_id = load_img(img_name)
            full_im = create_image(img)
            save_img(full_im, save_path, single_pic)

            

path = Path(__file__).resolve().parent.parent
data_path = path/'data'
take_path = data_path/'rgb_data'
save_path = data_path/'split_data'

image_name = 'rgb_pic_04'

save_img(image_name, take_path, save_path)

split_directory(take_path, save_path)




#%% Metadaten

# 06.02.2026
# database
import sqlite3

conn = sqlite3.connect('tiles.db')
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS tiles (
    tile_id INTEGER PRIMARY KEY,
    x0 INTEGER,
    y0 INTEGER,
    filename TEXT
)
""")                # create with thingies
conn.commit()       # tile_id bei start gesetzt

def new_tile():
    cur.execute("INSERT INTO tiles DEFAULT VALUES")
    conn.commit()
    return cur.lastrowid

def set_x(tile_id, x0):
    cur.execute("UPDATE tiles SET x0=? WHERE tile_id=?", (x0, tile_id))
    conn.commit()

def set_y(tile_id, y0):
    cur.execute("UPDATE tiles SET y0=? WHERE tile_id=?", (y0, tile_id))
    conn.commit()

def set_name(tile_id, name):
    cur.execute(
        "UPDATE tiles SET filename=? WHERE tile_id=?",
        (name, tile_id)
    )
    conn.commit()

def get_tile(tile_id):
    cur.execute("SELECT x0, y0 FROM tiles WHERE tile_id=?", (tile_id,))
    return cur.fetchone()



# späteres speichern

x0, y0 = get_tile(tile_id)

pnginfo = PngImagePlugin.PngInfo()
pnginfo.add_text("x0", str(x0))
pnginfo.add_text("y0", str(y0))


# für czi

full_czi = sqlite3.connect('local_czi.db')
czi_cur = full_czi.cursor()
cur.execute('''
CREATE TABLE IF NOT EXISTS images(
    image_id INTEGER PRIMARY KEY
    
    )   
''')

full_czi.commit()
