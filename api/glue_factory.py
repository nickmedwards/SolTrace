#!/usr/bin/env python3

from __future__ import annotations

import ctypes, re, sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple, Set
from functools import reduce

current_dir = Path().absolute()
stapi_v2_h  = current_dir / 'stapi_v2.h'

_TAB = ' ' * 4

_COMMENT_RE = re.compile(r"/\*.*?\*/|//[^\n]*", re.DOTALL)

_RE_STAPI_V2_FUNC = re.compile(r'STAPI_V2 st_return_t (?P<func>[A-Za-z_]\w*)\((?P<args>[\w\s,*=_]*)\) noexcept;')

_TYPEDEF_RE = re.compile(r"typedef\s+(?!(enum)\b)(?P<type>[\w_*]+?) (?P<name>[^;{}()\[\]]+?)\s*;")

_ENUM_RE = re.compile(
    r"(?:typedef\s+)?enum\s*(?:class\s+)?\s*(?:(?P<tag>[A-Za-z_]\w*)\s*)?"
    r"(?::\s*(?P<underlying>[A-Za-z_][\w\s]*?)\s*)?"
    r"\{(?P<body>[^}]*)\}\s*(?:(?P<name>[A-Za-z_]\w*)\s*)?;",
    re.DOTALL,
)

_STRUCT_HEADER_RE = re.compile(
    r"typedef\s+(?P<kind>struct|union)\s*(?:(?P<tag>[A-Za-z_]\w*)\s*)?\{"
)

_ARRAY_LENGTH_RE = re.compile(r"^(?P<name>[A-Za-z_]+)\s*\[\s*(?P<length>[0-9]+)\s*\]$")
_NAME_SEMI_RE = re.compile(r"\s*(?P<name>[A-Za-z_]\w*)\s*;")

# ---------------------------------------------------------------------------
# ctypes type resolution
# ---------------------------------------------------------------------------

# _BASE_CTYPES: Dict[str, Optional[type]] = {
_BASE_CTYPES: Dict[str, str] = {
    "void":               'None',
    "void*":              'ctypes.c_void_p',
    "void *":             'ctypes.c_void_p',
    "char":               'ctypes.c_char',
    "char*":              'ctypes.c_char_p',
    "char *":             'ctypes.c_char_p',
    "signed char":        'ctypes.c_byte',
    "unsigned char":      'ctypes.c_ubyte',
    "short":              'ctypes.c_short',
    "short int":          'ctypes.c_short',
    "unsigned short":     'ctypes.c_ushort',
    "unsigned short int": 'ctypes.c_ushort',
    "int":                'ctypes.c_int',
    "unsigned int":       'ctypes.c_uint',
    "unsigned":           'ctypes.c_uint',
    "long":               'ctypes.c_long',
    "unsigned long":      'ctypes.c_ulong',
    "long long":          'ctypes.c_longlong',
    "unsigned long long": 'ctypes.c_ulonglong',
    "float":              'ctypes.c_float',
    "double":             'ctypes.c_double',
    "long double":        'ctypes.c_longdouble',
    "bool":               'ctypes.c_bool',
    "_Bool":              'ctypes.c_bool',
    "size_t":             'ctypes.c_size_t',
    "ssize_t":            'ctypes.c_ssize_t',
    "int8_t":             'ctypes.c_int8',
    "uint8_t":            'ctypes.c_uint8',
    "int16_t":            'ctypes.c_int16',
    "uint16_t":           'ctypes.c_uint16',
    "int32_t":            'ctypes.c_int32',
    "uint32_t":           'ctypes.c_uint32',
    "int64_t":            'ctypes.c_int64',
    "uint64_t":           'ctypes.c_uint64',
    "int_fast8_t":        'ctypes.c_int8',
    "uint_fast8_t":       'ctypes.c_uint8',
    "int_fast16_t":       'ctypes.c_int64',
    "uint_fast16_t":      'ctypes.c_uint64',
    "int_fast32_t":       'ctypes.c_int64',
    "uint_fast32_t":      'ctypes.c_uint64',
    "int_fast64_t":       'ctypes.c_int64',
    "uint_fast64_t":      'ctypes.c_uint64',
    "int_least8_t":       'ctypes.c_int8',
    "uint_least8_t":      'ctypes.c_uint8',
    "int_least16_t":      'ctypes.c_int16',
    "uint_least16_t":     'ctypes.c_uint16',
    "int_least32_t":      'ctypes.c_int32',
    "uint_least32_t":     'ctypes.c_uint32',
    "int_least64_t":      'ctypes.c_int64',
    "uint_least64_t":     'ctypes.c_uint64',
    "intmax_t":           'ctypes.c_int64',
    "uintmax_t":          'ctypes.c_uint64',
    "intptr_t":           'ctypes.c_ssize_t',
    "uintptr_t":          'ctypes.c_size_t',
    "ptrdiff_t":          'ctypes.c_ssize_t',
    "wchar_t":            'ctypes.c_wchar',
}

def _find_matching_brace(text: str, open_idx: int) -> Optional[int]:
    """Given the index of an opening '{' in text, return the index of its
    matching closing '}' by simple depth counting. Returns None if
    unterminated. (Doesn't account for braces inside string/char literals
    -- essentially never seen inside a struct/union body in practice.)"""
    depth = 0
    for i in range(open_idx, len(text)):
        c = text[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
    return None

GLUE_PY_HEADER = """# ***THIS FILE IS GENERATED ON CMAKE BUILD FOR THE API DO NOT MODIFY IT DIRECTLY***
# To modify, see the generation script glue_factory.py.

import ctypes
from enum import IntEnum

class _has_defaults(ctypes.Structure):
    def __init__(self, *args, **kwargs):
        if len(self._field_defaults_):
            covered = set([f[0] for f in self._fields_[: len(args)]]) | set(kwargs.keys())
            for (fname, value) in self._field_defaults_:
                if fname not in covered: kwargs[fname] = value
        ctypes.Structure.__init__(self, *args, **kwargs)

class _value_mixin:
    @property
    def value(self):
        return { field[0]: _f.value 
                           if hasattr(_f := getattr(self, field[0]), 'value') else 
                           _f 
                 for field in self._fields_ }

"""

################################################################################
# functions for making structs that map to argument list of stapi_v2 functions #
################################################################################

# def clean_stapi_v2_args(args_match: str):
#     cleaned_args = re.sub(r'\s+', ' ', args_match).split(',')
#     return [tuple(type_name.split(maxsplit = 1)) for type_name in cleaned_args]

def make_args_struct(func_name: str, args: list[tuple[str, str]]):
    # ignore context pointer bc implied 
    if args[0][0] == 'st_context_v2_t':
        args = args[1:]

    # only make struct if other args than context pointer
    if len(args) < 1: 
        print(func_name)
        return ''

    # function struct name
    STRUCT_NAME = 'args_' + func_name
    # first line of struct
    rt_str = 'typedef struct ' + STRUCT_NAME + ' {\n'
    # for printing nicely
    longest_arg_name = max([len(arg[0]) for arg in args])
    # fill body of struct
    for type_name in args:
        rt_str += f"{_TAB}{type_name[0]:<{longest_arg_name}} {type_name[1]};\n"
    # last line of struct
    rt_str += '} ' + STRUCT_NAME + ';\n'

    return rt_str

####################################################
# functions for making ctypes mirrors of c structs #
####################################################



@dataclass
class type_def:
    name:     str          # name of this type
    c_def:    str          # what type this is defined as in header
    py_def:   str  = ''    # info required for making python mirror
    resolved: bool = False # is there all the information needed to generate glue
    start:    int  = -1    # where did this start in the header
    default:  str  = ''    # does this thing have a default value

@dataclass
class enum_def:
    name:     str                           # name of this type
    c_def:    str                           # what type this is defined as in header
    py_type:  str                           # info required for making python mirror
    members:  list[tuple[str, int]] = \
        field(default_factory = lambda: []) # info required for making python mirror
    resolved: bool                  = False # is there all the information needed to generate glue
    start:    int                   = -1    # where did this start in the header
    
@dataclass
class struct_def:
    name:     str                           # name of this struct
    c_def:    list[tuple[str, str]]         # what type this is defined as in header
    py_def:   list[type_def] = \
        field(default_factory = lambda: []) # members of this struct, info required for making python mirror
    resolved: bool           = False        # is there all the information needed to generate glue
    start:    int            = -1           # where did this start in the header

def wrap_in_POINTERs(_type, count):
    for _ in range(count): _type = f'ctypes.POINTER({_type})'
    return _type

@dataclass
class context:
    typedefs: dict[str, type_def] = field(default_factory = lambda: {})
    enums:    dict[str, enum_def] = field(default_factory = lambda: {})
    structs:  dict[str, struct_def] = field(default_factory = lambda: {})
    extras: Dict[str, str] = field(default_factory = lambda: {})
    unresolved: Set[tuple[str, str]] = field(default_factory = lambda: set())

    def _resolve_type(self, _type: str) -> bool:
        if   _type in _BASE_CTYPES:  return _BASE_CTYPES[_type]
        elif _type in self.typedefs: return self.typedefs[_type]
        elif _type in self.structs:  return self.structs[_type]
        elif _type in self.extras:   return self.extras[_type]
        return False

    def _resolve_ptr_type(self, _type: str, ptr_count: int):
        # if already found pointer, then don't do any thing else
        if   _type in _BASE_CTYPES: return _BASE_CTYPES[_type]
        elif _type in self.extras:  return self.extras[_type]

        base_type = _type.split()[0]

        if base_type in _BASE_CTYPES:
            wrapped = wrap_in_POINTERs(_BASE_CTYPES[base_type], ptr_count)
            _BASE_CTYPES[_type] = wrapped
            return wrapped
        elif base_type in self.typedefs:
            wrapped = wrap_in_POINTERs(self.typedefs[base_type].name, ptr_count)
            self.extras[_type] = wrapped
            return wrapped
        elif base_type in self.structs:
            wrapped = wrap_in_POINTERs(self.structs[base_type].name, ptr_count)
            self.extras[_type] = wrapped
            return wrapped
        elif base_type in self.extras:
            wrapped = wrap_in_POINTERs(self.extras[base_type].name, ptr_count)
            self.extras[_type] = wrapped
            return wrapped
        return False

#####################################
# clean strings to something useful #
#####################################

def clean_enum_body(enum_body: str) -> list[tuple[str, str]]:
    members = enum_body.split(',')
    enum = 0
    rt = []
    for m in members:
        # check if enum reset
        if m.count('='):
            m, enum = re.split(r'\s*=\s*', m)
            enum = int(enum)
        # append member name and enum value
        rt.append((m.strip(), enum))
        enum += 1
    return rt

def clean_struct_body(struct_body: str) -> list[tuple[str, str]]:
    # drop qualifiers
    unqualified = re.sub(r"\b(const|volatile)\b", "", struct_body)
    # collapse defaults
    collapsed = re.sub(r"\s*=\s*", "=", unqualified)
    # pad pointer declarations
    padded = re.sub(r"\*", " * ", collapsed)
    cleaned = re.sub(r"\s+", " ", padded)
    return [tuple(type_name.strip().rsplit(maxsplit = 1)) for type_name in cleaned.split(';')[:-1]]

def clean_stapi_v2_args(args_match: str):
    # drop qualifiers
    unqualified = re.sub(r"\b(const|volatile)\b", "", args_match)
    # collapse defaults
    collapsed = re.sub(r"\s*=\s*", "=", unqualified)
    # pad pointer declarations
    padded = re.sub(r"\*", " * ", collapsed)
    cleaned = re.sub(r"\s+", " ", padded).split(',')
    return [tuple(type_name.rsplit(maxsplit = 1)) for type_name in cleaned]

#########################################################
# decide what to do with each kind of thing being glued #
#########################################################

def track_typedef(_type: str, _name: str, start: int, _cxt: context):
    existing = _cxt._resolve_type(_type)
    if existing:
        if isinstance(existing, str): 
            _cxt.typedefs[_name] = type_def(_name, _type, existing, True, start)
        elif isinstance(existing, type_def):
            _cxt.typedefs[_name] = type_def(_name, _type, existing.py_def, True, start)
        else: raise NotImplementedError
    else: _cxt.typedefs[_name] = type_def(_name, _type, '', False, start)

def track_enum(_type: str,
               _name: str,
               start: int,
               members: list[tuple[str, int]],
               _cxt: context):
    existing = _cxt._resolve_type(_type)
    if existing:
        if isinstance(existing, str): 
            _cxt.enums[_name] = enum_def(_name, _type, existing, members, True, start)
        elif isinstance(existing, type_def):
            _cxt.enums[_name] = enum_def(_name, _type, existing.py_def, members, True, start)
        else: raise NotImplementedError
    else: _cxt.enums[_name] = enum_def(_name, _type, 'ctypes.c_uint32', members, True, start)

def track_struct_member(_type: str, _name: str, _cxt: context):
    default = ''
    if _name.count('='):
        _name, default = re.split(r'\s*=\s*', _name)

    array = ''
    if (match := _ARRAY_LENGTH_RE.match(_name)):
        _name = match.group('name')
        array = f" * {match.group('length')}"
    
    ptr_count = _type.count('*')

    if ptr_count != 0:
        _cxt_type = _cxt._resolve_ptr_type(_type, ptr_count)
    else:
        _cxt_type =_cxt._resolve_type(_type)

    py_def = ''
    resolved = True
    if isinstance(_cxt_type, str):
        py_def = _cxt_type
    elif isinstance(_cxt_type, type_def):
        py_def = _cxt_type.py_def
    elif _cxt_type == False:
        resolved = False
    else: raise NotImplementedError

    return type_def(_name, _type, py_def + array, resolved, -1, default)

def track_struct(name: str, body: list[tuple[str, str]], start: int, _cxt: context):
    members = []

    for _type, _name in body:
        # multiple definitions
        if ',' in _type:
            # get type and other definitions
            _type, *others = _type.split(' ')
            # drop trailing comma in others list 
            _names = [*[o[:-1] for o in others], _name]
            for _n in _names:
                members.append(track_struct_member(_type, _n, _cxt))
        else:
            members.append(track_struct_member(_type, _name, _cxt))

    _num_unresolved = reduce(lambda accum, n: accum + int(not n.resolved), members, 0)
    _cxt.structs[name] = struct_def(name, body, members, not bool(_num_unresolved), start)

################################
# what does the glue look like #
################################

def glue_typedef(td: type_def) -> str:
    return f'{td.name} = {td.py_def}\n\n'

def glue_enum(e: enum_def) -> str:
    rt = f'class {e.name}(IntEnum):\n'
    longest = max(*[len(m[0]) for m in e.members])
    for m in e.members:
        rt += f'{_TAB}{m[0]:<{longest}} = {m[1]}\n'
    return rt + '\n'

def glue_class_list_of_tuples(name: str, members: list[type_def], default_toggle: bool = False):
    rt = f'{_TAB}{name} = [\n'
    longest = max(*[len(m.name) + 4 for m in members]) if len(members) > 1 else 0
    for m in members:
        _f = f'("{m.name}",'
        rt += f'{_TAB * 2}{_f:<{longest}} {m.default if default_toggle else m.py_def}),\n'
    rt += f'{_TAB}]\n'
    return rt

def glue_struct(s: struct_def) -> str:
    has_defaults = reduce(lambda accum, n: accum or len(n.default) > 0, s.py_def, False)
    defaults = ''
    if has_defaults:
        default_members = [m for m in s.py_def if len(m.default)]
        defaults = '\n' + glue_class_list_of_tuples('_field_defaults_', default_members, True)
        # print(default_members)
        # defaults = f'\n{_TAB}_field_defaults_ = [\n'
        # longest_default = max(*[len(m.name) + 4 for m in default_members]) \
        #                   if len(default_members) > 1 else \
        #                   0
        
    # print(has_defaults)

    rt = f'class {s.name}({"_has_defaults" if has_defaults else "ctypes.Structure"}, _value_mixin):\n'
    rt += glue_class_list_of_tuples('_fields_', s.py_def)
    rt += f'{defaults}'
    # rt += f'\n{_TAB}_fields_ = [\n'

    # longest = max(*[len(m.name) + 4 for m in s.py_def]) if len(s.py_def) > 1 else 0
    
    # for m in s.py_def:
    #     _f = f'("{m.name}",'
    #     rt += f'{_TAB * 2}{_f:<{longest}} {m.py_def}),\n'
    
    # rt += f'{_TAB}]\n'
    return rt + '\n'

if __name__ == '__main__':
    if not stapi_v2_h.exists(): sys.exit(1)

    stapi_v2_h_raw = stapi_v2_h.read_bytes().decode("utf-8", errors="replace")
    stapi_v2_h_str = _COMMENT_RE.sub(" ", stapi_v2_h_raw)

    cxt = context()

    for match in _TYPEDEF_RE.finditer(stapi_v2_h_str):
        # TODO: remove this gaurd once generation bounds are implemented
        if 'args_st_' not in match.group('name'):
            track_typedef(match.group('type'),
                          match.group('name'),
                          match.start(),
                          cxt)

    print('\n\n\ntypedefs')
    for _types in cxt.typedefs:
        print(glue_typedef(cxt.typedefs[_types]))
        # print(_types, '\n', cxt.typedefs[_types])
    
    for match in _ENUM_RE.finditer(stapi_v2_h_str):
        # TODO: remove this gaurd once generation bounds are implemented
        if match.group('tag') != 'st_api_call':
            track_enum(match.group('underlying'),
                       match.group('tag'),
                       match.start(),
                       clean_enum_body(match.group('body')),
                       cxt)

    print('\n\n\nenums')
    for _types in cxt.enums:
        print(glue_enum(cxt.enums[_types]))
        # print(_types, '\n', cxt.enums[_types])
    
    for match in _STRUCT_HEADER_RE.finditer(stapi_v2_h_str):
        ender = _find_matching_brace(stapi_v2_h_str, match.end() - 1)
        name_match = _NAME_SEMI_RE.match(stapi_v2_h_str, ender + 1)
        # TODO: remove this gaurd once generation bounds are implemented
        if match.group('tag')[:7] != 'args_st' and match.group('kind') == 'struct':
            struct_body = clean_struct_body(stapi_v2_h_str[match.end():ender])
            track_struct(name_match.group('name'),
                         struct_body,
                         match.start(),
                         cxt)
    
    print('\n\n\nstructs')
    for _types in cxt.structs:
        if cxt.structs[_types].resolved:
            print(glue_struct(cxt.structs[_types]))
        else:
            print('\n', _types, '\n', cxt.structs[_types].resolved)
            for m in cxt.structs[_types].py_def: print(m)

    
    # for match in _RE_STAPI_V2_FUNC.finditer(stapi_v2_h_str):
    #     # print('\n', match.group('func'))
    #     clean_args = clean_stapi_v2_args(match.group('args'))
    #     # print(clean_args)
    #     print('\n', make_args_struct(match.group('func'), clean_args))
    # print('\n\n\nstapi funcs')


    print('\n\n\nextras')
    for _types in cxt.extras: print(_types, '\n', cxt.extras[_types])

    _to_list = lambda _dict: [v for v in _dict.values()]
    _all = sorted([*_to_list(cxt.typedefs),
                   *_to_list(cxt.enums),
                   *_to_list(cxt.structs),
                   *_to_list(cxt.extras)], 
                  key = lambda item: item.start)

    glue_f = open(current_dir / 'glue.py', mode='w')
    glue_f.write(GLUE_PY_HEADER)
    for _ in _all:
        if _.resolved:
            if isinstance(_, type_def):
                glue_f.write(glue_typedef(_))
            elif isinstance(_, enum_def):
                glue_f.write(glue_enum(_))
            elif isinstance(_, struct_def):
                glue_f.write(glue_struct(_))
        # print(_.start, _.name, _.resolved)
    glue_f.close()

"""



    # for match in _RE_STAPI_V2_FUNC.finditer(stapi_v2_h_str):
    #     # print('\n', match.group('func'))
    #     clean_args = clean_stapi_v2_args(match.group('args'))
    #     # print(clean_args)
    #     print('\n', make_args_struct(match.group('func'), clean_args))


"""


