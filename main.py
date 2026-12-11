#!/usr/bin/env python3
import argparse,hashlib,json,os,tempfile
from pathlib import Path

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
def split(src,out,size):
 if not src.is_file() or size<1: raise ValueError('source must exist and chunk size must be positive')
 out.mkdir(parents=True,exist_ok=True)
 if any(out.iterdir()): raise FileExistsError('output directory must be empty')
 parts=[]
 try:
  with src.open('rb') as f:
   n=1
   while data:=f.read(size):
    name=f'part-{n:05}.bin'; (out/name).write_bytes(data); parts.append({'name':name,'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}); n+=1
  m={'format':'chunkloom/1','source_name':src.name,'source_size':src.stat().st_size,'source_sha256':digest(src),'chunk_size':size,'parts':parts}
  (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8'); return m
 except Exception:
  for p in out.iterdir():
   if p.is_file(): p.unlink()
  raise
def verify(folder):
 m=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
 if m.get('format')!='chunkloom/1' or not isinstance(m.get('parts'),list): raise ValueError('invalid manifest')
 seen=set(); total=0
 for x in m['parts']:
  n=x.get('name','')
  if not n.startswith('part-') or Path(n).name!=n or n in seen: raise ValueError('unsafe or duplicate part name')
  seen.add(n); p=folder/n
  if not p.is_file() or p.stat().st_size!=x['size'] or digest(p)!=x['sha256']: raise ValueError(f'integrity check failed: {n}')
  total+=x['size']
 if total!=m['source_size']: raise ValueError('total size mismatch')
 return m
def join(folder,dest):
 m=verify(folder)
 if dest.exists(): raise FileExistsError(f'refusing to overwrite {dest}')
 dest.parent.mkdir(parents=True,exist_ok=True); fd,tmp=tempfile.mkstemp(dir=dest.parent,prefix='.chunkloom-')
 try:
  with os.fdopen(fd,'wb') as out:
   for x in m['parts']:
    with (folder/x['name']).open('rb') as f:
     for b in iter(lambda:f.read(1048576),b''): out.write(b)
   out.flush(); os.fsync(out.fileno())
  if digest(Path(tmp))!=m['source_sha256']: raise ValueError('restored hash mismatch')
  os.link(tmp,dest); os.unlink(tmp)
 except Exception:
  try: os.unlink(tmp)
  except FileNotFoundError: pass
  raise
 return m
def main():
 p=argparse.ArgumentParser(description='Split files into SHA-256 verified chunks. No dependencies.')
 s=p.add_subparsers(dest='cmd',required=True); a=s.add_parser('split'); a.add_argument('source',type=Path); a.add_argument('directory',type=Path); a.add_argument('--chunk-size',type=int,default=8388608)
 v=s.add_parser('verify'); v.add_argument('directory',type=Path)
 j=s.add_parser('join'); j.add_argument('directory',type=Path); j.add_argument('destination',type=Path)
 x=p.parse_args()
 try:
  m=split(x.source,x.directory,x.chunk_size) if x.cmd=='split' else verify(x.directory) if x.cmd=='verify' else join(x.directory,x.destination)
  print(f"OK: {len(m['parts'])} parts; {m['source_size']} bytes; SHA-256 {m['source_sha256']}")
 except (OSError,ValueError,KeyError,json.JSONDecodeError) as e: p.exit(2,f'chunkloom: {e}\n')
if __name__=='__main__': main()
