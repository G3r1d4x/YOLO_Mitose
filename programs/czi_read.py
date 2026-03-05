# changes only in branch 01_czi_read

import aicspylibczi as asczi
import numpy as np
from PIL import Image
from pathlib import Path
import inspect
import database as db
import sqlite3

def read_czi(czi_name):
    
    frame = inspect.currentframe()
    path = inspect.getfile(frame)
    path = Path(path).parent.parent
    data_path = path/'data'
    czi_path = data_path/str('czi_data/' + czi_name)
                 
    czi_here = asczi.CziFile(czi_path)
    czi_part, _ = czi_here.read_image()
    conn = sqlite3.connect('czi_imgs_tiles.db')
    cur = conn.cursor()
    db.new_czi(str(czi_name))
    return czi_part

def imarr(tile, time):
    imgarr = tile[0, 0, time, 1, 0, :, ]    # dims = HSTCZYX
    return imgarr

def single_im(czi_name, number):
    single_im = imarr(read_czi(czi_name), number)*100    # Verstärkt zum sichtbar machen, hoher kontrast jetzt
    return single_im

def zeitlist():
    von = int(input('Aufnahme von Bild : '))
    bis = int(input('Aufnahme bis Bild : '))
    nums = np.linspace(von-1, bis-1, num=bis-von+1)     # pic-nummern zu list-index
    return nums

def list_ims(czi_name):
    czi_here = asczi.CziFile(czi_name)
    # used_czi = read_czi(czi_name)       # read_czi gibt nur tile, benötigt noch imarr auf alle angewandt
    time = czi_here.get_dims_shape()[0]['T'][1]     # T zeigt (0,69)
    print('Gesamtaufnahmen : ', time)
    im_list = []
    nums = zeitlist()
    for n in nums:
        im_list.append(single_im(czi_name, int(n))) 
    return nums, im_list        # https://www.geeksforgeeks.org/python/g-fact-41-multiple-return-values-in-python/
       
# 23.01.2026
def imsave(czi_name):             
    nums, imlist = list_ims(czi_name)
    
    path = Path(__file__).resolve().parent.parent
    data_path = path/'data'
    save_path = data_path/'pics_data'
           
    x = 0
    for t in nums:
        img = Image.fromarray(imlist[x])
        img.save((save_path) / ('pic_'+str(int(t+1)).zfill(2)+'.png'))  # zfill für 0X_ im Name, für sortiert bei RGB_split
        x = x+1

# look path with
# from pathlib import Path

# BASE_DIR = Path(__file__).resolve().parent.parent	# .parent = program ; .parent.parent = /head
# DATA_DIR = BASE_DIR / "data"

# used_data = DATA_DIR / "raw" / "image1.czi"		# = /head/raw/image1.czi

czi_name = 'B2+CTRL_d2x2-FAv-Spy650.czi'

# read_czi(czi_name)
# path = Path(__file__).resolve().parent.parent
# data_path = path/'data'
# czi_path = data_path/str(czi_name)


# imsave(czi_name, save_path)
