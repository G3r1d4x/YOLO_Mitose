import numpy as np
import programs.databases.database as db
import json
import matplotlib.pyplot as plt
from pathlib import Path
import openpyxl 

path = Path(__file__).resolve().parent.parent.parent
programs = path/'programs/'
data_path = path/'data'

#%% functions

def read_area(coordis, radius, img):     # coords = [x, y] ; use img as variable img_list[t]
    y , x = np.ogrid[-radius:radius, -radius:radius]    # circle mask to overlay
    mask = x**2 + y**2 <= radius**2
    cx, cy = int(coordis[0]), int(coordis[1])
    cymin = int(cy-radius)
    cymax = int(cy+radius)
    cxmin = int(cx-radius)
    cxmax = int(cx+radius)    
        
    while True:
        try:
            area = img[cymin:cymax, cxmin:cxmax]
            values = area[mask]      # = array in circle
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
            values = area_filled[mask]      # = array in circle
            return(values)
            break



def save_timespan(czi_name, timepoint, coord, area_in_time, channel_name, read_channel, date):
    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    csv_path = str(csv_name_base + date + '.xlsx')
    wb = openpyxl.load_workbook(csv_path)
    slidename = str('timespans channel ' + str(channel_name))
    while True:
        try:
            ws_spans = wb[slidename]
            break
        except:     # doesnt exist
            ws_spans = wb.create_sheet(slidename)
            ws_spans.append(['point id', 'coord x','y', 'grey values'])
            break

    img_id = db.img_id_by_channel_time(czi_name, read_channel, timepoint)       # only takes channel_read
    point_id = db.get_point_id(coord, img_id)
    
    point_values = [point_id, coord[0], coord[1]] + area_in_time
    
    for i in range(len(point_values)):
        cellref = ws_spans.cell(row = (int(point_id) + 1), column = i+1)
        cellref.value = point_values[i]
             
    wb.save(csv_path)


def plot_timespan(timepoint, times, area_in_time, coord, channel_name):
    # plt.figure()
    plt.title('point ' + str(coord) + ' around frame ' + str(timepoint) + ', channel ' + str(channel_name))
    plt.xlabel('frame')
    plt.ylabel('grey values')
    try:
        plt.plot(times, area_in_time, label = str(coord))
    except ValueError:
        del times[0:(len(times) - len(area_in_time))]
        plt.plot(times, area_in_time, label = str(coord))
    plt.vlines(timepoint, ymin = min(area_in_time), ymax = max(area_in_time), colors = 'r', linestyle = '--', linewidth = 1)
    plt.grid(linewidth = 0.3)

def timespan_area_save(coord, img_list, radius, timepoint, timespan, czi_name, channel_name, read_channel, date):       # fo specific occurence

    area_in_time = []
    timepoint = int(timepoint)
    timediff = int(timespan/2)
    times = []
    for t in range(timepoint-timediff, timepoint+timediff+1):         # +1 to get 2 over t, python is weird
        times.append(t)
        try:
            area_in_t = read_area(coord, radius, img_list[t])
            area_in_time.append(float(np.mean(list(area_in_t)))/100)
        except IndexError:
            break
    print('area in channel ' , channel_name, ', frame ', timepoint, coord, ' : ' , area_in_time)  
    save_timespan(czi_name, timepoint, coord, area_in_time, channel_name, read_channel, date)

    return(area_in_time)

def timespan_area(coord, img_list, radius, timepoint, timespan, czi_name, channel_name, read_channel, date):       # fo specific occurence

    area_in_time = []
    timepoint = int(timepoint)
    timediff = int(timespan/2)
    times = []
    for t in range(timepoint-timediff, timepoint+timediff+1):         # +1 to get 2 over t, python is weird
        times.append(t)
        try:
            area_in_t = read_area(coord, radius, img_list[t])
            area_in_time.append(float(np.mean(list(area_in_t)))/100)
        except IndexError:
            break
    print('area in channel ' , channel_name, ', frame ', timepoint, coord, ' : ' , area_in_time)  

    return(area_in_time)

def timespan_area_both(coord, img_list_read, img_list_look, czi_name, read_channel, look_channel, radius, timepoint, timespan, date):
    img_list_list = [img_list_read, img_list_look]
    channel_list = [read_channel, look_channel]
    # plt.figure()
    for i in range(len(img_list_list)):
        img_list = img_list_list[i]
        channel_name = channel_list[i]
        timespan_area(coord, img_list, radius, timepoint, timespan, czi_name, channel_name, read_channel, date)
        



def timespan_image(coords_in_img, timepoint, img_list, radius, timespan, class_labels, channel_name, read_channel, czi_name, date):
    
    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    csv_path = str(csv_name_base + date + '.xlsx')
    wb = openpyxl.load_workbook(csv_path)
    slidename = str('timespans channel ' + str(channel_name))
    while True:
        try:
            ws_spans = wb[slidename]
            break
        except:     # doesnt exist
            ws_spans = wb.create_sheet(slidename)
            ws_spans.append(['point id', 'coord x','y', 'grey values'])
            break

    
    # coords_in_img = coords_by_img[timepoint-1]
    image_in_time = []
    # coords_of_areas = []
    
    for c in coords_in_img:
        try:
            id_read = db.img_id_by_channel_time(czi_name, read_channel, timepoint)
            type_here = db.type_of_point(c, id_read)
            if type_here in class_labels:
                point_id = db.get_point_id(c, id_read)
                area_in_t = timespan_area(c, img_list, radius, timepoint, timespan, czi_name, channel_name, read_channel, date)
                saved_values = [point_id, c[0], c[1]] + area_in_t
                image_in_time.append(saved_values)
        except Exception:
            image_in_time.append([])
            
    for point_values in image_in_time:
        for i in range(len(point_values)):
            cellref = ws_spans.cell(row = (int(point_values[0]) + 1), column = i+1)
            cellref.value = point_values[i]
    
    wb.save(csv_path)
    return(image_in_time)



def timespan_czi(img_list, img_id_list, radius, timespan, class_labels, czi_name, channel_name, read_channel, date):

    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    csv_path = str(csv_name_base + date + '.xlsx')
    wb = openpyxl.load_workbook(csv_path)
            
    slidename = str('timespans channel ' + channel_name)
    while True:
        try:
            ws_spans = wb[slidename]
            break
        except:     # doesnt exist
            ws_spans = wb.create_sheet(slidename)
            ws_spans.append(['point id', 'coord x','y', 'grey values'])
            break
    
    all_areas = []    
    
    for i in img_id_list[:-1]:
        coords_in_img = db.points_in_img(i)
        img_id_read = db.img_id_by_channel_time(czi_name, read_channel, i)
        for c in coords_in_img:
            # try:
                type_here = db.type_of_coord(c, img_id_read)
                if type_here in class_labels:
                    point_id = db.get_point_id(c, img_id_read)
                    area_in_t = timespan_area(c, img_list, radius, i, timespan, czi_name, channel_name , read_channel, date)
                    saved_values = [point_id, c[0], c[1]] + area_in_t
                    all_areas.append(saved_values)
            # except:
            #     all_areas.append([])

    for point_values in all_areas:
        for i in range(len(point_values)):
            cellref = ws_spans.cell(row = (int(point_values[0]) + 1), column = i+1)
            cellref.value = point_values[i]
    
    wb.save(csv_path)
    return(all_areas)


def area_timespan_czi(img_list, img_id_list, radius, timespan, class_labels, czi_name, channel_name, read_channel, look_channel, date):
    
    csv_name_base = str(data_path/('timeseries/timeseries_' + czi_name[:-4] + '_'))
    csv_path = str(csv_name_base + date + '.xlsx')
    wb = openpyxl.load_workbook(csv_path)
    
    slidename = str('timespans channel ' + channel_name)
    while True:
        try:
            ws_spans = wb[slidename]
            break
        except:     # doesnt exist
            ws_spans = wb.create_sheet(slidename)
            ws_spans.append(['point id', 'coord x','y', 'grey values'])
            break
    
    all_timespan = []
    coords_by_img = db.coords_by_image(czi_name, read_channel)
    for i in range(int(len(coords_by_img))):
        coordis = coords_by_img[i]
        for c in coordis:
            c = list(c)
            area_in_fulltime = timespan_area(c, img_list, radius, i, timespan, czi_name, channel_name , read_channel, date)
            all_timespan.append(area_in_fulltime)
    
    for point_values in all_timespan:
        for i in range(len(point_values)):
            cellref = ws_spans.cell(row = (int(point_values[0]) + 1), column = i+1)
            cellref.value = point_values[i]

    wb.save(csv_path)
    return(all_timespan)

def area_detecting(img_list, img_id_list, czi_name, read_channel, date):      # to use in czi_to_coords
        
    radius = int(input('Radius : '))
    timespan = int(input('Timespan : '))
    labels = str(input('Classes : ')).strip("'\"")
    
    chosen_func = str(input('1 czi - 2 image - 3 single area : '))
    
    coords_by_img = db.coords_by_image(czi_name, read_channel)
    
    if chosen_func == '1':
	    area = timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, labels, date)
        
    elif chosen_func == '2':
        img_id = int(input('Image Nr : '))
        area = timespan_image(coords_by_img, img_list, radius, img_id, timespan, labels, date)
        
    elif chosen_func == '3':
        img_id = int(input('Image Nr : '))
        # list coords to choose
        for t in range(len(coords_by_img[img_id])):
            print(t+1, list(coords_by_img[img_id][t]))
        c = int(input('Which coordinate pair : '))
        coords = coords_by_img[img_id][c-1]
        area = timespan_area(coords, img_list, radius, img_id, timespan, read_channel, date)
        
    return(area)




def area_detecting_gui(img_list, img_id_list, labels, radius, timespan, chosen_func, czi_name, read_channel, date):
    
    radius = int(radius)
    timespan = int(timespan)
    coords_by_img = db.coords_by_image(czi_name, read_channel)
    
    if chosen_func == 'czi':
	    area = timespan_czi(coords_by_img, img_list, img_id_list, radius, timespan, labels, date)
        
    elif chosen_func == 'image':
        img_id = int(input('Image Nr : '))
        area = timespan_image(coords_by_img, img_list, radius, img_id, timespan, labels, date)
        
    elif chosen_func == 'single area':
        img_id = int(input('Image Nr : '))
        # list coords to choose
        for t in range(len(coords_by_img[img_id])):
            print(t+1, list(coords_by_img[img_id][t]))
        c = int(input('Which coordinate pair : '))
        coords = coords_by_img[img_id][c-1]
        area = timespan_area(coords, img_list, radius, img_id, timespan, read_channel, date)
        
    return(area)


# other options to load

def timeseries_of_coord(coord, img_list, radius, img_id, czi_name, channel_name):
    new_c = []
    for n in coord:
        new_c.append(int(n))
    area_in_fulltime = []
    for t in range(len(img_list)):
        area_in_time = read_area(new_c, radius, img_list[t])
        area_to_add = np.mean(area_in_time)
        area_down = area_to_add/100
        area_in_fulltime.append(float(area_down))
    area_in_full_json = json.dumps(area_in_fulltime)
    db.new_timeseries(img_id, new_c, area_in_full_json, czi_name, channel_name)
    return(area_in_fulltime)



def area_fulltime_img(img_list, radius, img_id, czi_name, read_channel, channel_name):
    all_timeseries = []
    coords_by_img = db.coords_by_image(czi_name, read_channel)
    for coordis in coords_by_img:
        for c in coordis:
            area_in_fulltime = timeseries_of_coord(c, img_list, radius, img_id, czi_name, channel_name)
            all_timeseries.append(area_in_fulltime)
    return(all_timeseries)


def area_fulltime_czi(img_list, radius, img_ids, czi_name, read_channel, channel_name):
    all_timeseries = []
    coords_by_img = db.coords_by_image(czi_name, read_channel)
    for i in range(int(len(coords_by_img))):
        img_id = img_ids[i]
        coordis = coords_by_img[i]
        for c in coordis:
            c = list(c)
            area_in_fulltime = timeseries_of_coord(c, img_list, radius, img_id, czi_name, channel_name)
            all_timeseries.append(area_in_fulltime)
    return(all_timeseries)







def plot_series(timepoint, area_in_time, coord, channel_name):
    # plt.figure()
    plt.title('point ' + str(coord) + ' channel ' + str(channel_name))
    plt.xlabel('frame')
    plt.ylabel('grey values')
    plt.plot(area_in_time, label = str(coord))
    plt.vlines(timepoint, ymin = min(area_in_time), ymax = max(area_in_time), colors = 'r', linestyle = '--', linewidth = 1)
    plt.grid(linewidth = 0.3)


def series_area(coord, img_list, img_id, radius, czi_name, channel_name, timepoint):
    series = db.series_from_here(coord, img_id)
    area_in_time = []
    for t in range(len(series)):
        try:
            area_in_t = read_area(coord, radius, img_list[t])
            area_in_time.append(float(np.mean(list(area_in_t))))
        except IndexError:
            break
    print('area in ', coord, ', channel ' , channel_name)  
    
    # plot_series(timepoint, area_in_time, coord, channel_name)
          
    return(area_in_time)


def series_both(coord, img_list_read, img_list_look, read_channel, look_channel, radius, czi_name, timepoint):
    img_list_list = [img_list_read, img_list_look]
    channel_list = [read_channel, look_channel]
    for i in range(len(img_list_list)):
        img_list = img_list_list[i]
        channel_name = channel_list[i]
        img_id = db.img_id_by_channel_time(czi_name, channel_name, timepoint)
        series_area(coord, img_list, img_id, radius, czi_name, channel_name, timepoint)
















# def plot_series(coord, img_id, czi_name):
#     plt.figure()
#     plt.xlabel('time')
#     plt.ylabel('grey values')
    
#     series = db.series_from_here(coord, img_id)
#     point = db.time_of_event(coord, czi_name)
    
#     plt.plot(series, label = str(coord))
#     plt.vlines(point, ymin = min(series), ymax = max(series), colors = 'r', linestyle = ':', linewidth = 1)
    

# def plot_series_both(czi_name, coord, timepoint, read_channel, look_channel):
#     channel_list = [read_channel, look_channel]
#     for channel_name in channel_list:
#         img_id = db.img_id_channel_time(czi_name, channel_name, timepoint)
#         plot_series(coord, img_id, czi_name)


    
# def plot_series_both(coord, czi_name, read_channel, look_channel, timepoint):
#     for channel_here in [read_channel, look_channel]:
#         if channel_here == read_channel:
#             id_read = db.img_id_read_channel(czi_name, read_channel, timepoint)
#             plot_series(coord, id_read, czi_name)
#             plt.title('Timeseries channel ', read_channel, 'time', timepoint)
        
#         elif channel_here == look_channel:
#             id_look = db.img_id_read_channel(czi_name, look_channel, timepoint)
#             plot_series(coord, id_look, czi_name)
#             plt.title('Timeseries channel ', look_channel, 'time', timepoint)
    
    # id_read = db.img_id_read_channel(czi_name, read_channel, timepoint)
    # id_look = db.img_id_look_channel(czi_name, look_channel, timepoint)
    
    # for id_here in [id_read, id_look]:
    #     plot_series_area(coord, id_here, czi_name)
    #     plt.title('channel ', )
    
    


def plot_series_image(img_id, czi_name, read_channel, look_channel):
    plt.figure()
    plt.xlabel('frame')
    plt.ylabel('grey values')
    timepoint = db.get_img_time(img_id)
    read_id = db.img_id_by_channel_time(czi_name, read_channel, timepoint)
    look_id = db.img_id_by_channel_time(czi_name, look_channel, timepoint)    
    coordis = db.coords_from_image(read_id)  # needs id read
    for c in coordis:
        plot_series(c, look_id, czi_name)    # id look
    plt.legend()
        
        
# def plot_czi(coords_by_img, czi_name):
    # plt.figure()
    # plt.xlabel('time')
    # plt.ylabel('grey values')
    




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



