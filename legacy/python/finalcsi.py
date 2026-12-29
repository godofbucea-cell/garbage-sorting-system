# -*- coding: utf-8 -*-


import sys
import cv2
from PyQt5 import QtGui, QtCore
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel
from yolov5api import detect
import serial
import time
import ui  # 导入你生成的UI文件

ser = serial.Serial('/dev/ttyUSB0', 115200)

# yolov5模型加载
detect.setup('chusai100.pt', 'data/detect(1).yaml', 0.2, 0.6)

# 最大垃圾计数
MAX_TRASH_COUNT = 30
frame_count = 0  # 视频帧数
trash_order = 0  # 垃圾顺序
num_khs, num_qt, num_cy, num_yh = 0, 0, 0, 0
full_khs, full_qt, full_cy, full_yh = "未满", "未满", "未满", "未满"

i = 0  # 相同识别次数
index = 0  # 当前识别的垃圾种类对应编号
ex_index = 0  # 前一次识别的垃圾种类对应编号

print("开始")

class test_ui(QMainWindow, ui.Ui_TrashMaster):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        self.cap_cam = None  # 摄像头对象初始化为 None
        
     # GStreamer 管道函数（可根据需要调整）
    def gstreamer_pipeline(sensor_id=0, capture_width=1280, capture_height=720, display_width=1280, display_height=720, framerate=30, flip_method=0):
        return (
            "nvarguscamerasrc sensor-id={0} ! "
            "video/x-raw(memory:NVMM), width=(int){1}, height=(int){2}, format=(string)NV12, framerate=(fraction){3}/1 ! "
            "nvvidconv flip-method={4} ! "
            "video/x-raw, width=(int){5}, height=(int){6}, format=(string)BGRx ! "
            "videoconvert ! video/x-raw, format=(string)BGR ! appsink".format(
                sensor_id, capture_width, capture_height, framerate, flip_method, display_width, display_height
            )
        )

        # 初始化摄像头
        self.cap_cam = cv2.VideoCapture(gstreamer_pipeline(), cv2.CAP_GSTREAMER)

        # 视频路径（如果需要使用视频流，可以选择替换）
        video = 'LJ-12.mp4'
        self.cap_vio = cv2.VideoCapture(video)

        self.timer_cam = QtCore.QTimer()
        self.timer_vio = QtCore.QTimer()
        self.timer_det = QtCore.QTimer()
        self.timer_full = QtCore.QTimer()

        self.timer_cam.start(5)
        self.timer_vio.start(10)
        self.timer_det.start(50)
        self.timer_full.start(100)

        # 连接槽函数
        self.timer_cam.timeout.connect(self.show_video)
        self.timer_vio.timeout.connect(self.video)
        self.timer_det.timeout.connect(self.detection)
        self.timer_full.timeout.connect(self.full_detect)

        self.img = []

    def __del__(self):
        try:
            if hasattr(self, 'timer_cam') and self.timer_cam:
                self.timer_cam.stop()
                self.timer_cam.deleteLater()

            if hasattr(self, 'timer_vio') and self.timer_vio:
                self.timer_vio.stop()
                self.timer_vio.deleteLater()

            if hasattr(self, 'timer_det') and self.timer_det:
                self.timer_det.stop()
                self.timer_det.deleteLater()

            if hasattr(self, 'timer_full') and self.timer_full:
                self.timer_full.stop()
                self.timer_full.deleteLater()

            if self.cap_cam:
                self.cap_cam.release()
            if self.cap_vio:
                self.cap_vio.release()
            self.label.clear()
        except Exception as e:
            print("Error during cleanup: {}".format(e))


    def show_video(self):
        ret, self.img = self.cap_cam.read()
        if not ret:
            print("无法读取摄像头帧")
            return
        self.show_cv_img(self.img)


    def show_cv_img(self, img):
        if img is None:
            print("空图像")
            return
        shrink = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        QtImg = QtGui.QImage(shrink.data, shrink.shape[1], shrink.shape[0], shrink.shape[1] * 3, QtGui.QImage.Format_RGB888)
        jpg_out = QtGui.QPixmap(QtImg).scaled(self.Camera.width(), self.Camera.height())
        self.Camera.setPixmap(jpg_out)


    def video(self):
        global frame_count
        frame_count += 1
        flag, image = self.cap_vio.read()
        show = cv2.resize(image, (720, 540))
        show = cv2.cvtColor(show, cv2.COLOR_BGR2RGB)
        showImage = QtGui.QImage(show.data, show.shape[1], show.shape[0], QtGui.QImage.Format_RGB888)
        self.Video.setPixmap(QtGui.QPixmap.fromImage(showImage))

        # 循环播放视频
        if frame_count == self.cap_vio.get(cv2.CAP_PROP_FRAME_COUNT):
            frame_count = 0
            self.cap_vio.set(cv2.CAP_PROP_POS_FRAMES, 0)

    def full_detect(self):
        if ser.inWaiting() > 0:
            global full_qt, full_khs, full_cy, full_yh
            received_char = ser.read(1)
            print(received_char)
            if received_char == b'a':
                full_qt = "满载"
            elif received_char == b'b':
                full_khs = "满载"
            elif received_char == b'c':
                full_cy = "满载"
            elif received_char == b'd':
                full_yh = "满载"
            self.yh3.setText(full_yh)
            self.khs3.setText(full_khs)
            self.qt3.setText(full_qt)
            self.cy3.setText(full_cy)

    def detection(self):
        global ex_index, index, i
        ret, frame = self.cap_cam.read()

        if ret:
            label = detect.CVframeReturnLabel(frame)

        if label is not None:
            label_name = label["name"]
            HarmfulWaste = ["batteryFive", "batteryTwo", "batteryOne", "pill"]
            RecyclableWaste = ["plasticBottle", "can"]
            KitchenWaste = ["carrot", "potato"]
            OtherWaste = ["tile", "brick"]

            if label_name in HarmfulWaste:
                index = 1
            elif label_name in RecyclableWaste:
                index = 2
            elif label_name in KitchenWaste:
                index = 3
            elif label_name in OtherWaste:
                index = 4
            else:
                index = 0

            if ex_index == index:
                i += 1
                if i == 5:
                    if index == 0:
                        print("请投放垃圾")
                    # 对应垃圾的处理代码...
                    i = 0
            else:
                i = 0

            ex_index = index
        else:
            print(" ")

    def num_print(self):
        global num_khs, num_qt, num_cy, num_yh
        self.khs2.setText(str(num_khs))
        self.qt2.setText(str(num_qt))
        self.cy2.setText(str(num_cy))
        self.yh2.setText(str(num_yh))

#***************ui界面垃圾计数与表格显示顺序的实现*****************************************************

    #每回收一个垃圾要更新一次垃圾总数统计
    def khs(self):
        global num_khs,trash_order   #在一个函数内部对全局变量赋值更新，num_khs——可回收垃圾数量

        if trash_order >= MAX_TRASH_COUNT:
            # 如果已经达到上限，可以选择弹出提示信息，不再添加
            self.show_max_reach_message()
            return
        #对序号那列进行操作
        item = self.Message.item(trash_order, 0) #表格的（n，0）位置，即序号那列
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled) #item是可交互的
        item.setText(str(trash_order+1))  #序号为n+1（0为第一行）

        #对种类那列进行操作
        item = self.Message.item(trash_order, 1)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('可回收垃圾')

        #对数量那列进行操作
        item = self.Message.item(trash_order, 2)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText(str(1))  #数量

        #对结果那列进行操作
        item = self.Message.item(trash_order, 3)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('正确投放!')
        
        trash_order += 1
        num_khs += 1
        self.num_print()    #更新一下总数统计
    def qt(self):
        global num_qt,trash_order

        if trash_order >= MAX_TRASH_COUNT:
            # 如果已经达到上限，可以选择弹出提示信息，不再添加
            self.show_max_reach_message()
            return

        item = self.Message.item(trash_order, 0)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled) 
        item.setText(str(trash_order+1))

        item = self.Message.item(trash_order, 1)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('其他垃圾')

        item = self.Message.item(trash_order, 2)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText(str(1))

        item = self.Message.item(trash_order, 3)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('正确投放!')

        trash_order += 1
        num_qt += 1
        self.num_print()
    def cy(self):
        global num_cy,trash_order

        if trash_order >= MAX_TRASH_COUNT:
            # 如果已经达到上限，可以选择弹出提示信息，不再添加
            self.show_max_reach_message()
            return

        item = self.Message.item(trash_order, 0)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled) 
        item.setText(str(trash_order+1))

        item = self.Message.item(trash_order, 1)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('厨余垃圾')

        item = self.Message.item(trash_order, 2)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText(str(1))

        item = self.Message.item(trash_order, 3)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('正确投放!')

        trash_order += 1
        num_cy += 1
        self.num_print()
    def yh(self):
        global num_yh,trash_order

        if trash_order >= MAX_TRASH_COUNT:
            # 如果已经达到上限，可以选择弹出提示信息，不再添加
            self.show_max_reach_message()
            return

        item = self.Message.item(trash_order, 0)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled) 
        item.setText(str(trash_order+1))

        item = self.Message.item(trash_order, 1)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('有害垃圾')

        item = self.Message.item(trash_order, 2)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText(str(1))

        item = self.Message.item(trash_order, 3)
        item.setTextAlignment(Qt.AlignCenter)
        item.setFlags(Qt.ItemIsEnabled)
        item.setText('正确投放!')

        trash_order += 1
        num_yh += 1
        self.num_print()

    def show_max_reach_message(self):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Information)
        msg.setText("垃圾数量已达到上限，无法继续添加。")
        msg.setWindowTitle("提示")
        msg.exec_()

#*********************************************
if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = test_ui()
    win.show()
    sys.exit(app.exec_())
