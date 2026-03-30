import cv2
from ultralytics import YOLO
from pathlib import Path
import os

path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
os.chdir(path)
import databases.database as db

path = '/mnt/myssd/home/Uni-Zeug/arbeit/MA_Mrowka/MA_Program/'

img_folder = path + 'tests/split_test/'
img_name = 'rgb_pic_04_tile_2_2'
img_path = img_folder + img_name + '.png'   # für mehr ausweiten, ggf zufällig/alle
save_folder = path + 'tests/yolo_test/'

img = cv2.imread(img_path)

train61 = path + 'P04_YOLO/yolomodelle/train61/weights/last.pt'    # .pt == pretrained
model = YOLO(train61)

results = model(img)

class_labels = ['apoptosis', 'mitosis']

def give_coords(results, img):
    for r in results:
        coords_all = []
        boxes = r.boxes
        for box in boxes:
            coords_box = []
            print('here box')
            x1, y1, x2, y2 = box.xyxy[0]                            # boxen bereits aus YOLO
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)     
            w, h = x2 - x1, y2 - y1
            mw = x2 - w/2
            coords_box.append(int(mw))
            mh = y2 - h/2
            coords_box.append(int(mh))
            coords_all.append(coords_box)
        return coords_all
            















#%% auf groß übertragen

# tile[y][x]
# coord_y = coord_y + 640*y
# coord_x = coord_x + 640*x

# letzes tile ?
# noch startpunkte tiles?
# globale variablen

# metadaten
