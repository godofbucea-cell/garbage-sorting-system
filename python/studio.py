"""Laptop-only inspection console. No serial or hardware control imports."""
import sys,time,csv
from pathlib import Path
import cv2
import numpy as np
from PyQt5 import QtCore as C,QtGui as G,QtWidgets as W
import detect26
from replay import Replay,ROUTES

ROOT=Path(__file__).resolve().parents[1]
PILOT=ROOT/'runs/smoke02/dataset'
SAMPLE=next(iter(sorted((PILOT/'val/images').glob('*'))),None)

class Worker(C.QThread):
    frame=C.pyqtSignal(object)
    failed=C.pyqtSignal(str)
    def __init__(self,src,weights,threshold):
        super().__init__()
        self.src,self.weights,self.threshold=src,weights,threshold
    def run(self):
        cap=None
        try:
            detect26.setup(self.weights,PILOT/'pilot.yaml',self.threshold,0.6)
            still=isinstance(self.src,Path) and self.src.suffix.lower() in ('.jpg','.jpeg','.png','.bmp','.webp')
            if not still:
                cap=cv2.VideoCapture(str(self.src) if isinstance(self.src,Path) else self.src)
                if not cap.isOpened():raise ValueError('无法打开视频或摄像头')
            replay=Replay()
            start=time.perf_counter()
            n=0
            while not self.isInterruptionRequested():
                if still:
                    image=cv2.imdecode(np.fromfile(self.src,dtype=np.uint8),cv2.IMREAD_COLOR)
                else:
                    ok,image=cap.read()
                    if not ok:
                        if n and isinstance(self.src,Path):break
                        raise ValueError('无法读取画面，请检查设备或文件')
                if image is None:raise ValueError('图片读取失败')
                n+=1
                result=detect26.predict(image)
                label=detect26.top_label(result)
                key=label['name'] if label else None
                cmd=replay.observe(key)
                rgb=cv2.cvtColor(result.plot(),cv2.COLOR_BGR2RGB)
                h,w=rgb.shape[:2]
                view=G.QImage(rgb.data,w,h,rgb.strides[0],G.QImage.Format_RGB888).copy()
                self.frame.emit((view,n,key,label['confidence'] if label else 0,
                                 replay.count,cmd,n/(time.perf_counter()-start)))
                if still:break
        except Exception as e:
            self.failed.emit(str(e))
        finally:
            if cap is not None:cap.release()

class Studio(W.QWidget):
    def __init__(self):
        super().__init__()
        self.worker=None
        self.rows=[]
        self.setWindowTitle('识别与分拣实验台 · YOLO26n')
        self.resize(1050,690)
        self.setStyleSheet("""
        QWidget{background:#10212b;color:#e7eff4;font:15px 'Microsoft YaHei'}
        QPushButton,QComboBox,QDoubleSpinBox{background:#233d49;padding:9px;border:1px solid #405867;border-radius:7px}
        QPushButton:hover{background:#30635f} QPushButton:disabled{color:#728a96}
        QPushButton#primary{background:#6ee0bc;color:#10212b;font-weight:bold}
        QLabel#title{font-size:24px;font-weight:bold} QLabel#result{font-size:26px;color:#7ce6c4}
        QLabel#screen{background:#07131b;border-radius:12px} QProgressBar{background:#263e48;border:0;height:9px}
        QProgressBar::chunk{background:#72dfbc} QListWidget{border:0;background:#142c39;padding:6px}
        """)
        base=W.QVBoxLayout(self);base.setContentsMargins(24,22,24,22);base.setSpacing(14)
        top=W.QHBoxLayout();base.addLayout(top)
        def label(t,layout,obj=''):
            v=W.QLabel(t);v.setObjectName(obj);layout.addWidget(v);return v
        label('垃圾分拣实验台',top,'title');top.addStretch()
        label('本机模拟   /   不连接串口',top)
        toolbar=W.QHBoxLayout();base.addLayout(toolbar)
        def button(t,f):
            b=W.QPushButton(t);b.clicked.connect(f);toolbar.addWidget(b);return b
        self.startButtons=[button('验证集示例',lambda:self.start(SAMPLE)),button('图片或视频',self.choose),button('摄像头',lambda:self.start(0))]
        self.startButtons[0].setObjectName('primary')
        self.stop=button('停止',self.interrupt);self.stop.setEnabled(False)
        toolbar.addStretch()
        self.model=W.QComboBox();self.model.addItems(['15 轮','5 轮']);toolbar.addWidget(self.model)
        label('置信度',toolbar)
        self.conf=W.QDoubleSpinBox();self.conf.setRange(.01,.99);self.conf.setSingleStep(.05);self.conf.setValue(.2);toolbar.addWidget(self.conf)
        self.export=button('导出 CSV',self.save);self.export.setEnabled(False)
        body=W.QHBoxLayout();base.addLayout(body,1)
        self.screen=label('打开本地图片或视频，或先运行验证集示例',body,'screen')
        self.screen.setMinimumSize(480,360);self.screen.setAlignment(C.Qt.AlignCenter)
        self.screen.setSizePolicy(W.QSizePolicy.Ignored,W.QSizePolicy.Ignored)
        panel=W.QVBoxLayout();body.addLayout(panel);body.setStretch(0,3);body.setStretch(1,1)
        label('最高置信度目标',panel)
        self.result=label('等待输入',panel,'result')
        self.progress=label('相邻一致计数   0 / 5',panel)
        self.bar=W.QProgressBar();self.bar.setRange(0,5);self.bar.setTextVisible(False);panel.addWidget(self.bar)
        label('模拟指令累计',panel)
        self.stats=[label('',panel) for _ in ROUTES]
        label('最近指令',panel);self.events=W.QListWidget();panel.addWidget(self.events)
        self.status=label('单图仅做识别。视频按原程序的连续一致计数规则回放。',base)
        self.clear()
    def clear(self):
        self.rows=[];self.events.clear();self.counts=[0]*4
        self.bar.setValue(0);self.progress.setText('相邻一致计数   0 / 5')
        self.statsText()
    def statsText(self):
        for v,(name,num) in zip(self.stats,ROUTES.values()):
            v.setText(f'{num}    {name}     {self.counts[num-1]} 次')
    def choose(self):
        path,_=W.QFileDialog.getOpenFileName(self,'选择文件','','图片和视频 (*.png *.jpg *.jpeg *.bmp *.webp *.mp4 *.avi *.mov *.mkv)')
        if path:self.start(Path(path))
    def start(self,src):
        if self.worker and self.worker.isRunning():return
        if src is None:self.status.setText('请先选择本地图片');return
        self.clear(); self.status.setText('正在加载权重…'); self.result.setText('等待识别');self.screen.clear()
        for b in self.startButtons+[self.conf,self.model,self.export]:b.setEnabled(False)
        self.stop.setEnabled(True)
        name=['pilot15','smoke02'][self.model.currentIndex()]
        self.worker=Worker(src,ROOT/'runs'/name/'fit/weights/best.pt',self.conf.value())
        self.worker.frame.connect(self.updateView)
        self.worker.failed.connect(self.error)
        self.worker.finished.connect(self.done)
        self.worker.start()
    def error(self,message):
        self.status.setText('读取失败 · '+message[:85])
    def interrupt(self):
        if self.worker:self.worker.requestInterruption()
    def done(self):
        for b in self.startButtons+[self.conf,self.model]:b.setEnabled(True)
        self.stop.setEnabled(False);self.export.setEnabled(bool(self.rows))
        if not self.status.text().startswith('读取失败'):self.status.setText('已停止   ·   '+self.status.text())
    def updateView(self,data):
        img,n,key,score,count,cmd,fps=data
        self.screen.setPixmap(G.QPixmap.fromImage(img).scaled(self.screen.size(),C.Qt.KeepAspectRatio,C.Qt.SmoothTransformation))
        title=ROUTES[key][0] if key else '未检出'
        self.result.setText(f'{title}  {score:.0%}' if key else title)
        self.bar.setValue(count);self.progress.setText(f'相邻一致计数   {count} / 5')
        code=cmd.decode() if cmd else ''
        if cmd:
            self.counts[int(code)-1]+=1;self.statsText()
            self.events.insertItem(0,f'帧 {n}   ·   {title}   →   {code}')
            if self.events.count()>50:self.events.takeItem(50)
        self.rows.append((n,title,round(score,5),count,code,self.model.currentText(),self.conf.value()))
        self.status.setText(f'第 {n} 帧    |    模拟指令 {sum(self.counts)} 次    |    '+(f'平均处理 {fps:.1f} 帧/秒' if n>1 else '单帧结果'))
    def save(self):
        path,_=W.QFileDialog.getSaveFileName(self,'保存本次记录','分拣回放.csv','CSV (*.csv)')
        if path:self.writeCsv(path)
    def writeCsv(self,path):
        with open(path,'w',encoding='utf-8-sig',newline='') as f:
            writer=csv.writer(f)
            writer.writerow(['帧号','类别','置信度','相邻一致次数','模拟指令','模型','阈值'])
            writer.writerows(self.rows)
    def closeEvent(self,event):
        if self.worker and self.worker.isRunning():
            self.interrupt();event.ignore();C.QTimer.singleShot(150,self.close)
        else:event.accept()

if __name__=='__main__':
    app=W.QApplication(sys.argv)
    window=Studio();window.show()
    sys.exit(app.exec_())
