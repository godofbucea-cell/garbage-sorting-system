"""Image or webcam preview. Never opens a serial port."""
import argparse
from pathlib import Path
import cv2
import numpy as np
import detect26

ROOT = Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--model',type=Path,default=ROOT/'runs/smoke02/fit/weights/best.pt')
    p.add_argument('--image',type=Path)
    p.add_argument('--camera',type=int)
    p.add_argument('--show',action='store_true')
    args=p.parse_args()
    detect26.setup(args.model,None,0.2,0.6)
    if args.camera is not None:
        camera=cv2.VideoCapture(args.camera)
        try:
            while True:
                ok,frame=camera.read()
                if not ok: raise RuntimeError('Camera unavailable')
                cv2.imshow('YOLO26 - ESC to quit',detect26.predict(frame).plot())
                if cv2.waitKey(1)==27: break
        finally:
            camera.release()
            cv2.destroyAllWindows()
        return
    image=args.image or next(iter(sorted((ROOT/'runs/smoke02/dataset/val/images').glob('*'))))
    frame=cv2.imdecode(np.fromfile(image,dtype=np.uint8),cv2.IMREAD_COLOR)
    if frame is None:raise ValueError('Unreadable image')
    result=detect26.predict(frame)
    print(image.name,detect26.top_label(result))
    out=ROOT/'laptop-output'
    out.mkdir(exist_ok=True)
    view=result.plot()
    cv2.imencode('.jpg',view)[1].tofile(out/'result.jpg')
    if args.show:
        cv2.imshow('YOLO26 - press any key to quit',view)
        cv2.waitKey(0)

if __name__=='__main__':main()
