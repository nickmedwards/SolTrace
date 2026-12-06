# ***THIS FILE IS GENERATED ON CMAKE BUILD FOR THE API DO NOT MODIFY IT DIRECTLY***
# To modify, see the generation script glue_factory.py.

import ctypes
from enum import IntEnum
from pysoltrace.glue import *

#########################################################################################
# the following classes are based on the arguments to batchable functions in stapi_v2.h #
#########################################################################################

class args_st_read_input_json(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("json", ctypes.c_char_p),
    ]

class args_st_read_input_json_file(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("filename", ctypes.c_char_p),
    ]

class args_st_set_simulation_parameters(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",   ctypes.c_void_p),
        ("params", ctypes.POINTER(args_simulation_parameters)),
    ]

class args_st_sim_rays(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("raycount", ctypes.c_uint64),
        ("maxcount", ctypes.c_uint64),
    ]

class args_st_sim_errors(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",              ctypes.c_void_p),
        ("include_sun_shape", ctypes.c_bool),
        ("include_optics",    ctypes.c_bool),
    ]

class args_st_sim_location(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("latitude",  ctypes.c_double),
        ("longitude", ctypes.c_double),
    ]

class args_st_sim_tolerance(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("tolerance", ctypes.c_double),
    ]

class args_st_sim_seed(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("seed", ctypes.c_uint64),
    ]

class args_st_get_simulation_parameters(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",   ctypes.c_void_p),
        ("params", ctypes.POINTER(args_simulation_parameters)),
    ]

class args_st_num_optics(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",       ctypes.c_void_p),
        ("num_optics", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_add_optical_properties_set(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("opt_set",  ctypes.POINTER(args_optical_properties_set)),
        ("front",    ctypes.POINTER(args_optical_properties_face)),
        ("back",     ctypes.POINTER(args_optical_properties_face)),
        ("optic_id", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_get_optical_properties_set(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("optic_id", ctypes.c_uint64),
        ("opt_set",  ctypes.POINTER(args_optical_properties_set)),
        ("front",    ctypes.POINTER(args_optical_properties_face)),
        ("back",     ctypes.POINTER(args_optical_properties_face)),
    ]

class args_st_delete_optic(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
    ]

class args_st_clear_optics(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
    ]

class args_st_num_elements(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",         ctypes.c_void_p),
        ("num_elements", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_add_element(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",       ctypes.c_void_p),
        ("args",       ctypes.POINTER(args_element)),
        ("opt_id",     ctypes.c_int64),
        ("geom",       ctypes.POINTER(args_geometry)),
        ("element_id", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_get_element(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",       ctypes.c_void_p),
        ("element_id", ctypes.c_uint64),
        ("args",       ctypes.POINTER(args_element)),
        ("opt_id",     ctypes.POINTER(ctypes.c_int64)),
        ("geom",       ctypes.POINTER(args_geometry)),
    ]

class args_st_get_element_area(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint64),
        ("area", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_delete_element(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
    ]

class args_st_clear_elements(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
    ]

class args_st_element_enabled(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",         ctypes.c_void_p),
        ("idx",          ctypes.c_uint32),
        ("enabled_flag", ctypes.c_bool),
    ]

class args_st_element_virtual(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",         ctypes.c_void_p),
        ("idx",          ctypes.c_uint32),
        ("virtual_flag", ctypes.c_bool),
    ]

class args_st_element_xyz(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
        ("x",    ctypes.c_double),
        ("y",    ctypes.c_double),
        ("z",    ctypes.c_double),
    ]

class args_st_element_aim(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
        ("ax",   ctypes.c_double),
        ("ay",   ctypes.c_double),
        ("az",   ctypes.c_double),
    ]

class args_st_element_zrot(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
        ("zrot", ctypes.c_double),
    ]

class args_st_element_geometry(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("idx",  ctypes.c_uint32),
        ("geom", ctypes.POINTER(args_geometry)),
    ]

class args_st_get_aperture_area(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("geom", ctypes.POINTER(args_geometry)),
        ("area", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_element_optic(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",   ctypes.c_void_p),
        ("idx",    ctypes.c_uint32),
        ("opt_id", ctypes.c_int64),
    ]

class args_st_element_group(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",  ctypes.c_void_p),
        ("idx",   ctypes.c_uint32),
        ("group", ctypes.c_int32),
    ]

class args_st_add_sun(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("args",      ctypes.POINTER(args_sun)),
        ("angle",     ctypes.POINTER(ctypes.c_double)),
        ("intensity", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_get_sun(has_defaults, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("args",      ctypes.POINTER(args_sun)),
        ("angle",     ctypes.POINTER(ctypes.POINTER(ctypes.c_double))),
        ("intensity", ctypes.POINTER(ctypes.POINTER(ctypes.c_double))),
        ("npoints",   ctypes.c_uint32),
    ]

    _field_defaults_ = [
        ("npoints", 0),
    ]

class args_st_sun_shape(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",                ctypes.c_void_p),
        ("shape",               ctypes.c_char),
        ("sigma_halfwidth_csr", ctypes.c_double),
    ]

class args_st_sun_xyz(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("x",    ctypes.c_double),
        ("y",    ctypes.c_double),
        ("z",    ctypes.c_double),
    ]

class args_st_sun_position(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("lat",  ctypes.c_double),
        ("day",  ctypes.c_double),
        ("hour", ctypes.c_double),
        ("x",    ctypes.POINTER(ctypes.c_double)),
        ("y",    ctypes.POINTER(ctypes.c_double)),
        ("z",    ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_sun_userdata(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("npoints",   ctypes.c_uint32),
        ("angle",     ctypes.POINTER(ctypes.c_double)),
        ("intensity", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_get_sun_az_zen(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",    ctypes.c_void_p),
        ("calc",    ctypes.c_int),
        ("loc",     ctypes.POINTER(args_sun_location)),
        ("dt",      ctypes.POINTER(args_sun_datetime)),
        ("azimuth", ctypes.POINTER(ctypes.c_double)),
        ("zenith",  ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_get_sun_az_el(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("calc",      ctypes.c_int),
        ("loc",       ctypes.POINTER(args_sun_location)),
        ("dt",        ctypes.POINTER(args_sun_datetime)),
        ("azimuth",   ctypes.POINTER(ctypes.c_double)),
        ("elevation", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_get_sun_vector(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",  ctypes.c_void_p),
        ("calc",  ctypes.c_int),
        ("loc",   ctypes.POINTER(args_sun_location)),
        ("dt",    ctypes.POINTER(args_sun_datetime)),
        ("sun_x", ctypes.POINTER(ctypes.c_double)),
        ("sun_y", ctypes.POINTER(ctypes.c_double)),
        ("sun_z", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_export_json_file(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("filename", ctypes.c_char_p),
    ]

class args_st_sim_setup(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",        ctypes.c_void_p),
        ("runner_type", st_runner_type_t),
        ("config",      ctypes.POINTER(args_runner_configuration)),
    ]

class args_st_sim_run_v2(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
    ]

class args_st_sim_report(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",  ctypes.c_void_p),
        ("level", ctypes.c_int),
    ]

class args_st_write_results_csv(has_defaults, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("filename",  ctypes.c_char_p),
        ("precision", ctypes.c_int),
    ]

    _field_defaults_ = [
        ("precision", 12),
    ]

class args_st_write_group_results_json(has_defaults, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("filename",  ctypes.c_char_p),
        ("precision", ctypes.c_int),
        ("indent",    ctypes.c_int),
    ]

    _field_defaults_ = [
        ("precision", 12),
        ("indent",    4),
    ]

class args_st_num_intersections(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",              ctypes.c_void_p),
        ("num_intersections", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_locations(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",  ctypes.c_void_p),
        ("loc_x", ctypes.POINTER(ctypes.c_double)),
        ("loc_y", ctypes.POINTER(ctypes.c_double)),
        ("loc_z", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_cosines(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",  ctypes.c_void_p),
        ("cos_x", ctypes.POINTER(ctypes.c_double)),
        ("cos_y", ctypes.POINTER(ctypes.c_double)),
        ("cos_z", ctypes.POINTER(ctypes.c_double)),
    ]

class args_st_elementmap(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",        ctypes.c_void_p),
        ("element_map", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_stagemap(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",      ctypes.c_void_p),
        ("stage_map", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_raynumbers(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",        ctypes.c_void_p),
        ("ray_numbers", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_sun_stats(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",     ctypes.c_void_p),
        ("width",    ctypes.POINTER(ctypes.c_double)),
        ("height",   ctypes.POINTER(ctypes.c_double)),
        ("area",     ctypes.POINTER(ctypes.c_double)),
        ("nsunrays", ctypes.POINTER(ctypes.c_uint64)),
    ]

class args_st_get_results_data(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("data", ctypes.POINTER(args_results_data)),
    ]

class args_st_num_groups(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt",       ctypes.c_void_p),
        ("num_groups", ctypes.POINTER(ctypes.c_size_t)),
    ]

class args_st_get_grouped_results_data(ctypes.Structure, value_mixin):
    _fields_ = [
        ("pcxt", ctypes.c_void_p),
        ("data", ctypes.POINTER(args_group_result)),
    ]

class st_api_call(IntEnum):
    CALL_ST_READ_INPUT_JSON            = 0
    CALL_ST_READ_INPUT_JSON_FILE       = 1
    CALL_ST_SET_SIMULATION_PARAMETERS  = 2
    CALL_ST_SIM_RAYS                   = 3
    CALL_ST_SIM_ERRORS                 = 4
    CALL_ST_SIM_LOCATION               = 5
    CALL_ST_SIM_TOLERANCE              = 6
    CALL_ST_SIM_SEED                   = 7
    CALL_ST_GET_SIMULATION_PARAMETERS  = 8
    CALL_ST_NUM_OPTICS                 = 9
    CALL_ST_ADD_OPTICAL_PROPERTIES_SET = 10
    CALL_ST_GET_OPTICAL_PROPERTIES_SET = 11
    CALL_ST_DELETE_OPTIC               = 12
    CALL_ST_CLEAR_OPTICS               = 13
    CALL_ST_NUM_ELEMENTS               = 14
    CALL_ST_ADD_ELEMENT                = 15
    CALL_ST_GET_ELEMENT                = 16
    CALL_ST_GET_ELEMENT_AREA           = 17
    CALL_ST_DELETE_ELEMENT             = 18
    CALL_ST_CLEAR_ELEMENTS             = 19
    CALL_ST_ELEMENT_ENABLED            = 20
    CALL_ST_ELEMENT_VIRTUAL            = 21
    CALL_ST_ELEMENT_XYZ                = 22
    CALL_ST_ELEMENT_AIM                = 23
    CALL_ST_ELEMENT_ZROT               = 24
    CALL_ST_ELEMENT_GEOMETRY           = 25
    CALL_ST_GET_APERTURE_AREA          = 26
    CALL_ST_ELEMENT_OPTIC              = 27
    CALL_ST_ELEMENT_GROUP              = 28
    CALL_ST_ADD_SUN                    = 29
    CALL_ST_GET_SUN                    = 30
    CALL_ST_SUN_SHAPE                  = 31
    CALL_ST_SUN_XYZ                    = 32
    CALL_ST_SUN_POSITION               = 33
    CALL_ST_SUN_USERDATA               = 34
    CALL_ST_GET_SUN_AZ_ZEN             = 35
    CALL_ST_GET_SUN_AZ_EL              = 36
    CALL_ST_GET_SUN_VECTOR             = 37
    CALL_ST_EXPORT_JSON_FILE           = 38
    CALL_ST_SIM_SETUP                  = 39
    CALL_ST_SIM_RUN_V2                 = 40
    CALL_ST_SIM_REPORT                 = 41
    CALL_ST_WRITE_RESULTS_CSV          = 42
    CALL_ST_WRITE_GROUP_RESULTS_JSON   = 43
    CALL_ST_NUM_INTERSECTIONS          = 44
    CALL_ST_LOCATIONS                  = 45
    CALL_ST_COSINES                    = 46
    CALL_ST_ELEMENTMAP                 = 47
    CALL_ST_STAGEMAP                   = 48
    CALL_ST_RAYNUMBERS                 = 49
    CALL_ST_SUN_STATS                  = 50
    CALL_ST_GET_RESULTS_DATA           = 51
    CALL_ST_NUM_GROUPS                 = 52
    CALL_ST_GET_GROUPED_RESULTS_DATA   = 53

class st_api_call_payload(ctypes.Union):
    _fields_ = [
        ("read_input_json_args",            args_st_read_input_json),
        ("read_input_json_file_args",       args_st_read_input_json_file),
        ("set_simulation_parameters_args",  args_st_set_simulation_parameters),
        ("sim_rays_args",                   args_st_sim_rays),
        ("sim_errors_args",                 args_st_sim_errors),
        ("sim_location_args",               args_st_sim_location),
        ("sim_tolerance_args",              args_st_sim_tolerance),
        ("sim_seed_args",                   args_st_sim_seed),
        ("get_simulation_parameters_args",  args_st_get_simulation_parameters),
        ("num_optics_args",                 args_st_num_optics),
        ("add_optical_properties_set_args", args_st_add_optical_properties_set),
        ("get_optical_properties_set_args", args_st_get_optical_properties_set),
        ("delete_optic_args",               args_st_delete_optic),
        ("clear_optics_args",               args_st_clear_optics),
        ("num_elements_args",               args_st_num_elements),
        ("add_element_args",                args_st_add_element),
        ("get_element_args",                args_st_get_element),
        ("get_element_area_args",           args_st_get_element_area),
        ("delete_element_args",             args_st_delete_element),
        ("clear_elements_args",             args_st_clear_elements),
        ("element_enabled_args",            args_st_element_enabled),
        ("element_virtual_args",            args_st_element_virtual),
        ("element_xyz_args",                args_st_element_xyz),
        ("element_aim_args",                args_st_element_aim),
        ("element_zrot_args",               args_st_element_zrot),
        ("element_geometry_args",           args_st_element_geometry),
        ("get_aperture_area_args",          args_st_get_aperture_area),
        ("element_optic_args",              args_st_element_optic),
        ("element_group_args",              args_st_element_group),
        ("add_sun_args",                    args_st_add_sun),
        ("get_sun_args",                    args_st_get_sun),
        ("sun_shape_args",                  args_st_sun_shape),
        ("sun_xyz_args",                    args_st_sun_xyz),
        ("sun_position_args",               args_st_sun_position),
        ("sun_userdata_args",               args_st_sun_userdata),
        ("get_sun_az_zen_args",             args_st_get_sun_az_zen),
        ("get_sun_az_el_args",              args_st_get_sun_az_el),
        ("get_sun_vector_args",             args_st_get_sun_vector),
        ("export_json_file_args",           args_st_export_json_file),
        ("sim_setup_args",                  args_st_sim_setup),
        ("sim_run_v2_args",                 args_st_sim_run_v2),
        ("sim_report_args",                 args_st_sim_report),
        ("write_results_csv_args",          args_st_write_results_csv),
        ("write_group_results_json_args",   args_st_write_group_results_json),
        ("num_intersections_args",          args_st_num_intersections),
        ("locations_args",                  args_st_locations),
        ("cosines_args",                    args_st_cosines),
        ("elementmap_args",                 args_st_elementmap),
        ("stagemap_args",                   args_st_stagemap),
        ("raynumbers_args",                 args_st_raynumbers),
        ("sun_stats_args",                  args_st_sun_stats),
        ("get_results_data_args",           args_st_get_results_data),
        ("num_groups_args",                 args_st_num_groups),
        ("get_grouped_results_data_args",   args_st_get_grouped_results_data),
    ]

class st_api_call_args(ctypes.Structure):
    _fields_ = [
        ("payload", st_api_call_payload),
        ("type",    st_api_call),
    ]

