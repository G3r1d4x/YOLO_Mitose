# https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
import PyQt5.QtCore as qcore
import PyQt5.QtWidgets as qwid
import sys



#%% test for choosing czi

funcs = ['read czi', 'rgb_split', 'pic_split', 'yolo', 'coords'] 

class MainWindow(qwid.QMainWindow):     # to start window and use functions on self
    def __init__(self, czis_in):     # start
        super().__init__()
        
        # self.butt_check = False
        self.current_func = None

        self.setWindowTitle("CZI Reader")       # self == qwid.QMainWindow
        self.setFixedSize(qcore.QSize(600,400))

        layout = qwid.QVBoxLayout()

        choose_func = qwid.QLabel('Choose the function')
        layout.addWidget(choose_func)
        
        
        self.func_list = qwid.QComboBox()
        self.func_list.addItems(funcs)
        self.func_list.currentTextChanged.connect(self.select_function)     # type: PyQt5.QtCore.QMetaObject.Connection
        layout.addWidget(self.func_list)
        
        # czis_in.append(self.czi_here)     # only appends the app-name, not selected_value
        
        
        czi_new = qwid.QLineEdit()
        layout.addWidget(czi_new)
        # czi_list.append(czi_new)          # needs own def 


        container = qwid.QWidget()
        container.setLayout(layout) 

        # print(self.selected_value)


        self.setCentralWidget(container)


    def selection_changed(self, value):     # use to select anything
        self.selected_value = value         # type = str
        # print(self.selected_value)
        return(self.selected_value)

    def select_function(self, func):        # in init choose from list
        self.current_func = func
        if self.current_func == 'yolo':
            self.chosen_func()

    def chosen_func(self):
        print('has been chosen')

    # def output_select(self):
    #     print("Current value:", self.selected_value)



app = qwid.QApplication(sys.argv)

window = MainWindow(funcs)
# window.MainWindow-function()
window.show()

app.exec()









