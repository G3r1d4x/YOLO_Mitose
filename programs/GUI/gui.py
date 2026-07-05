# https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
import PyQt5.QtCore as qcore
import PyQt5.QtWidgets as qwid
import PyQt5.QtGui as qgui
import PIL as pil
import sys
from pathlib import Path

path = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(path))
programs = path/'programs/'
data_path = path/'data/'

import programs.databases.database as db
import programs.read_czi.czi_read as czi_read

#%% test for choosing czi

base = ['Base', 'Read a czi', 'Look at images']

read_funcs = ['', 'czi to coords', 'read_czi', 'rgb_split', 'pic_split', 'yolo', 'coords'] 

look_funcs = ['', 'areas of czi', 'areas of image', 'single area']

class MainWindow(qwid.QMainWindow):     # to start window and use functions on self
    def __init__(self, choosings):     # start
        super().__init__()
        
        # self.butt_check = False
        self.current_func = None
        self.current_czi = None
        self.curr_channel = None
        self.radius_now = None
        self.time_now = None
        self.timespan_now = None
        

        self.setWindowTitle("CZI Reader")       # self == qwid.QMainWindow
        # self.setFixedSize(qcore.QSize(1200,900))
        self.showMaximized()

        self.layoutbase = qwid.QGridLayout()     # 2 x 2
        self.layoutOL = qwid.QGridLayout()       # up left, choosing functions
        self.layoutOM = qwid.QGridLayout()       # up mid, show input variables
        self.layoutOR = qwid.QGridLayout()       # up right, show ilog
        self.layoutUL = qwid.QHBoxLayout()       # down left, show image
        self.layoutUR = qwid.QHBoxLayout()       # down right, show image

        
        # up left

        main_text_OL = qwid.QLabel('Choose the functions')
        self.layoutOL.addWidget(main_text_OL, 0, 0)
        
        self.func_list = qwid.QComboBox()       # read or look
        self.sub_func_list = qwid.QComboBox()   # depend on first
        # self.func_data_list = qwid.QComboBox()   # display data the function can be used on
        self.func_data_list = qwid.QPushButton('Browse czis')      # open czi directory
        self.func_img_list = qwid.QComboBox()
        self.func_tile_list = qwid.QComboBox()
        self.func_point_list = qwid.QComboBox()
        self.choose_channel = qwid.QLineEdit()
        
        self.func_list.addItems(base)      # objects to choose from        
        self.func_list.currentTextChanged.connect(self.select_base_function)     # type: PyQt5.QtCore.QMetaObject.Connection
        
        
        # if czi
        self.sub_func_list.currentTextChanged.connect(self.select_czi_function)     # type: PyQt5.QtCore.QMetaObject.Connection
        
        self.func_data_list.clicked.connect(self.browse_czi)
        
        # elif look
        self.sub_func_list.currentTextChanged.connect(self.select_look_function)
        
        # self.func_data_list.currentTextChanged.connect(self.channel_choice)
        # self.sub_func_list.currentTextChanged.connect(self.select_czi_function)
        
        
        func_text = qwid.QLabel('Main part :')
        self.layoutOL.addWidget(func_text, 1, 0)
        self.layoutOL.addWidget(self.func_list, 1, 1)
        
        sub_text = qwid.QLabel('Sub-Function :')
        self.layoutOL.addWidget(sub_text, 2, 0)
        self.layoutOL.addWidget(self.sub_func_list, 2, 1)
        
        data_text = qwid.QLabel('CZI :')
        self.layoutOL.addWidget(data_text, 3, 0)
        self.layoutOL.addWidget(self.func_data_list, 3, 1)
        
        channel_text = qwid.QLabel('Channel :')
        self.layoutOL.addWidget(channel_text, 4, 0)
        self.layoutOL.addWidget(self.choose_channel, 4, 1)
        
        img_text = qwid.QLabel('Image :')
        self.layoutOL.addWidget(img_text, 5, 0)
        self.layoutOL.addWidget(self.func_img_list, 5, 1)
        
        tile_text = qwid.QLabel('Tile :')
        self.layoutOL.addWidget(tile_text, 6, 0)
        self.layoutOL.addWidget(self.func_tile_list, 6, 1)
        
        point_text = qwid.QLabel('Coordinates :')
        self.layoutOL.addWidget(point_text, 7, 0)
        self.layoutOL.addWidget(self.func_point_list, 7, 1)
        
        self.layoutbase.addLayout(self.layoutOL, 0, 0)
        
        
        
        
        # up mid, variables
        
        main_text_OM = qwid.QLabel('Value input')
        self.layoutOM.addWidget(main_text_OM, 0, 0)
        
        self.name_input = qwid.QLineEdit()
        self.curr_radius = qwid.QLineEdit()
        self.curr_time = qwid.QLineEdit()
        self.curr_timespan = qwid.QLineEdit()
        


        # input        
        
        czi_name = qwid.QLabel('New CZI :')
        self.layoutOM.addWidget(czi_name, 1, 0)
        self.layoutOM.addWidget(self.name_input, 1, 1)        
        
        radius_input = qwid.QLabel('Radius in px :')
        self.layoutOM.addWidget(radius_input, 2, 0)
        self.layoutOM.addWidget(self.curr_radius, 2, 1)
        
        time_input = qwid.QLabel('Time :')
        self.layoutOM.addWidget(time_input, 3, 0)
        self.layoutOM.addWidget(self.curr_time, 3, 1)
        
        timespan_input = qwid.QLabel('Timespan :')
        self.layoutOM.addWidget(timespan_input, 4, 0)
        self.layoutOM.addWidget(self.curr_timespan, 4, 1)
        
        
        # show_radius = qwid.QLabel(f'Radius : ' + str(self.radius_now))
        # self.curr_radius.currentTextChanged.connect(self.store_radius)     # type: PyQt5.QtCore.QMetaObject.Connection
        # self.layoutOR.addWidget(show_radius, 5, 1)



        self.layoutbase.addLayout(self.layoutOM, 0, 1)

        




        # up right, log

        main_text_OR = qwid.QLabel('Work Log')
        self.layoutOR.addWidget(main_text_OR, 0, 0)



        self.layoutbase.addLayout(self.layoutOR, 0, 2)






        # down left


        self.imageUL = qwid.QLabel()
        
        self.pixmap = qgui.QPixmap('catpic.png')        # works but needs function
        # self.show_img(PIL.img)
        self.imageUL.setPixmap(self.pixmap)

        self.layoutUL.addWidget(self.imageUL)
        self.layoutbase.addLayout(self.layoutUL, 1, 0)


        # down right

        text = qwid.QLabel('image placeholder')
        self.layoutUR.addWidget(text)
        
        self.layoutbase.addLayout(self.layoutUR, 1, 1)


        container = qwid.QWidget()
        container.setLayout(self.layoutbase) 
        self.setCentralWidget(container)



    # select functions
    # czi work

    def selection_changed(self, value):     # use to select anything
        self.selected_value = value         # type = str
        # print(self.selected_value)
        return(self.selected_value)

    def select_base_function(self, chosen_func):        # in init choose from list
        self.sub_func_list.clear()
    
        if chosen_func == 'Base':
            self.chosen_func()              # return to start, no choosing below
            
        elif chosen_func == 'Read a czi':
            self.sub_func_list.addItems(read_funcs)                 # needs argument
            
        elif chosen_func == 'Look at images':
            self.sub_func_list.addItems(look_funcs)


    def select_data(self, chosen_data):
        import programs.databases.database as db    # for use in main
        self.func_data_list.clear()

        if chosen_data in (1, 2):
            self.select_czi()
            # self.browse_czi(self)
        elif chosen_data in (3, 4):
            self.select_czi()
            self.select_img()
        elif chosen_data in (5, 6):
            self.select_czi()
            self.select_img()
            self.select_tile()
        elif chosen_data in (7):
            self.select_czi()
            self.select_img()
            self.select_tile()
            self.select_coords()

    def select_czi(self):
        self.data_name_list = []
        data_list = db.look_czis_list()
        for row in data_list:
            self.data_name_list.append(row[1])
        self.func_data_list.clear()
        self.func_data_list.addItem('')
        self.func_data_list.addItems(self.data_name_list) 
        
        self.func_data_list.currentTextChanged.connect(self.store_czi_name)
        self.func_data_list.currentTextChanged.connect(self.compare_channels)
        return(self.data_name_list)
    
        
    def select_img(self):
        self.data_name_list = []
        self.img_name_list = []
        data_list = db.look_czis_list()
        img_list = db.look_imgs_list()
        for row in data_list:
            self.data_name_list.append(row[1])
        for row in img_list:
            self.img_name_list.append(row[1])
        self.func_img_list.clear()
        self.func_img_list.addItem('')
        self.func_img_list.addItems(self.img_name_list)
        return(self.data_name_list, self.img_name_list)

    def select_tile(self):
        self.data_name_list = []
        self.img_name_list = []
        self.tile_name_list = []
        data_list = db.look_czis_list()
        img_list = db.look_imgs_list()
        tile_list = db.look_tiles_list()
        for row in data_list:
            self.data_name_list.append(row[1])
        for row in img_list:
            self.img_name_list.append(row[1])
        for row in tile_list:
            self.tile_name_list.append(row[1])
        self.func_tile_list.clear()
        self.func_tile_list.addItem('')
        self.func_tile_list.addItems(self.tile_name_list)
        return(self.data_name_list, self.img_name_list, self.tile_name_list)

    def select_coords(self):
        self.data_name_list = []
        self.img_name_list = []
        self.tile_name_list = []
        self.coords_list = []
        data_list = db.look_czis_list()
        img_list = db.look_imgs_list()
        tile_list = db.look_tiles_list()
        point_list = db.look_points_list()
        for row in data_list:
            self.data_name_list.append(row[1])
        for row in img_list:
            self.img_name_list.append(row[1])
        for row in tile_list:
            self.tile_name_list.append(row[1])
        for row in point_list:
            self.coords_list.append(row[1])
        self.func_point_list.clear()
        self.func_point_list.addItem('')
        self.func_point_list.addItems(self.coords_list)
        return(self.data_name_list, self.img_name_list, self.tile_name_list, self.coords_list)


    def store_czi_name(self, czi_name):
        self.current_czi = czi_name         # to use globally

    def compare_channels(self, czi_name):
        path_czi = data_path/'czi_data/'
        czi_read.display_channels(self.current_czi, path_czi)

    def channel_choice(self):
        self.curr_channel = None
        self.compare_channels(self.current_czi)
        self.curr_channel = self.choose_channel.text()   # input



    # select browse
    def browse_czi(self):
        czi_path, _ = qwid.QFileDialog.getOpenFileName(self, 'Select czi', str(data_path/'czi_data/'))
        if czi_path:
            path = Path(czi_path)
            self.filename_edit.setText(str(path))
        return(self.filename_edit)











    # czi funcs


    def select_czi_function(self, chosen_czi_func):
        if chosen_czi_func == 'czi to coords':
            self.select_data(1)
            
        elif chosen_czi_func == 'read_czi':
            self.select_data(2)
        
        elif chosen_czi_func == 'rgb_split':
            self.select_data(3)
        
        elif chosen_czi_func == 'pic_split':
            self.select_data(4)
        
        elif chosen_czi_func == 'yolo':
            self.select_data(5)
        
        elif chosen_czi_func == 'coords':
            self.select_data(6)
         


        



    # look funcs
    

    def select_look_function(self, chosen_look_func):
        if chosen_look_func == 'areas of czi':
            self.select_data(1)         # only czi
            
        elif chosen_look_func == 'areas of image':
            self.select_data(3)         # czi amd img
        
        elif chosen_look_func == 'single area':
            self.select_data(7)         # needs new coords
        

    def store_radius(self, radius_in):
        self.radius_here = radius_in

    def input_radius(self):
        self.radius_now = None
        self.radius_now = int(self.curr_radius.text())


    def store_time(self, time_in):
        self.time_here = time_in

    def input_time(self):
        self.time_now = None
        self.time_now = int(self.curr_time.text())
        
    def store_timespan(self, timespan_in):
        self.timespan_here = timespan_in

    def input_timespan(self):
        self.timespan_now = None
        self.timespan_now = int(self.curr_timespan.text())














    # show images
    
    def show_img(self, img_pil):
        img = pil.ImageQt(img_pil)
        pixmap = qgui.QPixmap.fromImage(img)
        self.image_label.setPixmap(pixmap)
    

























































    def chosen_func(self):
        # print('has been chosen')
        func_outside()
        

def func_outside():
    print('this is from outside')
    

app = qwid.QApplication(sys.argv)

window = MainWindow(base)

# need this order
window.show()
app.exec()



