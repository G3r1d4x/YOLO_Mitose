import cv2
import os
from pathlib import Path


# path = Path(__file__).resolve().parent.parent.parent       # path to 'programs/'
# os.chdir(path)
# import databases.database as db

def imsplitsave(von, hin):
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
        
    # save in img_database at last
    

# data_path = path/'data'
# take_path = data_path/'pics_data/'
# save_path = data_path/'rgb_data'

# imsplitsave(take_path, save_path)

