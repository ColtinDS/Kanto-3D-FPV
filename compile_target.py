"""Compile one generated FireRed or LeafGreen target (ziglang 0.13, pyelftools)."""
from pathlib import Path
import os, sys, subprocess, struct
from elftools.elf.elffile import ELFFile
import ziglang
os.chdir(Path(__file__).resolve().parent)
out=Path('build')
out.mkdir(exist_ok=True)
zig=Path(ziglang.__file__).parent/('zig.exe' if os.name=='nt' else 'zig')
def invoke(*args):
    subprocess.run([zig,*args],check=True)
def compile_one(src,name,mode='arm',opt='-O2'):
    obj=out/(name+'.o')
    invoke('cc','-target',mode+'-freestanding-eabi','-mcpu=arm7tdmi','-m'+mode,
           '-fno-sanitize=all','-fno-stack-protector','-fno-builtin','-fomit-frame-pointer','-fno-unwind-tables',
           '-fno-asynchronous-unwind-tables','-fno-strict-aliasing','-fno-delete-null-pointer-checks',
           '-Wno-unused-command-line-argument','-nostdlib','-g0',opt,'-c',src,'-o',obj)
    return obj
def build():
    objects=[compile_one('engine/rays.s','rays'),compile_one("engine/paint.s","paint"),compile_one('engine/launch.s','launch'),compile_one('engine/native.c','native','thumb','-Oz')]
    invoke('ld.lld','-T','engine/link.ld','-Map=build/engine.map','-o','build/engine.elf',*objects)
    with open('build/engine.elf','rb') as f:
        elf=ELFFile(f)
        for name in ['core','aux']:
            seg=elf.get_section_by_name('.'+name)
            print(name,hex(seg['sh_addr']),len(seg.data()))
            (out/(name+'.bin')).write_bytes(seg.data())
    from pack import package
    package(compile_one,invoke,ELFFile,out)

if __name__=='__main__':
    build()
