import cv2
import os
import numpy as np


def rgb_split(img_list):        # img_list = array of arrays
    rgb_list = []

    im1 = img_list[0]
    im1 = (im1/65535 * 255).astype(np.uint8)    # was uint16
    im2 = img_list[1]
    im2 = (im2/65535 * 255).astype(np.uint8)
    
    image1 = cv2.cvtColor(im1, cv2.COLOR_GRAY2RGB)
    image2 = cv2.cvtColor(im2, cv2.COLOR_GRAY2RGB)
    
    (b1, g1, r1) = cv2.split(image1)
    (b2, g2, r2) = cv2.split(image2)
   
    for i in range(2, len(img_list)):       # start 2 damit erstes image3 3. ist
        
        im3 = np.array(img_list[i])
        im3 = (im3/65535 * 255).astype(np.uint8)
        image3 = cv2.cvtColor(im3, cv2.COLOR_GRAY2RGB)
        (b3, g3, r3) = cv2.split(image3)

        imback = cv2.merge([b3,g2,r1])     # überlagertes bild
    
        rgb_list.append(imback)
    
        cv2.destroyAllWindows()             # aus zwischenspeicher gelöscht
    
        image1 = image2
        image2 = image3
    
        (b1, g1, r1) = (b2, g2, r2)         # nach vorne verschieben, nächstes Bild hinten an
        (b2, g2, r2) = (b3, g3, r3)         # (b3, g3, r3) wird bei erneuter for überschrieben
            
    return(rgb_list)
    
def rgb_split_solo(img_list, timepoint):        # img_list = array of arrays
    rgb_list = []

    im1 = img_list[timepoint-1]
    im1 = (im1/65535 * 255).astype(np.uint8)    # was uint16
    im2 = img_list[timepoint]
    im2 = (im2/65535 * 255).astype(np.uint8)
    im3 = np.array(img_list[timepoint+1])
    im3 = (im3/65535 * 255).astype(np.uint8)

    image1 = cv2.cvtColor(im1, cv2.COLOR_GRAY2RGB)
    image2 = cv2.cvtColor(im2, cv2.COLOR_GRAY2RGB)
    image3 = cv2.cvtColor(im3, cv2.COLOR_GRAY2RGB)

    (b1, g1, r1) = cv2.split(image1)
    (b2, g2, r2) = cv2.split(image2)
    (b3, g3, r3) = cv2.split(image3)

    imback = cv2.merge([b3,g2,r1])

    return(imback)

def rgbsplitsave(von, hin):
    namelist=[]
    namelistshort=[]

    for names in os.listdir(von):
        
        namelistshort.append(names)     # nur 'pic_xx.png'
        imagename = str(von) + '/' + names      # 'gesamter/weg/von/home/' + names
        namelist.append(imagename)
            
    namelist=sorted(namelist)               # sorted nach 01-02-03...-11-...-21-...
    namelistshort=sorted(namelistshort)     # only ' .czi'

    imagename1 = namelist[0]            # erste image1/2 vor for
    imagename2 = namelist[1]            # damit schleife immer nur 1 bild lesen muss

    image1 = cv2.imread(imagename1)
    image2 = cv2.imread(imagename2)

    (b1, g1, r1) = cv2.split(image1)
    (b2, g2, r2) = cv2.split(image2)

    for i in range(2, len(namelist)):       # start 2 damit erstes image3 3. ist

        imagename3 = namelist[i]
        image3 = cv2.imread(imagename3)
        (b3, g3, r3) = cv2.split(image3)

        imback1 = cv2.merge([r1,g2,b3])     # überlagertes bild
        
        cv2.imwrite((hin) / ('rgb_' + namelistshort[i-2]) , imback1)    # (name, file) i-2 für name der ersten zusammengelegten
        
        cv2.destroyAllWindows()             # aus zwischenspeicher gelöscht

        image1 = image2
        image2 = image3
        
        (b1, g1, r1) = (b2, g2, r2)         # nach vorne verschieben, nächstes Bild hinten an
        (b2, g2, r2) = (b3, g3, r3)         # (b3, g3, r3) wird bei erneuter for überschrieben
        


#%% unused

# from pathlib import Path
# from PIL import Image

# path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
# os.chdir(path)
# import programs.databases.database as db


# def rgb_split_tiles(tiles_list):        # img_list = array of arrays
#     rgb_list = []
#     for image in tiles_list:
#         new_img = []
#         for line in image:
#             new_line = []
#             for tile in line:
                
#                 img_list = tile
    
#                 im1 = img_list[0]
#                 im2 = img_list[1]
                
#                 image1 = cv2.cvtColor(im1, cv2.COLOR_GRAY2RGB)
#                 image2 = cv2.cvtColor(im2, cv2.COLOR_GRAY2RGB)
                
#                 # image1 = cv2.imread(im1)
#                 # image2 = cv2.imread(im2)
                
                
#                 (b1, g1, r1) = cv2.split(image1)
#                 (b2, g2, r2) = cv2.split(image2)
                
#                 for i in range(2, len(img_list)):       # start 2 damit erstes image3 3. ist
                    
#                     im3 = img_list[i]
#                     image3 = cv2.cvtColor(im3, cv2.COLOR_GRAY2RGB)
#                     # image3 = cv2.imread(im3)
#                     (b3, g3, r3) = cv2.split(image3)
                    
#                     imback = cv2.merge([r1,g2,b3])     # überlagertes bild
                
#                     new_line.append(imback)
                
#                     cv2.destroyAllWindows()             # aus zwischenspeicher gelöscht
                
#                     image1 = image2
#                     image2 = image3
                
#                     (b1, g1, r1) = (b2, g2, r2)         # nach vorne verschieben, nächstes Bild hinten an
#                     (b2, g2, r2) = (b3, g3, r3)         # (b3, g3, r3) wird bei erneuter for überschrieben
            
#             new_img.append(new_line)        
#         rgb_list.append(new_img)
#     return(rgb_list)



# data_path = path/'data'
# take_path = data_path/'pics_data/'
# save_path = data_path/'rgb_data'

# imsplitsave(take_path, save_path)

