"""Portable laptop experiment. No serial device or PyQt required."""
import argparse, json, shutil, time
from pathlib import Path
import numpy as np
import yaml
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
def prepare(source, dest, limit):
    for split in ('train','val'):
        images = source / split / 'images'
        files = sorted(p for p in images.iterdir() if p.suffix.lower() in {'.png','.jpg','.jpeg'})
        import random
        random.Random(405).shuffle(files)
        buckets=[[] for _ in range(4)]
        quota=(limit if split=='train' else max(32,limit//5))//4
        for image in files:
            label=source/split/'labels'/(image.stem+'.txt')
            classes={int(row.split()[0]) for row in label.read_text().splitlines() if row.strip()}
            if not classes: continue
            if not classes <= {0,1,2,3}: raise ValueError('Unexpected class')
            index=min(sorted(classes),key=lambda k:len(buckets[k]))
            if len(buckets[index])<quota: buckets[index].append(image)
            if all(len(b)==quota for b in buckets): break
        if not all(buckets): raise ValueError('Missing class')
        print(split, [len(b) for b in buckets],flush=True)
        for p in sum(buckets,[]):
            for f in (p,source/split/'labels'/(p.stem+'.txt')):
                dst = dest / f.relative_to(source)
                dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(f,dst)
    config=dest/'pilot.yaml'
    config.write_text(yaml.safe_dump(dict(path=dest.as_posix(),train='train/images',val='val/images',
        names=['youhai','khs','chuyu','qita'])),encoding='utf8')
    return config

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--pilot',type=Path,help='four-class merged_dataset only')
    p.add_argument('--data',type=Path,help='verified original dataset yaml')
    p.add_argument('--model',default='yolo26n.pt')
    p.add_argument('--epochs',type=int,default=1)
    p.add_argument('--device',default='0')
    p.add_argument('--limit',type=int,default=256)
    p.add_argument('--name',default='pilot')
    p.add_argument('--eval',action='store_true')
    a=p.parse_args()
    if bool(a.pilot)==bool(a.data): p.error('choose --pilot or --data')
    if Path(a.name).name!=a.name or a.name in ('.','..',''): p.error('invalid name')
    dest=ROOT/'runs'/a.name
    dest.mkdir(parents=True,exist_ok=False)
    data=prepare(a.pilot,dest/'dataset',a.limit) if a.pilot else a.data.resolve()
    model=YOLO(a.model)
    opts=dict(data=str(data),device=a.device,imgsz=640,workers=0,project=str(dest),plots=False)
    if not a.eval:
        model.train(**opts,name='fit',epochs=a.epochs,batch=4,seed=405,amp=False)
        model=YOLO(dest/'fit/weights/best.pt')
    metrics=model.val(**opts,name='evaluation',batch=1)
    report=dict(data=str(data),model=a.model,device=a.device,pilot=bool(a.pilot),
                map50=metrics.box.map50,map5095=metrics.box.map,speed_ms=metrics.speed)
    (dest/'metrics.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report)

if __name__=='__main__': main()
