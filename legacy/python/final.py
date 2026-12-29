import sys
import cv2
from PyQt5 import QtGui, QtCore
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from yolov5api import detect
import serial
import time
import ui  # 导入你生成的UI文件

ser = serial.Serial('/dev/ttyUSB0', 115200)

#yolov5模型加载
detect.setup('chusai100.pt','data/detect(1).yaml',0.2,0.6)
# detect.setup('best.pt','data1.yaml',0.2,0.6)

MAX_TRASH_COUNT = 30
#视频帧数
frame_count=0

#垃圾顺序
trash_order=0

#垃圾计数
num_khs=0
num_qt=0
num_cy=0
num_yh=0

#满载情况
full_khs="未满"
full_qt ="未满"
full_cy ="未满"
full_yh ="未满"

i=0         #相同识别次数
index=0     #当前识别的垃圾种类对应编号
ex_index=0  #前一次识别的垃圾种类对应编号

print("开始")

class test_ui(QMainWindow, ui.Ui_TrashMaster):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        #摄像头内容及视频播放
        self.cap_cam = 0                          #创建摄像头对象
        self.cap_cam = cv2.VideoCapture(0)      #开启摄像头
        video = 'LJ-12.mp4'                         #视频路径
        self.cap_vio = cv2.VideoCapture(video)  #创建视频对象

        self.timer_cam = QtCore.QTimer()        #创建摄像头定时器
        self.timer_vio = QtCore.QTimer()        #创建视频定时器
        self.timer_det = QtCore.QTimer()        #创建识别定时器
        self.timer_full= QtCore.QTimer()        #创建满载定时器

        self.timer_cam.start(5)                 #启动摄像头定时器，每20毫秒中断一次
        self.timer_vio.start(10)                #启动视频定时器，每20毫秒中断一次
        self.timer_det.start(50)                #启动检测定时器，每50毫秒中断一次
        self.timer_full.start(100)               #启动满载定时器，每10毫秒中断一次

        #连接中断函数
        self.timer_cam.timeout.connect(self.show_viedo)
        self.timer_vio.timeout.connect(self.video)
        self.timer_det.timeout.connect(self.detection)
        self.timer_full.timeout.connect(self.full_detect)
        
        #列表，存放每一帧图像
        self.img = []

    # def __del__(self):
    #     self.timer_cam.stop()
    #     self.timer_vio.stop()
    #     self.cap_cam.release()      #释放内存
    #     self.label.clear()          #清除label上的画面

    def __del__(self):
        try:
            if hasattr(self, 'timer_cam') and self.timer_cam:
                self.timer_cam.stop()
                self.timer_cam.deleteLater()  # 删除定时器对象

            if hasattr(self, 'timer_vio') and self.timer_vio:
                self.timer_vio.stop()
                self.timer_vio.deleteLater()

            if hasattr(self, 'timer_det') and self.timer_det:
                self.timer_det.stop()
                self.timer_det.deleteLater()

            if hasattr(self, 'timer_full') and self.timer_full:
                self.timer_full.stop()
                self.timer_full.deleteLater()

            self.cap_cam.release()
            self.cap_vio.release()
            self.label.clear()
        except Exception as e:
            print(f"Error during cleanup: {e}")

    #*************槽函数****************************
    def show_viedo(self):
        ret, self.img = self.cap_cam.read()  # 从摄像头读取一帧图像
        if ret:                             # ret：布尔值，表示是否成功读取到帧。如果 ret 为 True，则表示成功读取帧
            self.show_cv_img(self.img)  # 如果成功读取帧，则显示图像

    def show_cv_img(self, img):
        shrink = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        QtImg = QtGui.QImage(shrink.data,               # 创建 QImage 对象 图像的原始数据（像素值）
                             shrink.shape[1],           # 图像的宽度
                             shrink.shape[0],           # 图像的高度
                             shrink.shape[1] * 3,       # 每行的字节数（因为每个像素有 3 个通道，分别对应 R、G、B）
                             QtGui.QImage.Format_RGB888) # 表示图像是 RGB 格式，且每个通道占 8 位
        jpg_out = QtGui.QPixmap(QtImg).scaled(self.Camera.width(), self.Camera.height())
        self.Camera.setPixmap(jpg_out)                        #在Camera里显示图像

    def video(self):
        global frame_count,sum_fps
        frame_count += 1
        flag, image = self.cap_vio.read()                   # 从视频流中读取
        show = cv2.resize(image, (720, 540))                # 把读到的帧的大小重新设置为 320x240
        show = cv2.cvtColor(show, cv2.COLOR_BGR2RGB)        # 视频色彩转换回RGB，这样才是现实的颜色
        showImage = QtGui.QImage(show.data, show.shape[1], show.shape[0],QtGui.QImage.Format_RGB888)
        # 把读取到的视频数据变成QImage形式
        self.Video.setPixmap(QtGui.QPixmap.fromImage(showImage))  # 往显示视频的Video里 显示QImage

        # 实现视频循环播放
        if(frame_count==self.cap_vio.get(cv2.CAP_PROP_FRAME_COUNT)):  # 在Jetson中获取帧率的函数貌似调用不了，需要手动输入总帧数
            frame_count = 0
            self.cap_vio.set(cv2.CAP_PROP_POS_FRAMES, 0)

    def full_detect(self):
        if ser.inWaiting() > 0:  # ser.inWaiting() 方法会返回当前串口接收缓冲区中待读取的字节数。如果大于 0，说明串口上有数据可读取
            global full_qt, full_khs, full_cy, full_yh
            received_char = ser.read(1)  # 从 Arduino 读取返回的数据
            print(received_char)
            if received_char == b'a' :  # 接收到字符 'c'，设置 full_khs = "满载"
                full_qt = "满载"
            if received_char == b'b' :
                full_khs = "满载"
            if received_char == b'c' :
                full_cy = "满载"
            if received_char == b'd':
                full_yh = "满载"
            self.yh3.setText(full_yh)
            self.khs3.setText(full_khs)
            self.qt3.setText(full_qt)
            self.cy3.setText(full_cy)
            # 每当收到数据并更新了对应的变量，代码就会更新 GUI 中的文本控件（例如 self.khs3、self.qt3、self.cy3、self.yh3）的显示内容
        else:
            pass

    def detection(self):
        global ex_index,index,i
        ret, frame = self.cap_cam.read()        # 从视频流中读取一帧图片

        if ret:
            label = detect.CVframeReturnLabel(frame)

        if label is not None:
            label_name = label["name"]

            HarmfulWaste = ["batteryFive","batteryTwo","batteryOne","pill","medicineBottle","medicineBox","medicinePack","medicineBag"]
            RecyclableWaste = ["plasticBottle","can"]
            KitchenWaste = ["daikonStem","daikonSurface","daikonSliceBig","daikonSlice","daikonPieceBig","daikonPiece","daikonLineBig","daikonLine","carrotStem","carrotSurface","carrotSliceBig","carrotSlice","carrotPieceBig","carrotPiece","carrotLineBig","carrotLine","potato","daikon","carrot","lemon"]
            OtherWaste = ["tile","ceramic","pebble","brick","pebble"]
            # HarmfulWaste = ["battery", "onebattery", "twobattery"]
            # RecyclableWaste = ["plasticbottle", "papercup"]
            # KitchenWaste = ["slicewhiteradish", "potatoslice", "piececarrot"]
            # OtherWaste = ["pillplates", "pillbag", "shortpillbag", "brick", "tile", "peddle"]
            # =号后面接的是垃圾名称可能在（yolo）图片标定训练过程中有的分类class
            if label_name in HarmfulWaste:
                index = 1
            elif label_name in RecyclableWaste:
                index = 2
            elif label_name in OtherWaste:
                index = 3
            elif label_name in KitchenWaste:
                index = 4
            else:
                index = 0

            if(ex_index==index):
                i+=1
                # if(i==3):
                if(i==5):
                    if(index == 0):
                        print("请投放垃圾")          # 4 Void
                    if(index == 1):         # 0 Harmful waste
                        self.yh()
                        ser.write(b'1')
                        print("1号垃圾")
                        time.sleep(1)
                    if(index == 2):         # 1 Recyclable waste
                        self.khs()
                        ser.write(b'2')
                        print("2号垃圾")
                        time.sleep(1)
                    if(index == 3):         # 2 Other waste
                        self.qt()
                        ser.write(b'3')
                        print("3号垃圾")
                        time.sleep(1)
                    if(index == 4):         # 3 Kitchen waste
                        self.cy()
                        ser.write(b'4')
                        print("4号垃圾")
                        time.sleep(2)       #time#################################################
                    i=0
            else:
                i=0

            print(f"i={i},index={index},ex_index={ex_index}")
            ex_index=index                          # 更新前一次识别的垃圾种类对应编号，防止垃圾重复识别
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
