from pathlib import Path
from functools import lru_cache
import io, hashlib, sqlite3, time, json
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
LABELS = json.loads((ROOT/'models/class_names.json').read_text())
CROPS = ['Pepper','Pepper']+['Potato']*3+['Tomato']*10
NAMES = ['Bacterial spot','Healthy','Early blight','Late blight','Healthy',
         'Bacterial spot','Early blight','Late blight','Leaf mold','Septoria leaf spot',
         'Two-spotted spider mite','Target spot','Yellow leaf curl virus','Mosaic virus','Healthy']
assert len(LABELS)==len(NAMES) and all(l.startswith(c) for l,c in zip(LABELS,CROPS))

@lru_cache(maxsize=1)
def model():
    return ort.InferenceSession(str(ROOT/'models/model.onnx'),providers=['CPUExecutionProvider'])

def scan(data):
    with Image.open(io.BytesIO(data),formats=['JPEG','PNG','WEBP']) as raw:
        if raw.width*raw.height>20000000 or min(raw.size)<128:
            raise ValueError('size')
        img=ImageOps.exif_transpose(raw).convert('RGB')
    view=ImageOps.fit(img,(256,256),method=Image.Resampling.BILINEAR).crop((16,16,240,240))
    x=np.asarray(view)/255.
    if x.std(axis=(0,1)).mean()<0.035:
        raise ValueError('contrast')
    tensor=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('float32')
    net=model()
    z=net.run(None,{net.get_inputs()[0].name:tensor})[0][0]
    p=np.exp(z-z.max())
    return int(p.argmax()),float(p.max()/p.sum()),hashlib.sha256(view.tobytes()).hexdigest()

def database(demo):
    db=sqlite3.connect(ROOT/('practice.db' if demo else 'local.db'))
    db.execute('CREATE TABLE IF NOT EXISTS reports (photo TEXT PRIMARY KEY, place TEXT, label INTEGER, created REAL)')
    return db

def submit(db,photo,place,label):
    with db:
        return db.execute('INSERT OR IGNORE INTO reports VALUES(?,?,?,?)',(photo,place,label,time.time())).rowcount

def groups(db):
    return db.execute('SELECT place,label,count(*) AS n,max(created) FROM reports WHERE created>=? GROUP BY place,label ORDER BY n DESC, max(created) DESC',(time.time()-604800,)).fetchall()
