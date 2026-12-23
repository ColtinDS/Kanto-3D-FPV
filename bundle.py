"""Bundle this project's static named ES module imports for offline file:// use."""
import re
from pathlib import Path
root=Path(__file__).resolve().parent
def bundle():
    modules={}
    body=["'use strict';"]
    def include(p):
        p=p.resolve()
        if p in modules:return modules[p]
        name='mod'+str(len(modules))
        modules[p]=name
        code=p.read_text(encoding='utf8')
        def require(m):
            dep=include(p.parent/m[2])
            return 'const {' + m[1] + '}=' + dep + ';'
        code=re.sub(r"^import\s*\{([^}]*)\}\s*from\s*['\"]([^'\"]+)['\"];", require,code,flags=re.M)
        names=re.findall(r'^export (?:async )?(?:function|class|const) (\w+)',code,re.M)
        code=re.sub(r'^export ','',code,flags=re.M)
        assert not re.search(r'^(import |export )',code,re.M)
        body.append('// '+p.relative_to(root).as_posix()+'\nconst '+name+'=(()=>{\n'+code+'\nreturn {'+','.join(names)+'};\n})();')
        return name
    include(root/'sender/app.js')
    content='\n'.join(body)
    assert '</script' not in content.lower()
    page=(root/'sender/page.html').read_text(encoding='utf8')
    (root/'Kanto-3D-FPV.html').write_text(page.replace('/* BUNDLE */',content),encoding='utf8',newline='\n')
if __name__=='__main__':bundle()
