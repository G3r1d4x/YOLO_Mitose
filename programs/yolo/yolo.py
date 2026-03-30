import cv2
import math
import cvzone
from ultralytics import YOLO
from pathlib import Path
import os

path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
os.chdir(path)
import databases.database as db

# https://pyseek.com/2024/08/object-detections-in-images-using-yolo-in-python/#Load_the_Image

path = '/mnt/myssd/home/Uni-Zeug/arbeit/MA_Mrowka/MA_Program/'

train61 = path + 'P04_YOLO/yolomodelle/train61/weights/last.pt'    # .pt == pretrained
model = YOLO(train61)

img_folder = path + 'tests/split_test/'

img_name = 'rgb_pic_04_tile_2_2'

img_path = img_folder + img_name + '.png'   # für mehr ausweiten, ggf zufällig/alle

save_folder = path + 'tests/yolo_test/'

img = cv2.imread(img_path)

results = model(img)

class_labels = ['apoptosis', 'mitosis']

# cv2.imshow("Image pure", img)     # zum Test vor-nach

# Loop through the detections and draw bounding boxes
def draw_box(results, img, labels):
    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = box.xyxy[0]                            # boxen bereits aus YOLO
            x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)     
    
            w, h = x2 - x1, y2 - y1                     # Breite/Höhe der Boxen
            cvzone.cornerRect(img, (x1, y1, w, h))
            conf = math.ceil((box.conf[0] * 100)) / 100
            cls = int(box.cls[0])
            
            if conf > 0.3:
                cvzone.putTextRect(img, f'{labels[0]} {conf}', (x1, y1 - 10), scale=0.8, thickness=1, colorR=(255, 0, 0))
            


#%% to show image

draw_box(results, img, class_labels)

cv2.imshow("Image w boxes", img)
cv2.imwrite(save_folder + img_name + '_detect.png', img)

# Close window when 'q' button is pressed
while True:
    if cv2.waitKey(1) & 0xFF == ord('q'):       # press Q to quit
        break
cv2.destroyAllWindows()
cv2.waitKey(1)            
