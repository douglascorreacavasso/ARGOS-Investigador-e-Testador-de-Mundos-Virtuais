"""Verified, side-by-side local installation; atomic pointer, data outside slots."""
import argparse, configparser, hashlib, importlib, json, os, re, sys, tempfile
from pathlib import Path
SLOT=re.compile(r'^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def slot_path(root,slot):
    if not isinstance(slot,str) or not SLOT.fullmatch(slot):raise ValueError('Nome de versão inválido')
    base=(Path(root)/'versions').resolve()
    dest=base/slot
    if dest.is_symlink() or dest.resolve().parent!=base:raise ValueError('Slot inválido')
    return dest
def make_manifest(slot):
    slot=Path(slot);files={}
    for p in sorted(slot.rglob('*')):
        if p.is_symlink():raise ValueError('Link não permitido')
        if p.is_file() and p.name!='manifest.json':files[p.relative_to(slot).as_posix()]=digest(p)
    (slot/'manifest.json').write_text(json.dumps({'schema':1,'files':files},indent=2),encoding='utf-8')
    return len(files)
def verify(root,slot):
    p=slot_path(root,slot);manifest=json.loads((p/'manifest.json').read_text(encoding='utf-8'))
    if manifest.get('schema')!=1 or not manifest.get('files'):raise ValueError('Manifesto inválido')
    actual={}
    for f in p.rglob('*'):
        if f.is_symlink():raise ValueError('Link não permitido')
        if f.is_file() and f!=p/'manifest.json':actual[f.relative_to(p).as_posix()]=digest(f)
    if actual!=manifest['files']:raise ValueError('Integridade do pacote não confere')
    return p
def state(root):
    c=configparser.ConfigParser(interpolation=None)
    c.read(Path(root)/'current.ini',encoding='utf-8')
    return {k:c.get('release',k,fallback='') for k in ('current','previous')}
def write_state(root,current,previous):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    c=configparser.ConfigParser(interpolation=None);c['release']={'current':current,'previous':previous}
    with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=root,delete=False) as temp:
        c.write(temp);temp.flush();os.fsync(temp.fileno());name=temp.name
    try:os.replace(name,root/'current.ini')
    finally:
        if os.path.exists(name):os.unlink(name)
def activate(root,slot):
    verify(root,slot);old=state(root)
    if old['current']==slot:return old
    write_state(root,slot,old['current']);return state(root)
def rollback(root):
    old=state(root)
    if not old['previous']:raise ValueError('Sem versão anterior')
    verify(root,old['previous']);write_state(root,old['previous'],old['current']);return state(root)
def smoke():
    from . import interop,dynamics
    from .workbench import BASE, example
    for x in ('numpy','scipy','trimesh','cv2','playwright.sync_api'):importlib.import_module(x)
    assert dynamics.audit(dynamics.demo(False))['status']=='passed'
    assert example() and (BASE/'desktop/index.html').is_file()
    return True
def main():
    p=argparse.ArgumentParser();p.add_argument('op',choices=['activate','rollback','status','manifest','smoke']);p.add_argument('--root',type=Path);p.add_argument('--slot',default='');p.add_argument('--slot-path',type=Path);a=p.parse_args()
    if a.op=='manifest':print(make_manifest(a.slot_path));return
    if a.op=='smoke':print(smoke());return
    if a.op=='activate':
        smoke()
        if a.slot_path:
            q=a.slot_path.resolve()
            if q.parent!=(a.root/'versions').resolve():raise ValueError('Slot fora da raiz')
            a.slot=q.name
        result=activate(a.root,a.slot)
    elif a.op=='rollback':result=rollback(a.root)
    else:result=state(a.root)
    print(json.dumps(result))
if __name__=='__main__':main()
