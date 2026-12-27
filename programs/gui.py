# https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
import PyQt5.QtCore as qcore
import PyQt5.QtWidgets as qwid
import PyQt5.QtGui as qgui
# import PIL
import sys
from pathlib import Path
import os
import aicspylibczi as asczi
from ultralytics import YOLO
# import cv2
# import sys
# import mysql.connector
import matplotlib.pyplot as plt
from matplotlib.widgets import TextBox, Button
import openpyxl
import numpy as np
import datetime
# import torch
import gc

root_path = Path(__file__).resolve().parent.parent.parent.parent.parent.parent.parent.parent.parent
path = Path(__file__).resolve().parent.parent
sys.path.append(str(path))
programs = path/'programs/'
data_path = path/'data'
db_name = 'czi_imgs_tiles'

import programs.main as main
import programs.databases.database as db
import programs.read_czi.czi_read as czi_read
import programs.rgb_split.rgb_split as rgb_split
import programs.pic_split.pic_split as pic_split
# import programs.yolo.yolo as yolo
# import programs.coords.coords as coords
import programs.read_areas.read_areas as read_areas

os.environ.pop("QT_QPA_PLATFORM_PLUGIN_PATH", None) # helps problems pyqt-cv2

# for the pop out windows Go to Tools >> Preferences >> IPython console >> Graphics >> Backend:Inline, change "Inline" to "Automatic", click "OK"

#%% for console

class text_console(qcore.QObject):
    text = qcore.pyqtSignal(str)

    def __init__(self, original_stream):
        super().__init__()
        self._original = original_stream     # keep IPython's stream alive

    def write(self, text_here):
        if text_here:
            self.text.emit(str(text_here))
            qwid.QApplication.processEvents()   # reload line, can be much process
        if self._original:                   # also write to IPython console
            self._original.write(text_here)
            self._original.flush()

    def flush(self):
        if self._original:
            self._original.flush()

#%% test for choosing czi

base = ['', 'Full directory', 'Single czi', 'Look at images']

read_funcs = ['czi to timeseries', 'czi to coords', 'coords to timeseries', 'czi to tiles', 'read_czi', 'save_czi', 'rgb_split', 'pic_split'] 

look_funcs = ['single area', 'areas of image', 'areas of czi', 'timeseries point', 'timeseries images', 'timeseries czi']   # , 'points by type'

class MainWindow(qwid.QMainWindow):     # to start window and use functions on self
    def __init__(self, choosings):     # start
        super().__init__()
        
        # self.butt_check = False
        self.curr_func = 'Single czi'
        self.curr_czi = None
        self.curr_read_channel = 2
        self.curr_look_channel = 1
        self.img_list_read = []
        self.img_list_look = []
        self.class_rates = []
        self.curr_img = None
        self.timepoint = None
        self.timediff = None
        self.curr_img_id_read = None
        self.curr_img_id_look = None
        self.curr_tile = None
        self.tile_name_list = None
        # self.curr_coords = None
        self.curr_point = None
        self.curr_confi_min = 33
        self.curr_confi_max = 100
        self.curr_rate = 0
        # self.radius_now = 2
        # self.timespan_now = 7
        # self.filename = None
        self.class_labels = ['apoptosis', 'mitosis']
        self.class_rate_list = list(range(0,10))
        for r in self.class_rate_list:
            self.class_rates.append(str(r))
        self.modelname = 'model_final.pt'
        self.img_size = None
        self.curr_date = datetime.datetime.today().strftime('%Y%m%d')
        
        self.reset_check_1 = 0
        self.reset_check_2 = 0

        # set values
        

        self.setWindowTitle("CZI Reader")       # self == qwid.QMainWindow
        # self.setFixedSize(qcore.QSize(1200,900))
        self.showMaximized()

        self.layoutbase = qwid.QGridLayout()     # 2 x 3
        self.layoutOL = qwid.QGridLayout()       # up left, choosing functions
        self.layoutOR = qwid.QGridLayout()       # up right, show ilog
        self.layoutML = qwid.QGridLayout()       # mid left, show ilog
        self.layoutMR = qwid.QGridLayout()       # mid right, show ilog
        self.layoutUL = qwid.QGridLayout()       # down left, show image
        self.layoutUR = qwid.QGridLayout()       # down right, show image

        self.lines = qwid.QLabel(150 * '-')
 
        self.layoutbase.setHorizontalSpacing(50)
        self.layoutOL.setSpacing(10)
        self.layoutOR.setSpacing(10)
        self.layoutML.setSpacing(10)
        self.layoutMR.setSpacing(10)
        self.layoutUL.setSpacing(10)
        self.layoutUR.setSpacing(10)
        
        
        
        # up left

        main_text_OL = qwid.QLabel('Choose the functions')
        self.layoutOL.addWidget(main_text_OL, 0, 1)
        
        self.func_list = qwid.QComboBox()
        self.sub_func_list = qwid.QComboBox()


        self.func_data_list = qwid.QPushButton('Browse czis')      # open czi directory
        self.func_data_list.clicked.connect(self.browse_czi)
        
        self.load_imgs_button = qwid.QPushButton('Load Events')
        self.load_imgs_button.setStyleSheet('background-color: #90EE90')
        # self.load_imgs_button.clicked.connect(self.load_imgs)
        self.load_imgs_button.clicked.connect(self.load_events)

        
        self.func_img_list = qwid.QComboBox()
        self.func_event_list = qwid.QComboBox()
        self.func_tile_list = qwid.QComboBox()
        self.func_point_list = qwid.QComboBox()
        self.choose_read_channel = qwid.QLineEdit()
        self.choose_look_channel = qwid.QLineEdit()
        self.reset_checkbox_1 = qwid.QTextEdit()
        self.reset_checkbox_2 = qwid.QTextEdit()
        
        
        self.func_list.addItems(base)  
        self.func_list.currentTextChanged.connect(self.select_base_function)     # type: PyQt5.QtCore.QMetaObject.Connection

        func_text = qwid.QLabel('Main part :')
        self.layoutOL.addWidget(func_text, 1, 0)
        self.layoutOL.addWidget(self.func_list, 1, 1)
        
        sub_text = qwid.QLabel('Sub-Function :			  ')
        self.layoutOL.addWidget(sub_text, 2, 0)
        self.layoutOL.addWidget(self.sub_func_list, 2, 1)
        
        data_text = qwid.QLabel('CZI :')
        self.layoutOL.addWidget(data_text, 3, 0)
        self.layoutOL.addWidget(self.func_data_list, 3, 1)
        
        filename_text = qwid.QLabel('Current czi : ')
        self.layoutOL.addWidget(filename_text, 4, 0)
        self.filename_display = qwid.QLineEdit()
        self.filename_display.setReadOnly(True)
        self.layoutOL.addWidget(self.filename_display, 4, 1)
        
        time_length_text = qwid.QLabel('Length czi : ')
        self.layoutOL.addWidget(time_length_text, 5, 0)
        self.time_length_display = qwid.QLineEdit()
        self.time_length_display.setReadOnly(True)
        self.layoutOL.addWidget(self.time_length_display, 5, 1)
        
        
        self.layoutOL.addWidget(self.load_imgs_button, 6, 1)
        
        
        event_format = qwid.QLabel(' id, x , y , frame , type , confidence , rating')
        self.layoutOL.addWidget(event_format, 7, 1)
        
        img_text = qwid.QLabel('Event :')
        self.layoutOL.addWidget(img_text, 8, 0)
        # self.layoutOL.addWidget(self.func_img_list, 8, 1)
        self.layoutOL.addWidget(self.func_event_list, 8, 1)
        

        self.layoutOL.addWidget(qwid.QLabel(''), 9, 0)
        
        self.layoutbase.addLayout(self.layoutOL, 0, 0)
        
        
        
        
        
        
        # mid left databases
        
        
        database_text = qwid.QLabel('Current database : ')
        self.layoutML.addWidget(database_text, 1, 0)
        self.database_display = qwid.QLineEdit()
        # self.database_display.setReadOnly(True)
        self.layoutML.addWidget(self.database_display, 1, 1)
        
        self.save_button = qwid.QPushButton('Save Database')
        self.save_button.setStyleSheet('background-color: #90EE90')
        self.save_button.clicked.connect(self.save_data)
        self.layoutML.addWidget(self.save_button, 2, 0)
        
        self.load_button = qwid.QPushButton('Load Database')
        self.load_button.setStyleSheet('background-color: #90EE90')
        self.load_button.clicked.connect(self.load_data)
        self.layoutML.addWidget(self.load_button, 2, 1)
        
        self.layoutML.addWidget(qwid.QLabel(''), 3, 0)
        
        self.reset_button = qwid.QPushButton('Reset Databases (press both)')
        self.reset_button.setStyleSheet('background-color: #FF6666')
        self.reset_button.clicked.connect(self.reset_data)
        self.layoutML.addWidget(self.reset_button, 4, 0)
        
        self.reset_button2 = qwid.QPushButton('Reset Databases (press both)')
        self.reset_button2.setStyleSheet('background-color: #FF6666')
        self.reset_button2.clicked.connect(self.reset_data2)
        self.layoutML.addWidget(self.reset_button2, 4, 1)

        self.reset_checkbox_1 = qwid.QLineEdit()
        self.reset_checkbox_1.setReadOnly(True)
        self.layoutML.addWidget(self.reset_checkbox_1, 5, 0)
        
        self.reset_checkbox_2 = qwid.QLineEdit()
        self.reset_checkbox_2.setReadOnly(True)
        self.layoutML.addWidget(self.reset_checkbox_2, 5, 1)
        
        self.layoutML.addWidget(qwid.QLabel(''), 6, 0)
        
        self.layoutbase.addLayout(self.layoutML, 1, 0)
        
        
        
        
        
        


        # down left, log
        
        self.console = qwid.QTextEdit()
        self.console.setReadOnly(True)
        self.console.setStyleSheet('background-color: gray; color: lightgreen; ')
        
        _original_out = sys.stdout
        _original_err = sys.stderr
                
        self.con_out = text_console(_original_out)
        self.con_out.text.connect(lambda t: self.print_to_console(t, error=False))
        sys.stdout = self.con_out                # ← sys.stdout, not sys.consol_out
        
        self.con_err = text_console(_original_err)
        self.con_err.text.connect(lambda t: self.print_to_console(t, error=True))
        sys.stderr = self.con_err   
        
        self.layoutUL.addWidget(self.console, 0, 0)
        
        self.layoutbase.addLayout(self.layoutUL, 2, 0)
        
        
        
        
        
        
        
        # up right, reading
        
        main_text_OR = qwid.QLabel('Value input : Reading czi')
        main_text_OR.setFixedHeight(45)
        self.layoutOR.addWidget(main_text_OR, 0, 1)
                
        self.model = qwid.QPushButton('Browse models')      # open directory
        self.model.clicked.connect(self.browse_models)

        self.new_label = qwid.QLineEdit()
        self.new_label.returnPressed.connect(self.append_label)
        # self.new_label.returnPressed.connect(self.load_labels)

        self.display_labels = qwid.QListWidget()
        self.display_labels.setFixedHeight(56)
        self.display_labels.setSelectionMode(qwid.QListWidget.SingleSelection)
        self.del_labels = qwid.QPushButton('Delete labels')      # open directory
        self.del_labels.clicked.connect(self.clear_labels)

        self.display_date = qwid.QSpinBox()
        self.display_date.setMaximum(29991231)
        self.curr_confi_min = qwid.QSpinBox()
        self.curr_confi_max = qwid.QSpinBox()
        self.curr_confi_max.setMaximum(100)
        self.curr_radius = qwid.QSpinBox()
        self.curr_radius.setMaximum(99)


        # input
        
        date_input_text = qwid.QLabel('Date in format YYYYMMDD :         ')
        self.layoutOR.addWidget(date_input_text, 1, 0)
        self.layoutOR.addWidget(self.display_date, 1, 1, 1, 2)
        
        self.show_channels_button = qwid.QPushButton('Display channels')
        self.show_channels_button.setStyleSheet('background-color: #90EE90')
        self.show_channels_button.clicked.connect(self.compare_channels)
        self.layoutOR.addWidget(self.show_channels_button, 2, 1, 1, 2)
        
        read_channel_text = qwid.QLabel('Reference channel : ')
        self.layoutOR.addWidget(read_channel_text, 3, 0)
        self.layoutOR.addWidget(self.choose_read_channel, 3, 1, 1, 2)
        
        look_channel_text = qwid.QLabel('Leak channel : ')
        self.layoutOR.addWidget(look_channel_text, 4, 0)
        self.layoutOR.addWidget(self.choose_look_channel, 4, 1, 1, 2)
        
        model_name = qwid.QLabel('YOLO Model : ')
        self.layoutOR.addWidget(model_name, 5, 0)
        self.layoutOR.addWidget(self.model, 5, 1, 1, 2)  

        modelname_text = qwid.QLabel('Current yolo model : ')
        self.layoutOR.addWidget(modelname_text, 6, 0)
        self.modelname_display = qwid.QLineEdit()
        self.modelname_display.setReadOnly(True)
        self.layoutOR.addWidget(self.modelname_display, 6, 1, 1, 2)

        # input labels
        
        label_text = qwid.QLabel('Class labels :')
        self.layoutOR.addWidget(label_text, 7, 0)
        self.layoutOR.addWidget(self.new_label, 7, 1, 1, 2)
        self.layoutOR.addWidget(self.del_labels, 8, 0)    
        self.layoutOR.addWidget(self.display_labels, 8, 1, 1, 2)
        
        confi_input = qwid.QLabel('Confidence in % :')
        self.layoutOR.addWidget(confi_input, 9, 0)
        self.layoutOR.addWidget(self.curr_confi_min, 9, 1)
        self.layoutOR.addWidget(self.curr_confi_max, 9, 2)
        
        radius_input = qwid.QLabel('Radius in px :')
        self.layoutOR.addWidget(radius_input, 10, 0)
        self.layoutOR.addWidget(self.curr_radius, 10, 1, 1, 2)
        
        self.layoutOR.addWidget(qwid.QLabel(''), 11, 0)
        
        self.layoutbase.addLayout(self.layoutOR, 0, 1)
        
        
        
        
        










        # mid right, looking
        
        main_text_MR = qwid.QLabel('Value input : Looking at already read Points')
        main_text_MR.setFixedHeight(45)
        self.layoutMR.addWidget(main_text_MR, 0, 1)
        
        self.curr_timespan = qwid.QSpinBox()
        self.curr_rating = qwid.QSpinBox()
        self.curr_rating.setMaximum(9)
        self.img_size = qwid.QSpinBox()
        self.img_size.setMaximum(2000)
        
        self.new_rate = qwid.QLineEdit()
        self.new_rate.returnPressed.connect(self.append_rate)
        
        self.display_rates = qwid.QListWidget()
        self.display_rates.setFixedHeight(25)
        self.display_rates.setSelectionMode(qwid.QListWidget.SingleSelection)
        self.del_rates = qwid.QPushButton('Delete rates')      # open directory
        self.del_rates.clicked.connect(self.clear_rates)
        
        frame_text = qwid.QLabel('Current Frame : ')
        self.layoutMR.addWidget(frame_text, 1, 0)
        self.frame_display = qwid.QLineEdit()
        self.frame_display.setReadOnly(True)
        self.layoutMR.addWidget(self.frame_display, 1, 1)
        
        img_id_text = qwid.QLabel('Current Frame ID : 		  ')
        self.layoutMR.addWidget(img_id_text, 2, 0)
        self.img_id_display = qwid.QLineEdit()
        self.img_id_display.setReadOnly(True)
        self.layoutMR.addWidget(self.img_id_display, 2, 1)
        
        rate_input = qwid.QLabel('Rating of Event :')
        self.layoutMR.addWidget(rate_input, 3, 0)
        self.layoutMR.addWidget(self.curr_rating, 3, 1)        
        
        # needs work
        
        rating_text = qwid.QLabel('Ratings :')
        self.layoutMR.addWidget(rating_text, 4, 0)
        self.layoutMR.addWidget(self.new_rate, 4, 1)
        self.layoutMR.addWidget(self.del_rates, 5, 0)    
        self.layoutMR.addWidget(self.display_rates, 5, 1)
        
        timespan_input = qwid.QLabel('Timespan :')
        self.layoutMR.addWidget(timespan_input, 6, 0)
        self.layoutMR.addWidget(self.curr_timespan, 6, 1)
        
        imgsize_input = qwid.QLabel('Shown Img Size :')
        self.layoutMR.addWidget(imgsize_input, 7, 0)
        self.layoutMR.addWidget(self.img_size, 7, 1)

        self.layoutbase.addLayout(self.layoutMR, 1, 1)
        



        # down right



        self.start_button = qwid.QPushButton('Start')      # open czi directory
        self.start_button.setFixedHeight(75)
        self.start_button.setFixedWidth(420)
        self.start_button.setStyleSheet('background-color: #90EE90')
        self.start_button.clicked.connect(self.start_chosen)
        self.layoutUR.addWidget(self.start_button, 1, 1)
        
        self.layoutbase.addLayout(self.layoutUR, 2, 1)
        
        
        
        
        # set start values
        
        self.choose_read_channel.setText('2')
        self.choose_look_channel.setText('1')
        self.display_labels.addItem('apoptosis')
        self.display_labels.addItem('mitosis')
        self.display_rates.addItems(self.class_rates)
        self.modelname_display.setText('model_final.pt')
        self.curr_confi_min.setValue(33)
        self.curr_confi_max.setValue(100)
        self.curr_radius.setValue(5)
        self.curr_timespan.setValue(7)
        self.curr_rating.setValue(0)
        self.img_size.setValue(100)
        self.display_date.setValue(int(self.curr_date))

        # final layout
        container = qwid.QWidget()
        container.setLayout(self.layoutbase) 
        self.setCentralWidget(container)


    def clean_mem(self, big_list):
        del big_list
        gc.collect()


    # select functions
    # czi work

    # def selection_changed(self, value):     # use to select anything
    #     self.selected_value = value
    #     return(self.selected_value)

    def select_base_function(self, chosen_func):
        self.sub_func_list.clear()
    
        if chosen_func == '':
            self.chosen_func()
            
        elif chosen_func == 'Single czi':
            self.browse_czi()
            self.set_channels()
            self.sub_func_list.addItems(read_funcs)

        elif chosen_func == 'Look at images':
            self.browse_czi()
            self.set_channels()
            self.sub_func_list.addItems(look_funcs)
            
        elif chosen_func == 'Full directory':
            self.browse_czi()
            self.set_channels()
            self.sub_func_list.addItem('Full directory')
            
            
    # select browse
    def browse_czi(self):
        self.czi_path, _ = qwid.QFileDialog.getOpenFileName(self, 'Select czi', str(data_path/'czi_data/'))
        if self.czi_path:   
            self.full_path = Path(self.czi_path)
            self.curr_czi = str(self.full_path.name)          # gives 'name.czi'
            self.database_display.setText(self.curr_czi[:-4] + '_' + self.display_date.text())        # cut .czi,  displays on right side
            self.filename_display.setText(self.curr_czi)        # displays on right side
            czi_here = asczi.CziFile(str(self.full_path))
            time_czi = czi_here.get_dims_shape()[0]['T'][1]
            self.time_length_display.setText(str(time_czi))
            # self.coord_list = db.coords_from_czi(self.curr_czi)
            # self.func_data_list.clicked.connect(self.compare_channels)
            # self.load_events()
            

    def load_imgs(self):
        # print('load_imgs')
        self.img_name_list = []
        img_list = db.points_for_list(self.curr_czi)
        try:
            for row in img_list:
                self.img_name_list.append(row[0])
            self.func_img_list.clear()
            self.func_tile_list.clear()
            self.func_point_list.clear()
            self.func_img_list.addItems(self.img_name_list)
            self.func_img_list.activated.disconnect(self.load_curr_img)
        except TypeError:
            pass
        self.func_img_list.activated.connect(self.load_curr_img)
        
        
        
    def load_curr_img(self):    
        print('loads curr img')
        self.curr_img = self.func_img_list.currentText()
        img_tuple = tuple([self.curr_czi, self.choose_read_channel.text(), self.curr_img])
        self.curr_img_id_read = db.get_img_id(img_tuple)
        id_in_czi = float(db.get_img_time(self.curr_img_id_read))
        # frame_time = float(db.czi_frametime(self.curr_czi))
        # self.curr_time = float(id_in_czi * frame_time)
        self.img_id_display.setText(str(self.curr_img_id_read))
        self.frame_display.setText(str(int(id_in_czi)))
        # self.time_display.setText(str(self.curr_time))
        # print('in load_curr_img')
        print(self.curr_img)
        

    def get_img_id_read(self):
        # self.curr_img = self.func_img_list.currentText()
        img_tuple = tuple([self.curr_czi, self.choose_read_channel.text(), self.curr_img])
        self.curr_img_id_read = db.get_img_id(img_tuple)
        # return(self.curr_img_id_read)

    def get_img_id_look(self):
        # self.curr_img = self.func_img_list.currentText()
        img_tuple = tuple([self.curr_czi, self.choose_look_channel.text(), self.curr_img])
        self.curr_img_id_look = db.get_img_id(img_tuple)
        
        
        
        
        
        
        
        
        
        
        
        
    def load_events(self):
        self.event_ids_list = []
        self.event_name_list = []
        event_ids, self.event_list = db.points_for_event(self.curr_czi)
        # to load for confi
        for l in self.event_list:
            if l[5] >= int(self.curr_confi_min.text()) and l[5] <= int(self.curr_confi_max.text()) and l[4] in self.class_labels and str(l[6]) in self.class_rates:
                self.event_name_list.append(str(l)[1:-1])
                self.event_ids_list.append(int(l[0]))
        self.func_event_list.clear()
        self.func_event_list.addItems(self.event_name_list)
        try:
            self.func_event_list.activated.disconnect(self.load_curr_event)
        except TypeError:
            pass
        self.func_event_list.activated.connect(self.load_curr_event)
        
        
    def load_curr_event(self):
        self.curr_event = self.func_event_list.currentText()
        point_text = self.func_event_list.currentText()
        # img_id = str(point_text.split(',')[3])
        self.curr_ind = int(point_text.split(',')[0])-1
        self.curr_ind_ind = self.event_name_list.index(self.curr_event)  # where in list is id
        # self.curr_ind_ind = self.curr_ind
        self.coord = [int(point_text.split(',')[1]), int(point_text.split(',')[2])]
        self.curr_point = self.coord
        frame_name = point_text.split(', ')[3]
        self.curr_img = 'frame_' + str(frame_name.zfill(4))
        self.timepoint = int(frame_name)
        # img_tuple = tuple([self.curr_czi, int(self.choose_read_channel.text()), self.curr_img])
        # print(img_tuple)
        self.get_img_id_read
        self.get_img_id_look
        # id_in_czi = float(db.get_img_time(self.curr_img_id_read))
        # frame_time = float(db.czi_frametime(self.curr_czi))
        # self.curr_time = float(id_in_czi * frame_time)      # from metadata
        # self.img_id_display.setText(str(self.curr_img_id_read))
        # self.frame_display.setText(str(int(id_in_czi)))
        # self.time_display.setText(str(self.curr_time))
     
        
        
        
        
        
        
        
        

    def load_tiles(self):
        self.get_img_id_read()
        self.img_id_display.setText(str(self.curr_img_id))
        self.tile_name_list = db.get_tiles_from_image(self.img_id)
        self.tile_name_list = list(dict.fromkeys(self.tile_name_list))
        self.func_tile_list.clear()
        self.func_tile_list.addItems(self.tile_name_list)
        try:
            self.func_img_list.activated.disconnect(self.load_curr_tile)
        except TypeError:
            pass
        self.func_tile_list.activated.connect(self.load_curr_tile)
        

    def load_curr_tile(self):    
        self.curr_tile = self.func_tile_list.currentText()
        self.get_tile_id()
        print(self.curr_tile)
        
    def get_tile_id(self):
        channel = db.get_img_channel(self.curr_img_id_read)
        self.curr_tile_id = db.get_tile_id(self.curr_tile, self.curr_img_id_read, channel)
        self.tile_id_display.setText(str(self.curr_tile_id))


    def load_coords(self):
        self.get_img_id_read()
        self.curr_rate = self.curr_rating.text()
        self.coord_list = db.points_good_img(self.curr_img_id_read, self.curr_rate)
        self.img_id_display.setText(str(self.curr_img_id_read))
        self.func_point_list.clear()
        for c in self.coord_list:
            point_here = str(c) + ' , ' + str(db.type_of_coord(c, self.curr_img_id_read))
            self.func_point_list.addItem(str(point_here), userData = c)
            self.func_point_list.activated.disconnect(self.load_curr_coords)
        # except TypeError:
        #     pass
        self.func_point_list.activated.connect(self.load_curr_coords)

    def load_curr_coords(self):    
        self.curr_point = self.func_point_list.currentData()
        print(self.curr_point)

    # def points_in_tile(self):
    #     img_id = self.curr_img_id_read
    #     points_here = db.points_by_img(img_id)
    #     for row in points_here:
    #         print(row)
    
    
    # def save_rating_csv(self, rating, point_id):
        
    #     ids = [ws_info.cell(row=i, column = 1).value for i in range(1, ws_info.max_row+1)]
    #     index_id = ids.index(point_id)
        
 
    def save_data(self):
        # database
        db.dump_db(db_name, self.database_display.text(), self.curr_confi_min.text(), self.curr_radius.value())
        # xlsx
        csv_name = str(data_path/('timeseries/timeseries_' + self.database_display.text() + '.xlsx'))# self.curr_czi[:-4] + '_' + self.display_date.text() + '.xlsx'))
        
        try:
            wb = openpyxl.load_workbook(csv_name)
            ws_info = wb['info']
            for c in db.return_czis_names():
                czi_name = c[0]
                points = db.get_csv_point_list(czi_name)    # list point_ids
                for p in points:
                    r = db.rating_of_point(p)
                    if r != 0:
                        ws_info.cell(row=p+1, column=8, value = int(r))
        
        except FileNotFoundError:
            print('No database with this name')
            return
        except TypeError:
            print('No database')
            return
        wb.save(csv_name)

        

    def load_data(self):
        self.sql_path, _ = qwid.QFileDialog.getOpenFileName(self, 'Select database', str(data_path/'databases/'))
        name_path = Path(self.sql_path)
        self.curr_sql = str(name_path.name)[:-4]
        self.database_display.setText(self.curr_sql[:-15])
        self.conn, self.cur = db.reload_db(self.curr_sql)
        

    def reset_data(self):
        if self.reset_check_1 == 0:
            self.reset_check_1 = 1
        elif self.reset_check_1 == 1:
            self.reset_check_1 = 0
        
        self.reset_checkbox_1.setText(str(self.reset_check_1))
        if self.reset_check_1 == 1 and self.reset_check_2 == 1:
            db.close_db(db_name, self.database_display.text(), self.curr_confi_min.text(), self.curr_radius.value())
            self.reset_check_1 = 0
            self.reset_check_2 = 0
            self.reset_checkbox_1.setText(str(self.reset_check_1))
            self.reset_checkbox_2.setText(str(self.reset_check_2))
        return
        
        
    def reset_data2(self):
        if self.reset_check_2 == 0:
            self.reset_check_2 = 1
        elif self.reset_check_2 == 1:
            self.reset_check_2 = 0
        
        self.reset_checkbox_2.setText(str(self.reset_check_2))
        if self.reset_check_1 == 1 and self.reset_check_2 == 1:
            db.close_db(db_name, self.database_display.text(), self.curr_confi_min.text(), self.curr_radius.value())
            self.reset_check_1 = 0
            self.reset_check_2 = 0
            self.reset_checkbox_1.setText(str(self.reset_check_1))
            self.reset_checkbox_2.setText(str(self.reset_check_2))
        return

    def key_press(self, event):
        sys.stdout.flush()
        
        if event.key == 'left':
            self.prev_timepoint()
        elif event.key == 'right':
            self.next_timepoint()
        elif event.key == 'up':
            self.prev_coord()   
        elif event.key == 'down':
            self.next_coord()    
        elif event.key == 'pageup':
            self.prev_framelist()
        elif event.key == 'pagedown':
            self.next_framelist()


    def prev_timepoint(self):
        self.timepoint -= 1
        if self.timepoint == -1:
            self.timepoint = len(self.img_list_read)-1
        
        self.show_timepoint(self.curr_point)

    def next_timepoint(self):        
        self.timepoint += 1
        if self.timepoint == len(self.img_list_read):    
            self.timepoint = 0
            
        self.show_timepoint(self.curr_point)
        
    def prev_coord(self):
        # self.curr_ind -= 1
        # if self.curr_ind == -1:
        #     self.curr_ind = len(self.event_ids_list)-1
        
        self.curr_ind_ind -= 1
        if self.curr_ind_ind == -1:
            self.curr_ind_ind = len(self.event_ids_list)-1
        
        self.curr_ind = self.event_ids_list[self.curr_ind_ind]-1

        point_text = self.event_list[self.curr_ind]
        self.curr_point = [int(point_text[1]), int(point_text[2])]
        
        self.curr_img_id_read = db.img_id_of_event(self.curr_point, self.curr_czi)
        
        self.point_id = db.get_point_id(self.curr_point, self.curr_img_id_read)
        self.point_type = db.type_of_coord(self.curr_point, self.curr_img_id_read)
        self.point_confi = db.confi_of_point(self.curr_point, self.curr_img_id_read)
        
        self.show_timepoint(self.curr_point)
        
    def next_coord(self):
        # self.curr_ind += 1
        # if self.curr_ind == len(self.event_ids_list):
        #     self.curr_ind = 0
        
        self.curr_ind_ind += 1
        if self.curr_ind_ind == len(self.event_ids_list):
            self.curr_ind_ind = 0

        self.curr_ind = self.event_ids_list[self.curr_ind_ind]-1
        
        point_text = self.event_list[self.curr_ind]
        self.curr_point = [int(point_text[1]), int(point_text[2])]
        
        self.curr_img_id_read = db.img_id_of_event(self.curr_point, self.curr_czi)

        self.point_id = db.get_point_id(self.curr_point, self.curr_img_id_read)
        self.point_type = db.type_of_coord(self.curr_point, self.curr_img_id_read)
        self.point_confi = db.confi_of_point(self.curr_point, self.curr_img_id_read)
        
        self.show_timepoint(self.curr_point)

    def prev_framelist(self):       
        self.curr_img_id_read -= 1
        
        self.coord_list = db.coords_from_image(self.curr_img_id_read)
        self.curr_ind = 0
        self.curr_point = self.coord_list[self.curr_ind]
        self.point_id = db.get_point_id(self.curr_point, self.curr_img_id_read)
        self.point_type = db.type_of_coord(self.curr_point, self.curr_img_id_read)
        self.point_confi = db.confi_of_point(self.curr_point, self.curr_img_id_read)
        self.timepoint = db.time_of_event(self.curr_point, self.curr_czi)
        
        self.show_timepoint(self.curr_point)
        
    def next_framelist(self):
        self.curr_img_id_read += 1
        
        self.coord_list = db.coords_from_image(self.curr_img_id_read)
        self.curr_ind = 0
        self.curr_point = self.coord_list[self.curr_ind]
        self.point_id = db.get_point_id(self.curr_point, self.curr_img_id_read)
        self.point_type = db.type_of_coord(self.curr_point, self.curr_img_id_read)
        self.point_confi = db.confi_of_point(self.curr_point, self.curr_img_id_read)
        self.timepoint = db.time_of_event(self.curr_point, self.curr_czi)
        
        self.show_timepoint(self.curr_point)
        
    def rate_point(self, rating): 
        db.set_point_rating(int(self.point_id), int(rating))
        

    def compare_channels(self):
        czi_read.display_channels(self.curr_czi, data_path)    
        
    def set_channels(self):
        self.curr_read_channel = None
        self.curr_look_channel = None
        self.curr_read_channel = self.choose_read_channel.text()
        self.curr_look_channel = self.choose_look_channel.text()
    
    def show_img(self):
        self.set_channels()
        # self.timepoint = db.get_img_time(self.curr_img_id_read)

        czi_here = asczi.CziFile(str(self.czi_path))
        czi_part, _ = czi_here.read_image()
        
        imgarr_all = czi_part[0, 0, :, (int(self.curr_read_channel)-1), 0, :, ]
        imgarr_rgb = rgb_split.rgb_split_solo(imgarr_all, self.timepoint)

        imgarr_rgb = imgarr_rgb.astype(np.float32)
        vmin, vmax = np.percentile(imgarr_rgb, [5, 95])    # no outliers
        imgarr_rgb_clipped = np.clip((imgarr_rgb - vmin) / (vmax - vmin), 0, 1)

        plt.figure(figsize=(25, 10))
        plt.title('channel ' + str(self.curr_read_channel) + ' , image ' + self.curr_img)
        plt.imshow(imgarr_rgb_clipped)
        
        return
    
    
    def prepare_point(self, coord, channel):
        self.set_channels()
        channel = int(channel)
        
        if channel == int(self.curr_read_channel):
        	imgarr = self.img_list_read[self.timepoint]
        elif channel == int(self.curr_look_channel):
        	imgarr = self.img_list_look[self.timepoint]

        vmin, vmax = np.percentile(imgarr, [5, 95])    # no outliers
        imgarr_clipped = np.clip((imgarr - vmin) / (vmax - vmin), 0, 1)

        add_width = int(int(self.img_size.text())/2)
        x_min = int(coord[0]) - add_width
        x_max = int(coord[0]) + add_width
        y_min = int(coord[1]) - add_width
        y_max = int(coord[1]) + add_width
        
        point_arr = imgarr_clipped[y_min:y_max , x_min:x_max]
        
        # point_type = db.type_of_coord(coord, self.curr_img_id_read)
        point_title = str('channel ' + str(channel) + ' , ' + str(coord) + ' , ' + self.point_type)
        
        return([point_title, point_arr])
    

    def show_timepoint(self, coord):
        
        self.plot_ol.clear()
        self.plot_or.clear()
        self.plot_ul.clear()
        self.plot_ur.clear()
        self.curr_timespan.value()
        
        times = []
        area_in_time_read = []
        area_in_time_look = []  
        
        self.set_channels()
        
        self.timepoint = int(self.timepoint)
        self.timediff = int(self.timediff)
        
        
        for t in range(self.timepoint-self.timediff, self.timepoint+self.timediff+1):
            times.append(t)
        for t in range(self.timepoint-self.timediff, self.timepoint+self.timediff+1):         # +1 to get 2 over t, python is weird
            try:
                area_in_t_read = read_areas.read_area(coord, self.curr_radius.value(), self.img_list_read[t])
                area_in_time_read.append(float(np.mean(list(area_in_t_read))))
                area_in_t_look = read_areas.read_area(coord, self.curr_radius.value(), self.img_list_look[t])
                area_in_time_look.append(float(np.mean(list(area_in_t_look))))
            except IndexError:
                break

        point_title_read, point_arr_read = self.prepare_point(coord, int(self.curr_read_channel))
        point_title_look, point_arr_look = self.prepare_point(coord, int(self.curr_look_channel))

        self.plot_ol.set_xlim(0, int(self.img_size.text()))
        self.plot_ol.set_ylim(0, int(self.img_size.text()))
        self.plot_ol.set_title(point_title_look)
        self.plot_ol.set_xlabel(str(self.x_min) + ' - ' + str(self.x_max))
        self.plot_ol.set_ylabel(str(self.y_min) + ' - ' + str(self.y_max))
        self.plot_ol.imshow(point_arr_look, cmap = 'gray')
        
        self.plot_or.set_xlim(0, int(self.img_size.text()))
        self.plot_or.set_ylim(0, int(self.img_size.text()))
        self.plot_or.set_title(point_title_read)
        self.plot_or.set_xlabel(str(self.x_min) + ' - ' + str(self.x_max))
        self.plot_or.set_ylabel(str(self.y_min) + ' - ' + str(self.y_max))
        self.plot_or.imshow(point_arr_read, cmap='gray')
        
        # here empty TextBox from before

        self.curr_rate = db.rating_of_coord(coord, self.curr_img_id_read)
        self.rate_val.set_val(self.curr_rate)
        
        plt.sca(self.plot_ul)
        read_areas.plot_timespan(self.timepoint, times, area_in_time_look, coord, int(self.curr_look_channel))
        
        plt.sca(self.plot_ur)
        read_areas.plot_timespan(self.timepoint, times, area_in_time_read, coord, int(self.curr_read_channel))
        
        self.title_obj.set_text(self.curr_czi + '\n frame ' + str(self.timepoint) + ' , ' + str(coord) + ' , point id ' + str(self.point_id) + '\n found in frame ' + str(db.time_of_point(self.point_id)) + '\n' + self.point_type + ' , ' + str(int(self.point_confi)) + '% confidence')
        
        self.plots.canvas.draw_idle()
        self.plots.canvas.flush_events()
        gc.collect()

    
    def plot_full_coord(self):
        self.set_channels()
        self.get_img_id_read()
        self.get_img_id_look()
        point_text = self.func_event_list.currentText()
        coord = [int(point_text.split(',')[1]), int(point_text.split(',')[2])]
        self.point_id = db.get_point_id(coord, self.curr_img_id_read)
        self.point_confi = db.confi_of_point(coord, self.curr_img_id_read)
        self.point_type = db.type_of_coord(coord, self.curr_img_id_read)
        self.timepoint = db.time_of_point(self.point_id)
        self.timediff = int(self.curr_timespan.value()/2)
        
        # from gui
        czi_here = asczi.CziFile(str(self.czi_path))
        czi_part, _ = czi_here.read_image()
        imgarr_all_read = czi_part[0, 0, :, int(self.curr_read_channel)-1, 0, :, :]
        imgarr_all_look = czi_part[0, 0, :, int(self.curr_look_channel)-1, 0, :, :]
        
        self.img_list_read = list(imgarr_all_read)
        self.img_list_look = list(imgarr_all_look)
        
        add_width = int(int(self.img_size.text())/2)
        self.x_min = int(coord[0]) - add_width
        self.x_max = int(coord[0]) + add_width
        self.y_min = int(coord[1]) - add_width
        self.y_max = int(coord[1]) + add_width
        
        fig = plt.figure(figsize=(25, 10))    	# plotting step by step after figure() works
        fig.canvas.mpl_connect('key_press_event', self.key_press)
        self.plots = fig
        self.title_obj = fig.suptitle(str(self.curr_czi) + '\n frame ' + str(self.timepoint) + ' , ' + str(coord) + ' , ' + str(self.point_type), fontsize=20)        
        
        self.plot_ol = fig.add_subplot(2, 2, 1)
        self.plot_or = fig.add_subplot(2, 2, 2)
        self.plot_ul = fig.add_subplot(2, 2, 3)
        self.plot_ur = fig.add_subplot(2, 2, 4)
        
        # Rating input

        rate_text = plt.axes((0.86, 0.65, 0.025, 0.05))
        rate_text.set_axis_off()    
        rate_text.text(0.2, 0.4, 'Rate : ', size = 'x-large')
        
        self.rate_box = plt.axes((0.9, 0.65, 0.025, 0.05))
        self.rate_val = TextBox(self.rate_box, '', textalignment='center', initial=db.rating_of_coord(coord, self.curr_img_id_read))
        self.rate_val.on_text_change(self.rate_point)

        rating_scale = plt.axes((0.925, 0.65, 0.025, 0.05))
        rating_scale.set_axis_off()
        rating_scale.text(0.2, 0.4, '/10', size = 'x-large')

        self.show_timepoint(coord)
        plt.show()
        
        
    def show_timeseries(self, coord, x_min, x_max, y_min, y_max):
        self.set_channels()
        timepoint = self.timepoint
        area_in_time_read = db.series_from_here(coord, self.curr_img_id_read)
        area_in_time_look = db.series_from_here(coord, self.curr_img_id_look)
        img_size = self.img_size.text()
        point_title_read, point_arr_read = self.prepare_point(coord, int(self.curr_read_channel))
        point_title_look, point_arr_look = self.prepare_point(coord, int(self.curr_look_channel))

        self.plot_ol.clear()
        self.plot_or.clear()
        self.plot_ul.clear()
        self.plot_ur.clear()
        
        self.plot_ol.set_xlim(0, int(img_size))
        self.plot_ol.set_ylim(0, int(img_size))
        self.plot_ol.set_title(point_title_look)
        self.plot_ol.set_xlabel(str(x_min) + ' - ' + str(x_max))
        self.plot_ol.set_ylabel(str(y_min) + ' - ' + str(y_max))
        self.plot_ol.imshow(point_arr_look, cmap='gray')
        
        self.plot_or.set_xlim(0, int(img_size))
        self.plot_or.set_ylim(0, int(img_size))
        self.plot_or.set_title(point_title_read)
        self.plot_or.set_xlabel(str(x_min) + ' - ' + str(x_max))
        self.plot_or.set_ylabel(str(y_min) + ' - ' + str(y_max))
        self.plot_or.imshow(point_arr_read, cmap='gray')
        
        plt.sca(self.plot_ul)
        read_areas.plot_series(timepoint, area_in_time_look, coord, int(self.curr_look_channel))
        
        plt.sca(self.plot_ur)
        read_areas.plot_series(timepoint, area_in_time_read, coord, int(self.curr_read_channel))
        
        self.title_obj.set_text(self.curr_czi + '\n frame ' + str(timepoint) + ' , ' + str(coord) + ' , point id ' + str(self.point_id) + '\n' + self.point_type + ' , ' + str(int(self.point_confi)) + '% confidence')
        
        self.plots.canvas.draw_idle()
        self.plots.canvas.flush_events()
        
    
    def prev_point_image(self, coord, x_min, x_max, y_min, y_max, len_czi):
        self.timepoint -= 1
        if self.timepoint == 0:
            self.timepoint = len_czi -4 
        self.show_timeseries(coord, x_min, x_max, y_min, y_max)


    def next_point_image(self, coord, x_min, x_max, y_min, y_max, len_czi):
        self.timepoint += 1
        if self.timepoint == len_czi -3:
            self.timepoint = 1
        self.show_timeseries(coord, x_min, x_max, y_min, y_max)


    def plot_full_series(self, coord):
        self.set_channels()
        self.get_img_id_read()
        self.get_img_id_look()
        img_id_read = self.curr_img_id_read
        img_id_look = self.curr_img_id_look
        self.timepoint = db.get_img_time(img_id_look)
        self.point_id = db.get_point_id(coord, img_id_read)
        self.point_confi = db.confi_of_point(coord, img_id_read)
        self.point_type = db.type_of_coord(coord, img_id_read)
        
        czi_here = asczi.CziFile(str(self.czi_path))
        len_czi = czi_here.get_dims_shape()[0]['T'][1]
        czi_part, _ = czi_here.read_image()
        imgarr_all_read = czi_part[0, 0, :, int(self.curr_read_channel)-1, 0, :, :]
        imgarr_all_look = czi_part[0, 0, :, int(self.curr_look_channel)-1, 0, :, :]
        
        self.img_list_read = list(imgarr_all_read)
        self.img_list_look = list(imgarr_all_look)
        
        add_width = int(int(self.img_size.text())/2)
        x_min = int(coord[0]) - add_width
        x_max = int(coord[0]) + add_width
        y_min = int(coord[1]) - add_width
        y_max = int(coord[1]) + add_width
        
        point_title_read, point_arr_read = self.prepare_point(coord, int(self.curr_read_channel))
        point_title_look, point_arr_look = self.prepare_point(coord, int(self.curr_look_channel))
        
        fig = plt.figure(figsize=(25, 10))    	# plotting step by step after figure() works
        self.plots = fig
        self.title_obj = fig.suptitle(self.curr_czi + '\n frame ' + str(self.timepoint) + ' , ' + str(coord) + ' , ' + self.point_type, fontsize=20)
       
        self.plot_ol  = fig.add_subplot(2, 2, 1)
        self.plot_or  = fig.add_subplot(2, 2, 2)
        self.plot_ul = fig.add_subplot(2, 2, 3)
        self.plot_ur = fig.add_subplot(2, 2, 4)
        
        # 2 buttons, left back, right next
        self.ax_prev = plt.axes((0.05, 0.5, 0.05, 0.075))
        self.butt_prev = Button(self.ax_prev, 'Previous')
        self.butt_prev.on_clicked(lambda event: self.prev_point_image(coord, x_min, x_max, y_min, y_max, len_czi))
        
        self.ax_next = plt.axes((0.9, 0.5, 0.05, 0.075))
        self.butt_next = Button(self.ax_next, 'Next')
        self.butt_next.on_clicked(lambda event: self.next_point_image(coord, x_min, x_max, y_min, y_max, len_czi))
        
        self.show_timeseries(coord, x_min, x_max, y_min, y_max)

    def browse_models(self):
        self.model_path, _ = qwid.QFileDialog.getOpenFileName(self, 'Select czi', str(data_path/'yolo_models/'))
        if self.model_path:
            self.full_path = Path(self.model_path)
            self.modelname = str(self.full_path.name)          # gives 'name.czi'
            self.modelname_display.setText(self.modelname)        # displays on right side
            self.load_labels()


    # def store_correct(self, correct_in):
    #     self.correct_here = correct_in

    # def input_correct(self):
    #     self.correct_now = int(self.curr_confi.text())
        

    # def store_radius(self, radius_in):
    #     self.radius_here = radius_in

    # def input_radius(self):
    #     self.radius_now = int(self.curr_radius.text())
        
    # def store_timespan(self, timespan_in):
    #     self.timespan_here = timespan_in

    # def input_timespan(self):
    #     self.timespan_now = int(self.curr_timespan.text())
    
    def load_labels(self):
        self.class_labels = []
        self.clear_labels()
        train_name = 'yolo_models/' + self.modelname_display.text()
        train_path = data_path/train_name
        model = YOLO(train_path)
        for i in range(len(model.names)):
            self.class_labels.append(model.names[i])
            self.display_labels.addItem(model.names[i])

    def append_label(self):
        self.class_labels.append(self.new_label.text())
        self.display_labels.addItem(self.new_label.text())
        self.new_label.clear()
        
    def clear_labels(self):
        self.class_labels.clear()
        self.display_labels.clear()
        
    
    def load_rates(self):
        self.class_rates = []
        self.clear_rates()
        train_name = 'yolo_models/' + self.modelname_display.text()
        train_path = data_path/train_name
        model = YOLO(train_path)
        for i in range(len(model.names)):
            self.class_labels.append(model.names[i])
            self.display_labels.addItem(model.names[i])
            
    def append_rate(self):
        self.class_rates.append(self.new_rate.text())
        self.display_rates.addItem(self.new_rate.text())
        self.new_rate.clear()
        
    def clear_rates(self):
        self.class_rates.clear()
        self.display_rates.clear()

    # full process

    # def full_czi_coord_gui(self):
    #     self.set_channels()
    #     czi_name = self.curr_czi
    #     read_channel = int(self.curr_read_channel)
    #     look_channel = int(self.curr_look_channel)
    #     confidence = self.curr_confi.text()
    #     modelname = self.modelname_display.text()
    #     train_name = 'yolo_models/' + modelname
    #     train_path = data_path/train_name
    #     model = YOLO(train_path)
    #     class_labels = self.class_labels
        
    #     self.areae = main.full_process_gui(data_path, czi_name, read_channel, look_channel, confidence, model, class_labels)


    # down left
    # print console
    
    def print_to_console(self, text, error=False):
        if error:
            self.console.setTextColor(qcore.Qt.red)
        else:
            self.console.setTextColor(qcore.Qt.green)
        self.console.moveCursor(qgui.QTextCursor.End)
        self.console.insertPlainText(text)




#%%

    def czi_read_gui(self):
        print('now reading\n', self.curr_czi)
        czi_read.czi_read(self.curr_czi, data_path)
        print('reading done')
        return
        
    def czi_save_gui(self):
        print('now reading\n', self.curr_czi)
        czi_path = data_path/'czi_data'/str(self.curr_czi)
        czi_here = asczi.CziFile(str(czi_path))
        db.new_czi(self.curr_czi, czi_here)
        czi_read.czisave_gui(self.curr_czi, data_path, self.choose_read_channel.text())
        print('reading done')
        return

    def rgb_split_gui(self):
        take_path = data_path/('small_data/pics_data/' + self.curr_czi + '/channel_' + self.choose_read_channel.text())
        save_path = data_path/('small_data/rgb_data/' + self.curr_czi + '/channel_' + self.choose_read_channel.text())
        save_path_czi = data_path/('small_data/rgb_data/' + self.curr_czi)

        while True:
            try:
                os.mkdir(save_path_czi)
            except FileExistsError: 
                break
        
        try:
            os.mkdir(save_path)
        except FileExistsError: 
            print(str(self.curr_czi + ' channel ' + self.choose_read_channel.text()) + ' is saved')
        
        rgb_split.rgbsplitsave(take_path, save_path)
        print('splitting done')
        return

    def pic_split_gui(self):
        take_path = data_path/('small_data/rgb_data/' + self.curr_czi + '/channel_' + self.choose_read_channel.text())              # takes everything, needs specific img/czi
        save_path = data_path/('small_data/split_data/' + self.curr_czi + '/channel_' + self.choose_read_channel.text())      # add mkdir
        save_path_czi = data_path/('small_data/split_data/' + self.curr_czi)

        while True:
            try:
                os.mkdir(save_path_czi)
            except FileExistsError: 
                break
        
        pic_split.split_directory_by_czi(take_path, save_path, self.choose_read_channel.text(), self.curr_czi)
        print('splitting done')
        return
    
    def czi_to_tiles_gui(self):
        self.czi_save_gui()
        self.rgb_split_gui()
        self.pic_split_gui()

    def czi_to_coords_gui(self):
        train_name = 'yolo_models/' + self.modelname_display.text()
        train_path = data_path/train_name
        model = YOLO(train_path)
        self.coords_of_czi, self.img_arr_list_read, self.img_id_list_read = main.czi_to_coords_gui(data_path, self.curr_czi, self.curr_read_channel, int(self.curr_confi_min.text()), int(self.curr_confi_max.text()), model, self.modelname_display.text())
        print('saved coords of', str(self.curr_czi))
        return
        
    def coords_to_timeseries_gui(self):
        db.drop_table('timeseries')
        self.timeseries_look = main.coords_to_timeseries_gui(data_path, self.curr_czi, self.curr_look_channel, self.curr_read_channel, self.curr_radius.value(), self.curr_timespan.value(), self.class_labels)
        self.save_data()
        print('saved timeseries of', self.curr_czi, 'with radius', str(self.curr_radius.value()))
        
        return
    
        
    def czi_to_series_gui(self):
        self.set_channels()
        # modelname = self.modelname_display.text()
        # train_name = 'yolo_models/' + modelname
        # train_path = data_path/train_name
        # model = YOLO(train_path)
        self.czi_to_coords_gui() 
        self.coords_to_timeseries_gui()
        
        # coords_czi_read = read_areas.timespan_czi(self.img_arr_list_read, self.img_id_list_read, self.curr_radius.value(), self.curr_timespan.value(), self.class_labels, self.curr_czi, int(self.curr_look_channel), int(self.curr_read_channel), self.display_date.text())
        # print('detected points : ', len(coords_czi_read))

        # main.czi_to_timeseries_gui(data_path, self.curr_czi, self.curr_read_channel, self.curr_look_channel, int(self.curr_confi_min.text()), int(self.curr_confi_max.text()), model, self.modelname_display.text(), self.class_labels, self.curr_radius.value(), self.curr_timespan.value())
        self.save_data()
        return        

    # def get_area_gui(self):
    #     self.set_channels()
    #     czi_name = self.curr_czi
    #     read_channel = int(self.curr_read_channel)
    #     look_channel = int(self.curr_look_channel)
    #     confi = int(self.curr_confi.text())
    #     modelname = self.modelname_display.text()
    #     train_name = 'yolo_models/' + modelname
    #     train_path = data_path/train_name
    #     model = YOLO(train_path)
    #     class_labels = self.class_labels
    #     radius = self.curr_radius
    #     timespan = self.curr_timespan
    #     func_here = self.display_labels
        
    #     main.czi_to_area_gui(data_path, czi_name, read_channel, look_channel, confi, model, class_labels, radius, timespan, func_here)
    #     return


    # read area 

    def timespan_area_gui(self):
        self.set_channels()
        # self.timepoint = db.get_img_time(self.get_img_id_read())
        # self.curr_ind = self.func_point_list.currentIndex()
        self.plot_full_coord()
        
        return
        
    def timespan_image_gui(self):
        self.set_channels()
        self.get_img_id_read()
        # self.timepoint = db.get_img_time(self.curr_img_id_read)

        coords_in_img = db.coords_from_image(self.curr_img_id_read)
        
        czi_here = asczi.CziFile(str(self.czi_path))
        czi_part, _ = czi_here.read_image()
        imgarr_all_read = czi_part[0, 0, :, int(self.curr_read_channel)-1, 0, :, :]
        imgarr_all_look = czi_part[0, 0, :, int(self.curr_look_channel)-1, 0, :, :]
        
        img_list_read = []
        img_list_look = []
        
        for img in imgarr_all_read:
            img_list_read.append(img)

        for img in imgarr_all_look:
            img_list_look.append(img)

        coords_img_look = read_areas.timespan_image(coords_in_img, self.timepoint, img_list_look, self.curr_radius.value(), self.curr_timespan.value(), self.class_labels, int(self.curr_look_channel), int(self.curr_read_channel), self.curr_czi, self.display_date.text())        
        print('detected points : ', len(coords_img_look))
        return
        
    def timespan_czi_gui(self):
        self.set_channels()
        
        czi_here = asczi.CziFile(str(self.czi_path))
        czi_part, _ = czi_here.read_image()
        imgarr_all_read = czi_part[0, 0, :, int(self.curr_read_channel)-1, 0, :, :]
        # imgarr_all_look = czi_part[0, 0, :, int(self.curr_look_channel)-1, 0, :, :]
        
        img_list_read = []
        # img_list_look = []
        
        for img in imgarr_all_read:
            img_list_read.append(img)

        # for img in imgarr_all_look:
        #     img_list_look.append(img)
        
        self.img_id_list_read = db.img_ids_by_channel(self.curr_czi, int(self.curr_read_channel))
        
        coords_czi_read = read_areas.timespan_czi(self.img_arr_list_read, self.img_id_list_read, self.curr_radius.value(), self.curr_timespan.value(), self.class_labels, self.curr_czi, int(self.curr_look_channel), int(self.curr_read_channel), self.display_date.text())
        print('detected points : ', len(coords_czi_read))
        return


    def fulltime_area_gui(self):
        self.set_channels()
        self.get_img_id_look()

        self.curr_series = db.series_from_here(self.curr_point, self.curr_img_id_look)
        return


    def fulltime_img_gui(self):
        self.curr_series = db.series_from_img(self.curr_img_id_look)
        return

    def fulltime_czi_gui(self):
        self.curr_series = db.series_from_czi(self.curr_czi)
        return


    def full_func_gui(self):
        self.set_channels()
        train_name = 'yolo_models/' + self.modelname_display.text()
        train_path = data_path/train_name
        model = YOLO(train_path)
        # a for with all names
        # czi_name_path = data_path/'czi_data/'
        # czi_names = os.listdir(czi_name_path)
        # for name in czi_names:
            # self.curr_czi = name
            # self.czi_save_gui()
            # self.rgb_split_gui()
            # self.pic_split_gui()
 
        main.mult_czi_to_timeseries_gui(data_path, self.curr_czi, int(self.curr_read_channel), int(self.curr_look_channel), int(self.curr_confi_min.text()), model, self.modelname_display.text(), self.class_labels, self.curr_radius.value(), self.curr_timespan.value())
        self.save_data()        
        return

    def plot_series_gui(self):
        self.set_channels()
        coord = self.curr_point
        self.timepoint = db.get_img_time(self.get_img_id_read())
        # self.curr_ind = self.func_point_list.currentIndex()
        self.plot_full_series(coord)
        return



    def start_chosen(self):
        self.set_channels()
        chosen_func = self.sub_func_list.currentText()
        if chosen_func == 'czi to timeseries':
            self.czi_to_series_gui()
        
        elif chosen_func == 'czi to coords':
            self.czi_to_coords_gui()
            
        elif chosen_func == 'coords to timeseries':
            self.coords_to_timeseries_gui()
            
        elif chosen_func == 'czi to tiles':
            self.czi_to_tiles_gui()   
            
        elif chosen_func == 'read_czi':
            self.czi_read_gui()
            
        elif chosen_func == 'save_czi':
            self.czi_save_gui()
        
        elif chosen_func == 'rgb_split':
            print('now rgb-splitting\n', self.curr_czi)
            self.rgb_split_gui()
                
        elif chosen_func == 'pic_split':
            print('now pic-splitting\n', self.curr_czi)
            self.pic_split_gui()

        elif chosen_func == 'areas of czi':
            self.timespan_czi_gui()
            
        elif chosen_func == 'areas of image':
            self.timespan_image_gui()
        
        elif chosen_func == 'single area':
            self.timespan_area_gui()

        elif chosen_func == 'timeseries czi':
            self.fulltime_czi_gui()
            
        elif chosen_func == 'timeseries images':
            self.fulltime_img_gui()
            
        elif chosen_func == 'timeseries point':
            self.fulltime_area_gui()
            self.plot_series_gui()

        elif chosen_func == 'Full directory':
            self.full_func_gui()
        


app = qwid.QApplication(sys.argv)

window = MainWindow(base)

window.show()
app.exec()



