"""Run the four-class training locally, leaving source annotations untouched."""
from pathlib import Path
import shutil
import subprocess
import sys
import yaml

root = Path(__file__).resolve().parent
src = Path(sys.argv[1])
data = root / 'runs/fulltrain_data'
data.mkdir(exist_ok=False)
for split, expected in [('train', 10574), ('val', 2643)]:
    images = list((src / split / 'images').glob('*.jpg'))
    if len(images) != expected:
        raise ValueError((split, len(images)))
    for folder in ['images', 'labels']:
        (data / split / folder).mkdir(parents=True)
    for i, image in enumerate(images):
        label = src / split / 'labels' / (image.stem + '.txt')
        if any(int(row.split()[0]) not in range(4) for row in label.read_text().splitlines() if row.strip()):
            raise ValueError(label.name)
        for p in (image, label):
            shutil.copyfile(p, data / p.relative_to(src))
        if i % 1000 == 0:
            print(split, i, '/', expected, flush=True)
cfg = data / 'full.yaml'
cfg.write_text(yaml.safe_dump(dict(path=data.as_posix(), train='train/images',
    val='val/images', names=['youhai','khs','chuyu','qita'])))
subprocess.run([sys.executable, '-u', 'laptop.py', '--data', str(cfg), '--epochs', '15',
                '--name', 'fulltrain15'], cwd=root, check=True)
