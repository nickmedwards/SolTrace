# ***THIS FILE IS GENERATED ON CMAKE BUILD FOR THE API DO NOT MODIFY IT DIRECTLY***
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

st_uint_t = ctypes.c_uint32

st_return_t = ctypes.c_uint32

class st_return_code(IntEnum):
    SUCCESS                                      = 0
    FAILURE                                      = 1
    CANCEL                                       = 2
    CONTEXT_NOT_FOUND                            = 3
    DATA_NOT_FOUND                               = 4
    RUNNER_NOT_FOUND                             = 5
    RESULT_NOT_FOUND                             = 6
    INVALID_ARGUMENTS                            = 7
    DATA_INSERTION_FAILURE                       = 8
    DATA_VALUE_NOT_FOUND                         = 9
    RUNNER_INILIALIZE_FAILURE                    = 10
    RUNNER_NUMBER_THREADS_SEEDS_MISMATCH_FAILURE = 11
    RUNNER_SETUP_ERROR                           = 12
    RUNNER_SETUP_FAILURE                         = 13
    RUNNER_NOT_READY_TO_RUN                      = 14
    RUNNER_NOT_READY_TO_REPORT                   = 15
    RESULT_NOT_REPORTED                          = 16
    EXCEPTION                                    = 17
    UKNOWN_BATCH_API_CALL_FAILURE                = 18
    BAD_ALLOCATION                               = 19
    UKNOWN_CPP_EXCEPTION                         = 20
    WARNING_FELLBACK_FROM_EMBREE                 = 21
    WARNING_FELLBACK_FROM_OPTIX                  = 22
    WARNING_ARGUMENT_IGNORED_BY_RUNNER           = 23
    WARNING_MAX_RAYS                             = 24
    WARNING_SUN_SHAPE_IGNORED                    = 25
    WARNING_GROUP_IGNORED                        = 26
    WARNING_NOT_FOUND                            = 27
    RETURN_COUNT                                 = 28

class st_runner_type_t(IntEnum):
    NATIVE       = 0
    OPTIX        = 1
    EMBREE       = 2
    RUNNER_COUNT = 3

class st_spcm(IntEnum):
    LEGACY           = 0
    DUFFIE           = 1
    SOLPOS           = 2
    SPA_ORIGINAL     = 3
    SPA              = 4
    CALCULATOR_COUNT = 5

class st_runner_statistics(IntEnum):
    RAY_RECORDS      = 0
    GROUPED_COUNTS   = 1
    ALL              = 2
    STATISTICS_COUNT = 3

st_context_v2_t = ctypes.c_void_p

class args_simulation_parameters(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("number_of_rays",           ctypes.c_uint64),
        ("max_number_of_rays",       ctypes.c_uint64),
        ("seed",                     ctypes.c_uint64),
        ("tolerance",                ctypes.c_double),
        ("latitude",                 ctypes.c_double),
        ("longitude",                ctypes.c_double),
        ("include_sun_shape_errors", ctypes.c_bool),
        ("include_optical_errors",   ctypes.c_bool),
        ("as_power_tower",           ctypes.c_bool),
    ]

class args_optical_properties_face(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("transmissivity",          ctypes.c_double),
        ("reflectivity",            ctypes.c_double),
        ("slope_error",             ctypes.c_double),
        ("specularity_error",       ctypes.c_double),
        ("error_distribution_type", ctypes.c_char),
    ]

class args_optical_properties_set(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("name",                   ctypes.c_char_p),
        ("refraction_index_front", ctypes.c_double),
        ("refraction_index_back",  ctypes.c_double),
        ("type",                   ctypes.c_uint32),
    ]

class args_element(_has_defaults, _value_mixin):
    _fields_ = [
        ("x",            ctypes.c_double),
        ("y",            ctypes.c_double),
        ("z",            ctypes.c_double),
        ("ax",           ctypes.c_double),
        ("ay",           ctypes.c_double),
        ("az",           ctypes.c_double),
        ("zrot",         ctypes.c_double),
        ("enabled_flag", ctypes.c_bool),
        ("virtual_flag", ctypes.c_bool),
        ("group",        ctypes.c_int32),
    ]

    _field_defaults_ = [
        ("group", -1),
    ]

class args_geometry(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("a_params", ctypes.c_double * 8),
        ("s_params", ctypes.c_double * 8),
        ("ap",       ctypes.c_char),
        ("surf",     ctypes.c_char),
    ]

class args_sun(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("npoints",             ctypes.c_uint32),
        ("x",                   ctypes.c_double),
        ("y",                   ctypes.c_double),
        ("z",                   ctypes.c_double),
        ("sigma_halfwidth_csr", ctypes.c_double),
        ("shape",               ctypes.c_char),
    ]

class args_sun_location(_has_defaults, _value_mixin):
    _fields_ = [
        ("latitude",  ctypes.c_double),
        ("longitude", ctypes.c_double),
        ("timeZone",  ctypes.c_double),
        ("altitude",  ctypes.c_double),
    ]

    _field_defaults_ = [
        ("altitude", 0.0),
    ]

class args_sun_datetime(_has_defaults, _value_mixin):
    _fields_ = [
        ("year",   ctypes.c_int),
        ("month",  ctypes.c_int),
        ("day",    ctypes.c_int),
        ("hour",   ctypes.c_int),
        ("minute", ctypes.c_int),
        ("second", ctypes.c_int),
    ]

    _field_defaults_ = [
        ("hour",   12),
        ("minute", 0),
        ("second", 0),
    ]

class args_results_data(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("loc_x",       ctypes.POINTER(ctypes.c_double)),
        ("loc_y",       ctypes.POINTER(ctypes.c_double)),
        ("loc_z",       ctypes.POINTER(ctypes.c_double)),
        ("cos_x",       ctypes.POINTER(ctypes.c_double)),
        ("cos_y",       ctypes.POINTER(ctypes.c_double)),
        ("cos_z",       ctypes.POINTER(ctypes.c_double)),
        ("element_map", ctypes.POINTER(ctypes.c_uint64)),
        ("stage_map",   ctypes.POINTER(ctypes.c_uint64)),
        ("ray_numbers", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_group_result(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("absorb_previous_group",   ctypes.POINTER(ctypes.c_uint64)),
        ("reflect_previous_group",  ctypes.POINTER(ctypes.c_uint64)),
        ("transmit_previous_group", ctypes.POINTER(ctypes.c_uint64)),
        ("virtual_previous_group",  ctypes.POINTER(ctypes.c_uint64)),
        ("absorb_count",            ctypes.c_uint64),
        ("reflect_count",           ctypes.c_uint64),
        ("transmit_count",          ctypes.c_uint64),
        ("virtual_count",           ctypes.c_uint64),
        ("absorb_sun_previous",     ctypes.c_uint64),
        ("reflect_sun_previous",    ctypes.c_uint64),
        ("transmit_sun_previous",   ctypes.c_uint64),
        ("virtual_sun_previous",    ctypes.c_uint64),
        ("group_id",                ctypes.c_int32),
    ]

class empty_args(ctypes.Structure, _value_mixin):
    _fields_ = [
        ("c_cpp_compatible", ctypes.c_char),
    ]

