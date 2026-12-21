"""Stage with official Python embedded x64 zip + downloaded Windows CP312 wheels."""
import sys, shutil, zipfile
from pathlib import Path
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from argos.release_manager import make_manifest
out=Path(sys.argv[1]).resolve(); embed=Path(sys.argv[2]); wheels=Path(sys.argv[3])
out.mkdir(parents=True,exist_ok=False);py=out/'python';app=out/'app';app.mkdir()
with zipfile.ZipFile(embed) as z:z.extractall(py)
site=py/'Lib/site-packages';site.mkdir(parents=True)
for w in sorted(wheels.glob('*.whl')):
    with zipfile.ZipFile(w) as z:
        for m in z.infolist():
            if m.is_dir():continue
            path=Path(m.filename)
            if path.is_absolute() or '..' in path.parts:raise ValueError(path)
            if path.parts[0].endswith('.data'):
                if path.parts[1] not in ('purelib','platlib'):continue
                path=Path(*path.parts[2:])
            dest=site/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(m))
(py/'python312._pth').write_text('python312.zip\n.\nLib\\site-packages\n..\\app\nimport site\n')
for name in ('argos','desktop','assets','examples','contracts'):
    shutil.copytree(root/name,app/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for name in ('none.json','vision_before.png','vision_after.png','vision_diff.png','web_defect_390/screen.png'):
    p=app/'evidence'/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(root/'evidence'/name,p)
for name in ('README.md','CHANGELOG.md'):shutil.copy2(root/name,app/name)
print('verified manifest files:',make_manifest(out))
