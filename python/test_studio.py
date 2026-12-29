import os
os.environ['QT_QPA_PLATFORM']='windows'
os.environ['YOLO_OFFLINE']='true'
from studio import W,Studio,SAMPLE,cv2,np,ROOT
from pathlib import Path
import tempfile,time,csv

app=W.QApplication([])
w=Studio()
w.setAttribute(__import__('studio').C.Qt.WA_DontShowOnScreen)
w.show()
app.processEvents()
def process(path):
    w.start(path)
    end=time.monotonic()+45
    while w.stop.isEnabled():
        app.processEvents()
        if time.monotonic()>end:
            w.interrupt()
            w.worker.wait()
            raise TimeoutError('worker')
        time.sleep(.01)
    print(w.status.text())
    assert w.rows,w.status.text()
process(SAMPLE)
assert len(w.rows)==1 and not w.rows[0][4]
out=ROOT/'laptop-output'
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    video=Path(td)/'repeat.avi'
    frame=cv2.imdecode(np.fromfile(SAMPLE,dtype=np.uint8),cv2.IMREAD_COLOR)
    h,b=frame.shape[:2]
    writer=cv2.VideoWriter(str(video),cv2.VideoWriter_fourcc(*'MJPG'),10,(b,h))
    assert writer.isOpened()
    for _ in range(12):writer.write(frame)
    writer.release()
    process(video)
    print(w.rows[0],w.counts)
    assert [r[0] for r in w.rows if r[4]]==[6,11]
    assert sum(w.counts)==2
    w.writeCsv(out/'replay.csv')
    with open(out/'replay.csv',encoding='utf-8-sig') as f:assert len(list(csv.reader(f)))==13
    w.grab().save(str(out/'studio.png'))
    w.model.setCurrentIndex(1)
    process(SAMPLE)
    assert len(w.rows)==1 and not sum(w.counts)
w.close()
