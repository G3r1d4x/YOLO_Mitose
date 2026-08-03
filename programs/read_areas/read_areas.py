import numpy as np
import programs.databases.database as db
import json


#%% functions

def read_area(coords, radius, img):     # coords = [x, y] ; use img as variable img_list[t]
    y , x = np.ogrid[-radius:radius, -radius:radius]    # circle mask to overlay
    mask = x**2 + y**2 <= radius**2
    cx, cy = int(coords[0]), int(coords[1])
    cymin = cy-radius
    cymax = cy+radius
    cxmin = cx-radius
    cxmax = cx+radius    
        
    while True:
        try:
            area = img[cymin:cymax, cxmin:cxmax]
            values = area[mask]      # = in circle
            return(values)
            break
            
        except IndexError:
            # to fill ones at edge
            
            if (cy-radius) < 0:
            	cymin = 0
            if (cy+radius) > img.shape[0]:
            	cymax = img.shape[0]
            if (cx-radius) < 0:
            	cxmin = 0
            if (cx+radius) > img.shape[1]:
            	cxmax = img.shape[1]
        
            area = img[cymin:cymax, cxmin:cxmax]
            # area needs to start/end in img
            # change -radius to 0, +radius to img.shape
            
            should_x = should_y = radius*2
            fill_x = should_x - area.shape[0]
            fill_y = should_y - area.shape[1]
            
            area_filled = np.pad(area, ((0, fill_x), (0, fill_y)), mode = 'constant', constant_values = np.mean(area))
            values = area_filled[mask]      # = in circle
            return(values)
            break
        

def timespan_area(coords, img_list, radius, img_id, timespan):       # fo specific occurence
    area_in_time = []
    timediff = int(timespan/2)
    # time_here = 0
    # while True:
    for t in range(img_id-timediff, img_id+timediff+1):         # +1 to get 2 over t, python is weird
        # if t >= len(img_list):
        #     break
        # print(t)

        area_in_t = read_area(coords, radius, img_list[t])
        area_in_time.append(float(np.mean(list(area_in_t))))
        # time_here += 1
            
    return(area_in_time)


def timespan_image(coords_by_img, img_list, radius, img_id, timespan, label):       # for specific occurence
    image_in_time = []
    coords_of_areas = []
           # longer array of coords
    

    # if label == 'all':
    for coords in coords_by_img:
        for c in coords:
            try:
                area_in_t = timespan_area(c, img_list, radius, img_id, timespan)
                print('area in', img_id, c, ':', area_in_t)
                image_in_time.append(area_in_t)
                coords_of_areas.append(c)
                
            except:
                if db.type_of_point(c, img_id+1) == str(label):
                    area_in_t = timespan_area(c, img_list, radius, img_id, timespan)
                    print('area in', img_id, c, ':', area_in_t)
                    image_in_time.append(area_in_t)
                    coords_of_areas.append(c)

    coords_linked = []        
    for i in range(len(image_in_time)):
        coords_linked.append([coords_of_areas[i], image_in_time[i]])
            
    return(coords_linked)



def timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, label):

    all_areas = []    
    time = 0
    
    for img_id in img_id_list:
        times_area = timespan_image(coords_by_img, img_list, radius, time, timespan, label)
        all_areas.append(times_area)
        time += 1
        print('read image', img_id, 'time in czi:', time)
    return(all_areas)


def area_detecting(coords_by_img, img_list, img_id_list):      # to use in czi_to_coords
        
    radius = int(input('Radius : '))
    timespan = int(input('Timespan : '))
    label = str(input('Classes : ')).strip("'\"")
    
    chosen_func = str(input('1 czi - 2 image - 3 single area : '))
    
    if chosen_func == '1':
	    area = timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, label)
        
    elif chosen_func == '2':
        img_id = int(input('Image Nr : '))
        area = timespan_image(coords_by_img, img_list, radius, img_id, timespan, label)
        
    elif chosen_func == '3':
        img_id = int(input('Image Nr : '))
        # list coords to choose
        for t in range(len(coords_by_img[img_id])):
            print(t+1, list(coords_by_img[img_id][t]))
        c = int(input('Which coordinate pair : '))
        coords = coords_by_img[img_id][c-1]
        area = timespan_area(coords, img_list, radius, img_id, timespan)
        
    return(area)




def area_detecting_gui(coords_by_img, img_list, img_id_list, label, radius, timespan, chosen_func):
    
    radius = int(radius)
    timespan = int(timespan)
    
    if chosen_func == 'czi':
	    area = timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, label)
        
    elif chosen_func == 'image':
        img_id = int(input('Image Nr : '))
        area = timespan_image(coords_by_img, img_list, radius, img_id, timespan, label)
        
    elif chosen_func == 'single area':
        img_id = int(input('Image Nr : '))
        # list coords to choose
        for t in range(len(coords_by_img[img_id])):
            print(t+1, list(coords_by_img[img_id][t]))
        c = int(input('Which coordinate pair : '))
        coords = coords_by_img[img_id][c-1]
        area = timespan_area(coords, img_list, radius, img_id, timespan)
        
    return(area)


# other options to load

def timeseries_of_coord(coord, img_list, radius, img_id, czi_name):
    new_c = []
    for n in coord:
        new_c.append(int(n))
    area_in_fulltime = []
    for t in range(len(img_list)):
        area_in_time = read_area(new_c, radius, img_list[t])
        area_to_add = np.mean(area_in_time)
        area_in_fulltime.append(float(area_to_add))
    area_in_full_json = json.dumps(area_in_fulltime)
    db.new_timeseries(img_id, new_c, area_in_full_json, czi_name)
    return(area_in_fulltime)


def area_fulltime_czi(coords_by_img, img_list, radius, img_id_list, czi_name):
    all_timeseries = []
    for i in range(len(coords_by_img)):
        img_id = img_id_list[i]
        coordis = coords_by_img[i]
        for c in coordis:
            c = list(c)
            area_in_fulltime = timeseries_of_coord(c, img_list, radius, img_id, czi_name)
            all_timeseries.append(area_in_fulltime)
    return(all_timeseries)


def area_fulltime_img(coords_by_img, img_list, radius, img_id):
    all_timeseries = []
    for coordis in coords_by_img:
        for c in coordis:
            area_in_fulltime = timeseries_of_coord(c, img_list, radius, img_id)
            all_timeseries.append(area_in_fulltime)
    return(all_timeseries)




#%% unused

# from pathlib import Path
# import os
# import aicspylibczi as asczi
# import sys

# path = Path(__file__).resolve().parent.parent
# sys.path.append(str(path))
# programs = path/'programs/'
# data_path = path/'data/'


# czi_name = 'B3+CHIR_d2x2-FAv-Spy650.czi'

# def coord_areas(czi_name, data_path, coords_by_img):
    
#     # start like splitting
#     czi_path = data_path/'czi_data'/str(czi_name)
#     czi_namelist = os.listdir(data_path/'czi_data')
#     channel = int(input('Which channel? '))-1
#     czi_here = asczi.CziFile(str(czi_path))
#     time = czi_here.get_dims_shape()[0]['T'][1]
#     czi_part, _ = czi_here.read_image()
#     imgarr_all = czi_part[0, 0, :, channel, 0, :, ]  # correct (69, 1557, 2290)
#     # czi_id = db.get_czis_id(czi_name)
    
#     img_list = []
    
#     if czi_name in czi_namelist:
        
#         for t in range(time):
#             img = imgarr_all[t]*100
#             img_name = ('pic_'+str(int(t+1)).zfill(2))
#             img_here = tuple([czi_name, channel, img_name])
#             img_list.append(img)

#     # circle
#     radius = 50     # later input
    
#     areas_time = []
    
#     for t in range(len(coords_by_img)):

#         img_here = img_list[t]
#         coords_in_img = np.array(coords_by_img[t])     # list of arrays
#         img_areas = []
#         y , x = np.ogrid[-radius:radius+1, -radius:radius+1]    # circle mask to overlay
#         mask = x**2 + y**2 <= radius**2     # circle
        
#         for cs in range(len(coords_in_img)):
#             while True:
#                 cx, cy = coords_in_img[cs][0] , coords_in_img[cs][1]		# center, whole array being a [100,100]
#                 area = img_here[cy-radius:cy+radius+1, cx-radius:cx+radius+1]
                
#                 try:
#                     values = area[mask]      # = in circle
#                     img_areas.append(np.mean(values))   # would print last one in except
#                     break
                    
#                 except IndexError:      # to filter ones at edge
#                     break

#         areas_time.append(img_areas)
        
#     return(areas_time)



