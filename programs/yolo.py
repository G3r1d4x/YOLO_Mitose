import cv2
import math
import cvzone
from ultralytics import YOLO
from pathlib import Path
import os

# path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
# os.chdir(path)
import programs.databases.database as db

# https://pyseek.com/2024/08/object-detections-in-images-using-yolo-in-python/#Load_the_Image

# cv2.imshow("Image pure", img)     # zum Test vor-nach

           


#%% to show image

# draw_box(results, img, class_labels)

# cv2.imshow("Image w boxes", img)
# cv2.imwrite(save_folder + img_name + '_detect.png', img)

# # Close window when 'q' button is pressed
# while True:
#     if cv2.waitKey(1) & 0xFF == ord('q'):       # press Q to quit
#         break
# cv2.destroyAllWindows()
# cv2.waitKey(1)            



#%% functions

# Loop through the detections and draw bounding boxes
def draw_box(results, img, labels):         # 
    for r in results:
        boxes = r.boxes
        for box in boxes:
            
            conf = math.ceil((box.conf[0] * 100)) / 100
            cls = int(box.cls[0])
            
            label = labels[cls]
            
            if label in labels:
                
                if conf > 0.4 :
                    print('found : ', label)
                    x1, y1, x2, y2 = box.xyxy[0]                            # boxen bereits aus YOLO
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)     
            
                    w, h = x2 - x1, y2 - y1                     # Breite/Höhe der Boxen
                    cvzone.cornerRect(img, (x1, y1, w, h))
                    cvzone.putTextRect(img, f'{label} {conf}', (x1, y1 - 10), scale=0.8, thickness=1, colorR=(255, 0, 0))
                    
                
def sort_names(take_path):
    img_list = []
    for i in os.listdir(take_path):
        img_list.append(take_path / i)
    img_list = sorted(img_list)
    return img_list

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
                    print('\n directory' , str(save_path).rsplit('/', 1)[1], 'exists')
                    return('1')
                    break

def draw_boxes(take_path, save_path, model, labels_here):
    img_list = sort_names(take_path)
    build_direc(save_path)
    results = []
    for n in range(len(img_list)):
        results.append(model(img_list[n]))
    for i in range(len(img_list)):
        img = cv2.imread(img_list[i])
        img_name = str(img_list[i]).rsplit('/', 1)[1][:-4]
        print(img_name)
        draw_box(results[i], img, labels_here)       
        cv2.imwrite(save_path / (img_name + '_detect.png'), img)



#%% test area

# path = Path(__file__).resolve().parent.parent.parent        # 
# data_path = path/'data/'
# long_path = 'B2+CTRL_d2x2-FAv-Spy650.czi/channel_2/rgb_pic_04'
# take_path = data_path/'split_data'/long_path
# save_path = data_path/'yolo_data'/long_path

# img = cv2.imread(take_path)


# train61 = path/'programs/yolo/yolomodelle/train61/weights/last.pt'    # .pt == pretrained
# train39 = path/'programs/yolo/yolomodelle/train39/weights/last.pt'    # .pt == pretrained

# model = YOLO(train39)
# class_labels = ['mitosis', 'apoptosis']

# results = model(img)

# draw_boxes(take_path, save_path, model, class_labels)


# img_list = sort_names(take_path)

# results = []
# for n in range(len(img_list)):
#     results.append(model(img_list[n]))



# for i in range(len(img_list)):
#     draw_box(results[i], cv2.imread(img_list[i]), class_labels)



