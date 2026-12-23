"""Run the offline emulator checks for a self-supplied, unmodified cartridge dump."""
import argparse, csv, hashlib, os, shlex, subprocess, sys, tempfile
from pathlib import Path
from build import GAMES, OUT, ROOT

def identify(path):
    rom=path.read_bytes()
    if len(rom)!=16777216:raise ValueError('Expected an unmodified 16 MiB cartridge dump')
    target=rom[172:176].decode('ascii',errors='replace')+str(rom[188])
    if target not in GAMES or hashlib.sha1(rom).hexdigest()!=GAMES[target]:
        raise ValueError('Unknown or modified cartridge image. Code or checksum did not match.')
    return target
def check(path,wide):
    target=identify(path)
    dst=OUT/target
    if not (dst/'build/ok.bin').is_file():raise RuntimeError('Run build.py and node test/exchange.mjs first')
    if not os.environ.get('MGBA_DLL'):raise RuntimeError('Set MGBA_DLL to the local mGBA libretro core')
    temp=tempfile.mkdtemp(prefix='Kanto3D-'+target+'-')
    print(target,'Private test files',temp,flush=True)
    env=dict(os.environ,FRLG_ROM=str(path.resolve()),TEST_TMP=temp)
    def test(command):
        print(target,command,flush=True)
        subprocess.run([sys.executable,'test/'+command.split()[0],*shlex.split(command)[1:]],cwd=dst,env=env,check=True)
    test('run.py fixture')
    for other in GAMES:
        if other!=target:test('run.py wrong-'+other+' prepared')
    for cmd in ('run.py low','run.py corrupt','title_check.py','native.py fixture pallet',
                'native.py fixture house','native.py fixture cave','start.py fixture','faces.py fixture',
                'talk.py fixture','held.py fixture','native.py fixture','native.py reload',
                'native.py reload stock','faithful.py audio','dex_return.py reload','stress.py fixture pallet',
                'field_probe.py fixture','depth.py fixture','battle_timing.py fixture','battle_timing.py stock'):
        test(cmd+' prepared')
    test('shiny.py')
    if wide:
        test('crossings.py 0 100 fixture prepared')
        for lo,hi in ((0,214),(214,425)):test(f'maps.py {lo} {hi} fixture prepared')
        for cmd in ('extra.py fixture prepared','dialogue.py fixture prepared','later.py fixture postgame',
                    'light.py fixture lit','report.py'):test(cmd)
        with (dst/'map-checks.tsv').open() as f:
            rows=list(csv.DictReader(f,delimiter='\t'))
        assert len(rows)==425
        unverified={(int(r['group']),int(r['map'])) for r in rows
                    if (r['first_person'],r['turned'],r['exit'])!=('on','on','ok')}
        print('Map report',dst/'map-checks.tsv','Unverified locations',sorted(unverified))
        unexpected=unverified-{(0,4),(1,79),(1,80),(31,1)}
        if unexpected:raise RuntimeError('New map failures: '+str(sorted(unexpected)))
        assert len((dst/'build/cross_0.tsv').read_text().splitlines())==100
    print(target,'Checks complete',flush=True)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable Python assertions for verification')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('rom',type=Path,nargs='+')
    p.add_argument('--wide',action='store_true')
    args=p.parse_args()
    for image in args.rom:check(image,args.wide)
