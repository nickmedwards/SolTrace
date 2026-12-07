import ctypes, os, pathlib, sys
from pysoltrace import glue, BACKEND, glue_type

# find cpu dll, overritten with gpu dll finder if found 
def find_dll() -> pathlib.Path:
    _path = pathlib.Path(__file__).parent.parent.resolve() / 'bin'
    assert _path.exists(), f"Could not find SolTrace DLL at {_path}"
                
    if sys.platform == "win32":
        _lib_name = "stapi_v2.dll"
    elif sys.platform == "darwin":
        _lib_name = "stapi_v2.dylib"
    else:
        _lib_name = "stapi_v2.so"

    return _path / _lib_name

_find_optix_dll = None
try:
    # search for nvsoltrace binary
    from nvsoltrace import find_dll as _nvfd
    _find_optix_dll = _nvfd
except (ImportError, ModuleNotFoundError, OSError):
    if BACKEND == glue_type.NVSOLTRACE:
        raise ImportError('backend indicates that nvsoltrace was found, however the dll finder could not be imported.')
    
if _find_optix_dll != None:
    try:
        _find_optix_dll()
        find_dll = _find_optix_dll
    except AssertionError: pass

STATIC_FUNC_ARGS = ['args_st_get_installed_runners', 'args_st_is_runner_installed']

def setup_static_dll(path: str = ''):
    pdll = glue.get_dll(path)

    pdll.st_get_installed_runners.restype  = glue.st_return_t
    pdll.st_get_installed_runners.argtypes = [ctypes.POINTER(ctypes.c_uint8)]

    pdll.st_is_runner_installed.restype  = glue.st_return_t
    pdll.st_is_runner_installed.argtypes = [ctypes.c_uint32,
                                            ctypes.POINTER(ctypes.c_bool)]

    return pdll

STATIC_DLL = setup_static_dll(find_dll())

class context:
    __slots__ = ('_pdll', '_pcxt')
    
    def __init__(self, pdll, pcxt):
        self._pdll: ctypes.CDLL = pdll
        self._pcxt: int = pcxt