"""Build the exact character-conversion library from the pinned PyPI sdist."""
from functools import cache
from hashlib import sha256
from pathlib import Path
from subprocess import run
from tarfile import open as load_archive
from urllib.request import urlopen
import ctypes as c

SOURCE='https://files.pythonhosted.org/packages/d9/f2/b781bf6119abe665069777e3c0f154752cf924fe8a55fca027243abbc555/zxing_cpp-2.3.0.tar.gz'
HASH='3babedb67a4c15c9de2c2b4c42d70af83a6c85780c1b2d9803ac64c6ae69f14e'
TEMP=Path(__file__).resolve().parent/'.tmp'


@cache
def library():
    TEMP.mkdir(exist_ok=True)
    archive=TEMP/'zxing.tar.gz'
    if not archive.exists():
        data=urlopen(SOURCE,timeout=60).read()
        if sha256(data).hexdigest()!=HASH:
            raise ValueError('Unexpected archive')
        archive.write_bytes(data)
    if sha256(archive.read_bytes()).hexdigest()!=HASH:
        raise ValueError('Recheck pinned zxing-cpp source')
    work=TEMP/'zueci'
    work.mkdir(exist_ok=True)
    with load_archive(archive) as source:
        for entry in source:
            if (entry.name.startswith('zxing_cpp-2.3.0/core/src/libzueci/zueci')
                    and entry.name.endswith(('.c','.h')) and entry.isfile()):
                (work/Path(entry.name).name).write_bytes(source.extractfile(entry).read())
    run(['cc','-O2','-fPIC','-shared','zueci.c','-o','table.so'],cwd=work,check=True)
    f=c.CDLL(str(work/'table.so')).zueci_eci_to_utf8
    f.argtypes=[c.c_int,c.c_char_p,c.c_int,c.c_uint,c.c_uint,c.c_char_p,c.POINTER(c.c_int)]
    f.restype=c.c_int
    return f


@cache
def single(eci,data):
    """All effective ECI encodings are stateless, one to four bytes per scalar."""
    f=library()
    buf=c.create_string_buffer(16)
    n=c.c_int()
    code=f(eci,data,len(data),0xfffd,3,buf,c.byref(n))
    if code not in (0,1):
        raise ValueError((eci,data,code))
    result=buf.raw[:n.value].decode('utf8')
    if len(result)==1 and result!='\ufffd':
        return result
