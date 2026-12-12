import ctypes

from pysoltrace import glue_batch, timer
from pysoltrace.api.dll import context
from pysoltrace.api.utils import check_return_code, st_function
from pysoltrace.api.batch.utils import marshal, _STRIDE
from pysoltrace.api.batch.parameters import parameters
from pysoltrace.api.batch.data import data
from pysoltrace.api.batch.runner import runner
from pysoltrace.api.batch.result import result

class batch_record:
    __slots__ = ('ready', 'batch_call', '__get_res')

    def __init__(self, batch_call, get_res = None):
        self.ready = False
        self.batch_call = batch_call
        self.__get_res = get_res if get_res != None else lambda: None

    @property
    def value(self): return self.__get_res() if self.ready else None

    def __repr__(self):
        # call = glue_batch.st_api_call(self.batch_call.type)
        return f'{self.batch_call[0]} ({self.ready}): {self.value}'

class batch(context):
    __slots__ = ('parameters',
                 'data',
                 'runner',
                 'result',
                 '__called',
                 '__calls')

    def __init__(self, pdll, pcxt, live_num_intersections, live_num_groups):
        super().__init__(pdll, pcxt)

        self.parameters = parameters(self.add)
        self.data       = data(self.add)
        self.runner     = runner(self.add)
        self.result     = result(self.add, live_num_intersections, live_num_groups)

        self.__called = 0
        # TODO: speed test without the internal list, ie make __call__ take a list
        self.__calls: list[batch_record] = []

    def add(self, api_call, get_res = None):
        br = batch_record(api_call, get_res)
        self.__calls.append(br)
        return br

    def clear(self):
        self.__called = 0
        self.__calls: list[batch_record] = []

    def __call__(self, verbose = False):
        # t = timer.timer()

        # t.ic('set up')
        recs = self.__calls[self.__called:]
        n = len(recs)
        assert n > 0, "No batch calls recorded to call"
        # t.oc('set up')

        # buf, keep = marshal(recs)
        # base = ctypes.addressof(buf)
        # ptrs = (glue_batch.st_api_call_args * n)(*range(base, base + n * _STRIDE, _STRIDE))
        # t.ic('fail')
        fail = ctypes.c_uint(0)
        # t.oc('fail')

        # t.ic('batch')
        code = self._pdll.st_batch(self._pcxt, marshal(recs), n, ctypes.byref(fail), verbose)
        # t.oc('batch')
        # t.ic('code')
        check_return_code(code, fail.value + self.__called)   # absolute index, not slice-relative
        # t.oc('code')
        # t.ic('ready')
        for br in recs: br.ready = True
        # t.oc('ready')
        # t.ic('update')
        self.__called += n
        # t.oc('update')

        # names, stats, _ = t.summary()

        # for i in range(len(names)):
        #     print(names[i])
        #     print(stats[i])

        # num_calls = len(self.__calls) - self.__called
        # assert num_calls > 0, "No batch calls recorded to call"

        # callable_brs = self.__calls[self.__called:]
        # arr = lambda calls, num: (ctypes.c_void_p * num)(*[
        #     ctypes.cast(ctypes.byref(br.batch_call), ctypes.c_void_p) for br in calls
        # ])
        # fail_iteration = ctypes.c_uint(0)
        # code = self._pdll.st_batch(self._pcxt,
        #                            arr(callable_brs, num_calls),
        #                            num_calls,
        #                            ctypes.byref(fail_iteration),
        #                            verbose)
        # check_return_code(code, fail_iteration.value)
        # for br in callable_brs: br.ready = True
        # self.__called += num_calls

    def sneak(self): return self.__calls, self.__called

__all__ = ['batch', 'batch_record']

# used the following script to benchmark batch, 
# for the optix runner on my laptop 
# not batching lead to .365 sec on average
# batching lead to .404 sec on average
# using this commit to mark the furthest point i made in the batching 
# functionality if someone wants to give it another shot
# 

# """
# benchmark batch on nsttf
# """

# import os, sys, random

# sys.path.insert(1, os.path.join(sys.path[0], '..', '..'))

# from pathlib import Path
# from zoneinfo import ZoneInfo
# import numpy as np
# import matplotlib as mpl
# import matplotlib.pyplot as plt
# import pandas as pd
# from dataclasses import dataclass

# from pysoltrace import api, glue, glue_batch, math_utils
# import pysoltrace.soltrace_constants as _STC
# import pysoltrace.soltrace_structs as _STS
# import pysoltrace.soltrace_json as stJSON
# from pysoltrace import timer
# from pysoltrace.point import Point
# from pysoltrace.api.batch import batch_record
# from pysoltrace.cst_templates import ArbitraryHeliostat

# """NSTTF information"""
# DNI = 930 # [W/m^2]
# LATITUDE  = 35.962278    # [deg], NSTTF original tower latitude (approximate)
# LONGITUDE = -106.5122622 # [deg], NSTTF original tower longitude (approximate)
# TZ        = 'MST'
# TZINFO    = ZoneInfo("America/Denver")
# NSTTF_LOC = _STS.sun_location(LATITUDE, LONGITUDE, -7.0)

# """
# convert between (+x: west, +y: zenith, +z: north)
#             and (+x: east, +y: north,  +z: zenith)
# """
# CONVERT_COORDS = np.array([[-1., 0., 0.],
#                            [ 0., 0., 1.],
#                            [ 0., 1., 0.]])

# # file set up
# current_dir = Path(__file__).parent
# json_f      = current_dir / 'nsttf.json'
# data_dir    = current_dir / 'nsttf_data'
# coords_f    = data_dir / 'coordinates.csv'
# ids_f       = data_dir / 'ids.csv'
# canting_dir = data_dir / 'canting'

# ################################
# # set up optical property sets #
# ################################

# def get_receiver_optics() -> tuple[_STS.optical_properties_set, 
#                                    _STS.optical_properties_face, 
#                                    _STS.optical_properties_face]:
#     rec_set  = _STS.optical_properties_set(b'receiver',
#                                            1.1, 1.1,
#                                            _STC.optical_interaction.REFLECTION.value)   
#     rec_face = _STS.optical_properties_face(0, 0, .95, .2,
#                                             _STC.optical_error_dist.GAUSSIAN.value)
#     return rec_set, rec_face, rec_face

# def get_heliostat_optics() -> tuple[_STS.optical_properties_set, 
#                                     _STS.optical_properties_face, 
#                                     _STS.optical_properties_face]:
#     helio_set   = _STS.optical_properties_set(b'heliostat',
#                                               1.1, 1.1,
#                                               _STC.optical_interaction.REFLECTION.value)
#     helio_front = _STS.optical_properties_face(0, 0.885, 1.2, .05,
#                                                 _STC.optical_error_dist.GAUSSIAN.value)
#     helio_back  = _STS.optical_properties_face(0, 0, 1.2, .05,
#                                                 _STC.optical_error_dist.GAUSSIAN.value)
#     return helio_set, helio_front, helio_back

# def get_aperture_optics() -> tuple[_STS.optical_properties_set, 
#                                    _STS.optical_properties_face, 
#                                    _STS.optical_properties_face]:
#     ap_set   = _STS.optical_properties_set(b'aperture',
#                                            1.1, 1.1,
#                                            _STC.optical_interaction.REFLECTION.value)
#     ap_front = _STS.optical_properties_face(1, 0.5, 523.6, 0.1,
#                                             _STC.optical_error_dist.GAUSSIAN.value)
#     ap_back  = _STS.optical_properties_face(1, 0, 523.6, 0.1,
#                                             _STC.optical_error_dist.GAUSSIAN.value)
#     return ap_set, ap_front, ap_back

# def get_tower_optics() -> tuple[_STS.optical_properties_set, 
#                                 _STS.optical_properties_face, 
#                                 _STS.optical_properties_face]:
#     tower_set  = _STS.optical_properties_set(b'tower',
#                                              1.1, 1.1,
#                                              _STC.optical_interaction.REFLECTION.value)
#     tower_face = _STS.optical_properties_face(1, 0, 0.95, 0.2,
#                                               _STC.optical_error_dist.GAUSSIAN.value)

#     return tower_set, tower_face, tower_face

# def get_snout_optics() -> tuple[_STS.optical_properties_set, 
#                                 _STS.optical_properties_face, 
#                                 _STS.optical_properties_face]:
#     snout_set   = _STS.optical_properties_set(b'snout',
#                                               1.1, 1.1,
#                                               _STC.optical_interaction.REFLECTION.value)
#     snout_front = _STS.optical_properties_face(0, 0.2, 0.95, 0.2,
#                                                _STC.optical_error_dist.GAUSSIAN.value)
#     snout_back  = _STS.optical_properties_face(0, 0, 0.95, 0.2,
#                                                _STC.optical_error_dist.GAUSSIAN.value)

#     return snout_set, snout_front, snout_back

# def add_optical_property_sets(stapi: api, ) -> dict[str, 
#                                                tuple[int, tuple[_STS.optical_properties_set, 
#                                                                 _STS.optical_properties_face, 
#                                                                 _STS.optical_properties_face]]]:
#     optical_property_sets = {}

#     # TODO: make date classes genuinely expect str and the normal IntEnum -> convert on .ctype
#     rec_set, rec_face, rec_face = get_receiver_optics()
#     rec_id = stapi.data.optic.add(rec_set, rec_face, rec_face)
#     optical_property_sets['receiver'] = (rec_id, (rec_set, rec_face, rec_face))

#     helio_set, helio_front, helio_back = get_heliostat_optics()
#     helio_id = stapi.data.optic.add(helio_set, helio_front, helio_back)
#     optical_property_sets['heliostat'] = (helio_id, (helio_set, helio_front, helio_back))

#     ap_set, ap_front, ap_back = get_aperture_optics()
#     ap_id = stapi.data.optic.add(ap_set, ap_front, ap_back)
#     optical_property_sets['aperture'] = (ap_id, (ap_set, ap_front, ap_back))

#     tower_set, tower_face, tower_face = get_tower_optics()
#     tower_id = stapi.data.optic.add(tower_set, tower_face, tower_face)
#     optical_property_sets['tower'] = (tower_id, (tower_set, tower_face, tower_face))

#     snout_set, snout_front, snout_back = get_snout_optics()
#     snout_id = stapi.data.optic.add(snout_set, snout_front, snout_back)
#     optical_property_sets['snout'] = (snout_id, (snout_set, snout_front, snout_back))

#     return optical_property_sets

# def batch_add_optical_property_sets(stapi: api, ) -> dict[str, 
#                                                           tuple[int, 
#                                                                 tuple[_STS.optical_properties_set, 
#                                                                 _STS.optical_properties_face, 
#                                                                 _STS.optical_properties_face]]]:
#     optical_property_sets = {}

#     # assuming optic ids
#     rec_set, rec_face, rec_face = get_receiver_optics()
#     stapi.batch.data.optic.add(rec_set, rec_face, rec_face)
#     optical_property_sets['receiver'] = (0, (rec_set, rec_face, rec_face))

#     helio_set, helio_front, helio_back = get_heliostat_optics()
#     stapi.batch.data.optic.add(helio_set, helio_front, helio_back)
#     optical_property_sets['heliostat'] = (1, (helio_set, helio_front, helio_back))

#     ap_set, ap_front, ap_back = get_aperture_optics()
#     stapi.batch.data.optic.add(ap_set, ap_front, ap_back)
#     optical_property_sets['aperture'] = (2, (ap_set, ap_front, ap_back))

#     tower_set, tower_face, tower_face = get_tower_optics()
#     stapi.batch.data.optic.add(tower_set, tower_face, tower_face)
#     optical_property_sets['tower'] = (3, (tower_set, tower_face, tower_face))

#     snout_set, snout_front, snout_back = get_snout_optics()
#     stapi.batch.data.optic.add(snout_set, snout_front, snout_back)
#     optical_property_sets['snout'] = (4, (snout_set, snout_front, snout_back))

#     return optical_property_sets

# ################
# # set up tower #
# ################

# def get_tower_el():
#     tower_args = _STS.element([0, 0, 30.05],
#                               [0, 1, 30.05],
#                               0, True, False)
#     tower_geom = _STS.geometry([10, 60.1], 
#                                [],
#                                _STC.aperture.RECTANGLE.value, 
#                                _STC.surface.FLAT.value)
#     return tower_args, tower_geom

# def add_tower(stapi: api, optical_id: int) -> tuple[int, _STS.element]:
#     tower_args, tower_geom = get_tower_el()
#     tower_id = stapi.data.element.add(tower_args, optical_id, tower_geom)
#     return (tower_id, tower_args)

# def batch_add_tower(stapi: api, optical_id: int) -> tuple[batch_record, _STS.element]:
#     tower_args, tower_geom = get_tower_el()
#     tower_rec = stapi.batch.data.element.add(tower_args, optical_id, tower_geom)
#     return (tower_rec, tower_args)

# ########################
# # set up G3P3 receiver #
# ########################

# g3p3_stage_pos = np.array([-40, 8.5, 44.8177])
# g3p3_stage_aim = np.array([0,   122, 44.8177])
# g3p3_unstager = math_utils.get_unstager(g3p3_stage_pos, g3p3_stage_aim, 0)

# G3P3_TARGET = g3p3_unstager([0, 0, 0.662347])

# G3P3_GROUP = 0

# # reused geometries
# two_by_two = _STS.geometry([2, 2], [],
#                            _STC.aperture.RECTANGLE.value, 
#                            _STC.surface.FLAT.value)
# three_ish_by_two = _STS.geometry([3.3, 2], [],
#                                  _STC.aperture.RECTANGLE.value, 
#                                  _STC.surface.FLAT.value)
# two_by_one_ish = _STS.geometry([2, 1.75], [],
#                                _STC.aperture.RECTANGLE.value, 
#                                _STC.surface.FLAT.value)

# def get_aperture_el():
#     # aperture
#     ap_el_args = _STS.element(*G3P3_TARGET,
#                                 *g3p3_unstager([0, 1, 0.662347]),
#                                 0, True, False,
#                                 G3P3_GROUP)
#     ap_el_geom = _STS.geometry([1.32475, 1.32475], 
#                                [],
#                                _STC.aperture.RECTANGLE.value, 
#                                _STC.surface.FLAT.value)
#     return ap_el_args, ap_el_geom

# def get_tunnel_bottom_el():
#     # tunnel bottom
#     tb_el_args = _STS.element(g3p3_unstager([0, 0, 0]),
#                                 g3p3_unstager([0, 0.608432, 0.793606]),
#                                 0, True, False,
#                                 G3P3_GROUP)
#     tb_el_geom = _STS.geometry([0.662347, 0, -0.662347, 0, -1.65, -0.945053, 1.65, -0.945053], 
#                                [],
#                                _STC.aperture.IRREGULAR_QUADRILATERAL.value, 
#                                _STC.surface.FLAT.value)
#     return tb_el_args, tb_el_geom

# def get_tunnel_east_el():
#     # tunnel east
#     te_el_args = _STS.element(g3p3_unstager([0.662347, 0, 0]),
#                               g3p3_unstager([0.057569, 0.796394, 0]),
#                               0, True, False,
#                               G3P3_GROUP)
#     te_el_geom = _STS.geometry([0, 1.32475, -1.24012, 1.175, -1.24012, -0.575, 0, 0], 
#                                [],
#                                _STC.aperture.IRREGULAR_QUADRILATERAL.value, 
#                                _STC.surface.FLAT.value)
#     return te_el_args, te_el_geom

# def get_tunnel_east_el():
#     # tunnel west
#     tw_el_args = _STS.element(g3p3_unstager([-0.662347, 0, 0]),
#                               g3p3_unstager([-0.057569, 0.796394, 0]),
#                               0, True, False,
#                               G3P3_GROUP)
#     tw_el_geom = _STS.geometry([1.24012, 1.175, 0, 1.32475, 0, 0, 1.24012, -0.575], 
#                                [],
#                                _STC.aperture.IRREGULAR_QUADRILATERAL.value, 
#                                _STC.surface.FLAT.value)
#     return tw_el_args, tw_el_geom

# def get_tunnel_top_el():
#     # tunnel top
#     tt_el_args = _STS.element(g3p3_unstager([0, 0, 1.32475]),
#                               g3p3_unstager([0, 0.195795, 0.344105]),
#                               0, True, False,
#                               G3P3_GROUP)
#     tt_el_geom = _STS.geometry([0.662347, 0, -0.662347, 0, -1.65, -0.764803, 1.65, -0.764803], 
#                                [],
#                                _STC.aperture.IRREGULAR_QUADRILATERAL.value, 
#                                _STC.surface.FLAT.value)
#     return tt_el_args, tt_el_geom

# def get_shield_north_east_el():
#     # shield northeast, uses two_by_two
#     sne_el_args = _STS.element(g3p3_unstager([2.65, 0.75, 2.175]),
#                                g3p3_unstager([2.65, 1.75, 2.175]),
#                                0, True, False,
#                                G3P3_GROUP)
#     return sne_el_args, two_by_two
    
# def get_shield_north_el():
#     # shield north, uses three_ish_by_two
#     sn_el_args = _STS.element(g3p3_unstager([0, 0.75, 2.175]),
#                               g3p3_unstager([0, 1.75, 2.175]),
#                               0, True, False,
#                               G3P3_GROUP)
#     return sn_el_args, three_ish_by_two

# def get_shield_north_west_el():
#     # shield northwest, uses two_by_two
#     snw_el_args = _STS.element(g3p3_unstager([-2.65, 0.75, 2.175]),
#                                g3p3_unstager([-2.65, 1.75, 2.175]),
#                                0, True, False,
#                                G3P3_GROUP)
#     return snw_el_args, two_by_two

# def get_shield_east_el():
#     # shield east, uses two_by_one_ish
#     se_el_args = _STS.element(g3p3_unstager([2.65, 0.75, 0.375]),
#                               g3p3_unstager([2.65, 1.75, 0.245313]),
#                               0, True, False,
#                               G3P3_GROUP)
#     return se_el_args, two_by_one_ish

# def get_shield_west_el():
#     # shield west, uses two_by_one_ish
#     sw_el_args = _STS.element(g3p3_unstager([-2.65, 0.75, 0.375]),
#                               g3p3_unstager([-2.65, 1.75, 0.245313]),
#                               0, True, False,
#                               G3P3_GROUP)
#     return sw_el_args, two_by_one_ish

# def get_shield_south_east_el():
#     # shield southeast, uses two_by_two
#     sse_el_args = _STS.element(g3p3_unstager([2.65, 0.75, -1.575]),
#                                g3p3_unstager([2.65, 1.75, -1.575]),
#                                0, True, False,
#                                G3P3_GROUP)
#     return sse_el_args, two_by_two

# def get_shield_south_el():
#     # shield south, uses three_ish_by_two
#     ss_el_args = _STS.element(g3p3_unstager([0, 0.75, -1.575]),
#                               g3p3_unstager([0, 1.75, -1.575]),
#                               0, True, False,
#                               G3P3_GROUP)
#     return ss_el_args, three_ish_by_two

# def get_shield_south_west_el():
#     # shield southwest, uses two_by_two
#     ssw_el_args = _STS.element(g3p3_unstager([-2.65, 0.75, -1.575]),
#                                g3p3_unstager([-2.65, 1.75, -1.575]),
#                                0, True, False,
#                                G3P3_GROUP)
#     return ssw_el_args, two_by_two

# def add_G3P3(stapi: api, aperture_optical_id: int, snout_optical_id: int) -> dict[str, tuple[int, _STS.element]]:
#     """add G3P3 elements 
    
#     elements added:
#         aperture
#         tunnel bottom, east, west, top
#         shield northeast, north, northwest, east, west, southeast, south, southwest
#     """
#     g3p3 = {}

#     ap_el_args, ap_el_geom = get_aperture_el()
#     ap_id = stapi.data.element.add(ap_el_args, aperture_optical_id, ap_el_geom)
#     g3p3['aperture'] = (ap_id, ap_el_args)

#     tb_el_args, tb_el_geom = get_tunnel_bottom_el()
#     tb_id = stapi.data.element.add(tb_el_args, snout_optical_id, tb_el_geom)
#     g3p3['tunnel bottom'] = (tb_id, tb_el_args)

#     te_el_args, te_el_geom = get_tunnel_east_el()
#     te_id = stapi.data.element.add(te_el_args, snout_optical_id, te_el_geom)
#     g3p3['tunnel east'] = (te_id, te_el_args)

#     tw_el_args, tw_el_geom = get_tunnel_east_el()
#     tw_id = stapi.data.element.add(tw_el_args, snout_optical_id, tw_el_geom)
#     g3p3['tunnel west'] = (tw_id, tw_el_args)

#     tt_el_args, tt_el_geom = get_tunnel_top_el()
#     tt_id = stapi.data.element.add(tt_el_args, snout_optical_id, tt_el_geom)
#     g3p3['tunnel top'] = (tt_id, tt_el_args)

#     sne_el_args, sne_el_geom = get_shield_north_east_el()
#     sne_id = stapi.data.element.add(sne_el_args, snout_optical_id, sne_el_geom)
#     g3p3['shield northeast'] = (sne_id, sne_el_args)

#     sn_el_args, sn_el_geom = get_shield_north_el()
#     sn_id = stapi.data.element.add(sn_el_args, snout_optical_id, sn_el_geom)
#     g3p3['shield north'] = (sn_id, sn_el_args)

#     snw_el_args, snw_el_geom = get_shield_north_west_el()
#     snw_id = stapi.data.element.add(snw_el_args, snout_optical_id, snw_el_geom)
#     g3p3['shield northwest'] = (snw_id, snw_el_args)

#     se_el_args, se_el_geom = get_shield_east_el()
#     se_id = stapi.data.element.add(se_el_args, snout_optical_id, se_el_geom)
#     g3p3['shield east'] = (se_id, se_el_args)

#     sw_el_args, sw_el_geom = get_shield_west_el()
#     sw_id = stapi.data.element.add(sw_el_args, snout_optical_id, sw_el_geom)
#     g3p3['shield west'] = (sw_id, sw_el_args)

#     sse_el_args, sse_el_geom = get_shield_south_east_el()
#     sse_id = stapi.data.element.add(sse_el_args, snout_optical_id, sse_el_geom)
#     g3p3['shield southeast'] = (sse_id, sse_el_args)

#     ss_el_args, ss_el_geom = get_shield_south_west_el()
#     ss_id = stapi.data.element.add(ss_el_args, snout_optical_id, ss_el_geom)
#     g3p3['shield south'] = (ss_id, ss_el_args)
    
#     ssw_el_args, ssw_el_geom = get_shield_south_west_el()
#     ssw_id = stapi.data.element.add(ssw_el_args, snout_optical_id, ssw_el_geom)
#     g3p3['shield southwest'] = (ssw_id, ssw_el_args)

#     return g3p3

# def batch_add_G3P3(stapi: api, aperture_optical_id: int, snout_optical_id: int) -> dict[batch_record, tuple[int, _STS.element]]:
#     """add G3P3 elements 
    
#     elements added:
#         aperture
#         tunnel bottom, east, west, top
#         shield northeast, north, northwest, east, west, southeast, south, southwest
#     """
#     g3p3 = {}

#     ap_el_args, ap_el_geom = get_aperture_el()
#     ap_rec = stapi.batch.data.element.add(ap_el_args, aperture_optical_id, ap_el_geom)
#     g3p3['aperture'] = (ap_rec, ap_el_args)

#     tb_el_args, tb_el_geom = get_tunnel_bottom_el()
#     tb_rec = stapi.batch.data.element.add(tb_el_args, snout_optical_id, tb_el_geom)
#     g3p3['tunnel bottom'] = (tb_rec, tb_el_args)

#     te_el_args, te_el_geom = get_tunnel_east_el()
#     te_rec = stapi.batch.data.element.add(te_el_args, snout_optical_id, te_el_geom)
#     g3p3['tunnel east'] = (te_rec, te_el_args)

#     tw_el_args, tw_el_geom = get_tunnel_east_el()
#     tw_rec = stapi.batch.data.element.add(tw_el_args, snout_optical_id, tw_el_geom)
#     g3p3['tunnel west'] = (tw_rec, tw_el_args)

#     tt_el_args, tt_el_geom = get_tunnel_top_el()
#     tt_rec = stapi.batch.data.element.add(tt_el_args, snout_optical_id, tt_el_geom)
#     g3p3['tunnel top'] = (tt_rec, tt_el_args)

#     sne_el_args, sne_el_geom = get_shield_north_east_el()
#     sne_rec = stapi.batch.data.element.add(sne_el_args, snout_optical_id, sne_el_geom)
#     g3p3['shield northeast'] = (sne_rec, sne_el_args)

#     sn_el_args, sn_el_geom = get_shield_north_el()
#     sn_rec = stapi.batch.data.element.add(sn_el_args, snout_optical_id, sn_el_geom)
#     g3p3['shield north'] = (sn_rec, sn_el_args)

#     snw_el_args, snw_el_geom = get_shield_north_west_el()
#     snw_rec = stapi.batch.data.element.add(snw_el_args, snout_optical_id, snw_el_geom)
#     g3p3['shield northwest'] = (snw_rec, snw_el_args)

#     se_el_args, se_el_geom = get_shield_east_el()
#     se_rec = stapi.batch.data.element.add(se_el_args, snout_optical_id, se_el_geom)
#     g3p3['shield east'] = (se_rec, se_el_args)

#     sw_el_args, sw_el_geom = get_shield_west_el()
#     sw_rec = stapi.batch.data.element.add(sw_el_args, snout_optical_id, sw_el_geom)
#     g3p3['shield west'] = (sw_rec, sw_el_args)

#     sse_el_args, sse_el_geom = get_shield_south_east_el()
#     sse_rec = stapi.batch.data.element.add(sse_el_args, snout_optical_id, sse_el_geom)
#     g3p3['shield southeast'] = (sse_rec, sse_el_args)

#     ss_el_args, ss_el_geom = get_shield_south_west_el()
#     ss_rec = stapi.batch.data.element.add(ss_el_args, snout_optical_id, ss_el_geom)
#     g3p3['shield south'] = (ss_rec, ss_el_args)
    
#     ssw_el_args, ssw_el_geom = get_shield_south_west_el()
#     ssw_rec = stapi.batch.data.element.add(ssw_el_args, snout_optical_id, ssw_el_geom)
#     g3p3['shield southwest'] = (ssw_rec, ssw_el_args)

#     return g3p3

# # measurement plane
# # curtain

# ########################
# # Solar 1 target setup #
# ########################

# SOLAR_1_TARGET  = [5.65, 4.25, 64.54]
# target_aim      = [5.65, 100, 64.54] # looking directly north
# SOLAR_1_GROUP   = G3P3_GROUP + 1

# def get_solar_1_el():
#     # create element arguments object
#     solar_1_el_args = _STS.element(SOLAR_1_TARGET, 
#                                    target_aim,
#                                    0, True, False,
#                                    SOLAR_1_GROUP)
#     # 2x2 [m] square, flat has no parameters
#     solar_1_el_geom = _STS.geometry([2, 2], [],
#                                     _STC.aperture.RECTANGLE.value, 
#                                     _STC.surface.FLAT.value)
#     return solar_1_el_args, solar_1_el_geom

# def add_solar_1(stapi: api, optical_id: int) -> tuple[int, _STS.element]:
#     # add element arguments, including optical property id and geometry
#     solar_1_el_args, solar_1_el_geom = get_solar_1_el()
#     solar_1_id = stapi.data.element.add(solar_1_el_args, optical_id, solar_1_el_geom)
#     return (solar_1_id, solar_1_el_args)

# def batch_add_solar_1(stapi: api, optical_id: int) -> tuple[batch_record, _STS.element]:
#     solar_1_el_args, solar_1_el_geom = get_solar_1_el()
#     solar_1_rec = stapi.batch.data.element.add(solar_1_el_args, optical_id, solar_1_el_geom)
#     return (solar_1_rec, solar_1_el_args)

# # heliostat and facet information
# PED_HEIGHT = 4.02           # [m],   heliostat pedistal height
# TRACK_ERR  = 0.0005         # [rad], heliostat tracking error
# PIV_OFFSET = 0.1778         # [m],   facet pivot offset
# RECT_AP    = 1.2192         # [m],   facet side length
# PARA_SURF  = 0.0034203      # [m],   parabolic focal length
# CANT_ERR   = 0.0017         # [rad], facet canting error

# # read in and combine coords and ids
# coords_file = open(coords_f)
# ids_file = open(ids_f)

# # coordinates files has x-y as ground plane
# coord, id = coords_file.readline(), ids_file.readline()
# # first coord has weird first 3 characters
# coord = coord[3:]

# HELIOSTATS: list[ArbitraryHeliostat] = []

# HELIOSTAT_GROUP = SOLAR_1_GROUP + 1
# # TODO: add element.set_name()
# while len(coord):
#     temp = [*map(float, coord.split(','))]

#     h = ArbitraryHeliostat(id[1:-1], temp, SOLAR_1_TARGET, [0, 0, 1000], TRACK_ERR, HELIOSTAT_GROUP)

#     canting_f = canting_dir / f'{h.name}_Off_Axis_Canting_Details_TowerTop_Target.csv'

#     f = open(canting_f)
#     canting_details = np.genfromtxt(f, delimiter=',', skip_header=1)
#     canting_details = np.array([
#         canting_details[:, 0],
#         canting_details[:, 1],
#         canting_details[:, 2],
#         canting_details[:, 3] + PIV_OFFSET,
#         canting_details[:, 6],
#         canting_details[:, 7],
#         canting_details[:, 8],
#     ]).T
#     f.close()

#     h.add_facets_local(canting_details,
#                        -1,
#                        _STC.aperture.RECTANGLE.value, [RECT_AP, RECT_AP],
#                        _STC.surface.PARABOLA.value, [PARA_SURF, PARA_SURF],
#                        CANT_ERR)

#     HELIOSTATS.append(h)

#     coord, id = coords_file.readline(), ids_file.readline()

# coords_file.close()
# ids_file.close()

# def add_heliostats(stapi: api,
#                    optical_id: int,
#                    target: np.array,
#                    sun: np.array) -> dict[str, list[tuple[int, _STS.element]]]:
#     heliostats = {}
#     for h in HELIOSTATS:
#         # set optical property to heliostat
#         h.set_optical_property(optical_id)
#         # set the heliostats target (in global coordinates)
#         h.set_target_global(target)
#         # recalculate facet positions based on solar position
#         h.reaim(sun)
#         # add heliostat's facets' elements and track information
#         heliostats[h.name] = h.add(stapi)
#     return heliostats

# def batch_add_heliostats(stapi: api,
#                    optical_id: int,
#                    target: np.array,
#                    sun: np.array) -> dict[str, list[tuple[int, _STS.element]]]:
#     heliostats = {}
#     for h in HELIOSTATS:
#         # set optical property to heliostat
#         h.set_optical_property(optical_id)
#         # set the heliostats target (in global coordinates)
#         h.set_target_global(target)
#         # recalculate facet positions based on solar position
#         h.reaim(sun)
#         # batch_add heliostat's facets' elements and track information
#         heliostats[h.name] = h.batch_add(stapi)
#     return heliostats

# def make_NSTTF(stapi: api, sun_pos: np.ndarray, use_G3P3: bool = True):
#     # add optical properties to simulation data 
#     OPTICAL = add_optical_property_sets(stapi)

#     # get ids that were assigned
#     RECEIVER_OPTICAL_REF  = OPTICAL['receiver'][0]
#     HELIOSTAT_OPTICAL_REF = OPTICAL['heliostat'][0]
#     APERTURE_OPTICAL_REF  = OPTICAL['aperture'][0]
#     TOWER_OPTICAL_REF     = OPTICAL['tower'][0]
#     SNOUT_OPTICAL_REF     = OPTICAL['snout'][0]

#     return {
#         # add tower element to cast shadow
#         'tower': add_tower(stapi, TOWER_OPTICAL_REF),
#         # add heliostats aiming at G3P3 or Solar 1 based on 
#         # toggle argument, and based on solar position passed
#         **add_heliostats(stapi,
#                          HELIOSTAT_OPTICAL_REF,
#                          G3P3_TARGET if use_G3P3 else SOLAR_1_TARGET,
#                          sun_pos),
#         # add G3P3 or solar 1 elements based on toggle 
#         'G3P3': add_G3P3(stapi, APERTURE_OPTICAL_REF, SNOUT_OPTICAL_REF)
#                 if use_G3P3 else
#                 None,
#         'solar 1': add_solar_1(stapi, RECEIVER_OPTICAL_REF)
#                    if not use_G3P3 else
#                    None,
#     }

# def batch_make_NSTTF(stapi: api, sun_pos: np.ndarray, use_G3P3: bool = True):
#     # add optical properties to simulation data 
#     OPTICAL = batch_add_optical_property_sets(stapi)

#     # get ids that were assigned
#     RECEIVER_OPTICAL_REF  = OPTICAL['receiver'][0]
#     HELIOSTAT_OPTICAL_REF = OPTICAL['heliostat'][0]
#     APERTURE_OPTICAL_REF  = OPTICAL['aperture'][0]
#     TOWER_OPTICAL_REF     = OPTICAL['tower'][0]
#     SNOUT_OPTICAL_REF     = OPTICAL['snout'][0]

#     return {
#         # add tower element to cast shadow
#         'tower': batch_add_tower(stapi, TOWER_OPTICAL_REF),
#         # add heliostats aiming at G3P3 or Solar 1 based on 
#         # toggle argument, and based on solar position passed
#         **batch_add_heliostats(stapi,
#                                HELIOSTAT_OPTICAL_REF,
#                                G3P3_TARGET if use_G3P3 else SOLAR_1_TARGET,
#                                sun_pos),
#         # add G3P3 or solar 1 elements based on toggle 
#         'G3P3': batch_add_G3P3(stapi, APERTURE_OPTICAL_REF, SNOUT_OPTICAL_REF)
#                 if use_G3P3 else
#                 None,
#         'solar 1': batch_add_solar_1(stapi, RECEIVER_OPTICAL_REF)
#                    if not use_G3P3 else
#                    None,
#     }

# @dataclass
# class benchmark_case:
#     runner_type: glue.st_runner_type_t
#     dt:          _STS.sun_datetime
#     seed:        int
#     nrays:       int = 10_000
#     verbose:     bool = False

# def run_NSTTF(bc: benchmark_case):
#     stapi = api(benchmarking = True)
#     if bc.verbose: print('Initialized api')

#     sim_params = _STS.simulation_parameters(latitude       = LATITUDE,
#                                             longitude      = LONGITUDE,
#                                             seed           = bc.seed,
#                                             number_of_rays = bc.nrays)
#     stapi.parameters.set(sim_params)
#     if bc.verbose: print(f'Set simulation parameters:\n{sim_params}')

#     calc = glue.st_spcm.SPA
#     sun_pos = 1000 * stapi.data.sun.vector(calc, NSTTF_LOC, bc.dt)
#     buie = _STS.sun(*sun_pos, .05, _STC.sun_shape.BUIE_CSR.value)
#     stapi.data.sun.add(buie)
#     if bc.verbose: print(f'Added sun: {buie}')

#     NSTTF = make_NSTTF(stapi, sun_pos, False)
#     if bc.verbose: print('Added NSTTF geometry')

#     config = _STS.runner_configuration()
#     stapi.runner.setup(bc.runner_type, config)

#     if bc.verbose: print(f'Running {bc.runner_type.name.title()} simulation...')
#     stapi.runner.run()
#     stapi.runner.report()

#     if bc.verbose: print(f'Simulated {len(stapi.result)} intersections.')

#     results = pd.DataFrame(stapi.result.get())

#     rec_filter     = results['element_map'][1:] == NSTTF['solar 1'][0]
#     not_sun_filter = results['element_map'][:-1] != 18446744073709551615
#     hit_filter     = rec_filter & not_sun_filter
#     hits           = results[hit_filter]

#     # return if heliostats hit target
#     return len(hits)

# def batch_run_NSTTF(bc: benchmark_case):
#     stapi = api(benchmarking = True)
#     if bc.verbose: print('Initialized api')

#     sim_params = _STS.simulation_parameters(latitude        = LATITUDE,
#                                             longitude       = LONGITUDE,
#                                             seed            = bc.seed,
#                                             number_of_rays  = bc.nrays)
#     stapi.batch.parameters.set(sim_params)
#     if bc.verbose: print(f'Batch set simulation parameters:\n{sim_params}')

#     calc = glue.st_spcm.SPA
#     # skip batching sun vector because needed beforehand
#     sun_pos = 1000 * stapi.data.sun.vector(calc, NSTTF_LOC, bc.dt)
#     buie = _STS.sun(*sun_pos, .05, _STC.sun_shape.BUIE_CSR.value)
#     stapi.batch.data.sun.add(buie)
#     if bc.verbose: print(f'Batch added sun: {buie}')

#     NSTTF = batch_make_NSTTF(stapi, sun_pos, False)
#     if bc.verbose: print('Batch added NSTTF geometry')

#     config = _STS.runner_configuration()
#     stapi.batch.runner.setup(bc.runner_type, config)

#     if bc.verbose: print(f'Batched running {bc.runner_type.name.title()} simulation...')
#     stapi.batch.runner.run()
#     stapi.batch.runner.report()

#     stapi.batch()

#     if bc.verbose: print(f'Simulated {len(stapi.result)} intersections.')

#     results = pd.DataFrame(stapi.result.get())

#     if bc.verbose: print(NSTTF['solar 1'][0])

#     rec_filter     = results['element_map'][1:] == NSTTF['solar 1'][0].value
#     not_sun_filter = results['element_map'][:-1] != 18446744073709551615
#     hit_filter     = rec_filter & not_sun_filter
#     hits           = results[hit_filter]

#     # return if heliostats hit target
#     return len(hits)

# def run_benchmark_cases(num_cases:   int,
#                         runner_type: glue.st_runner_type_t,
#                         dt:          _STS.sun_datetime):
#     if runner_type == glue.st_runner_type_t.OPTIX:
#         # warm up gpu
#         run_NSTTF(benchmark_case(runner_type, dt, 123))
    
#     # set up seeds for these cases
#     start = random.randint(1,int(1e4))
#     adder = random.randint(1,int(1e3))
#     seeds = [start + adder * i for i in range(num_cases)]

#     cases = [benchmark_case(runner_type, dt, s) for s in seeds]

#     t = timer.timer()

#     for c in cases:
#         t.ic('not batch')
#         run_NSTTF(c)
#         t.oc('not batch')
        
#         t.ic('batch')
#         batch_run_NSTTF(c)
#         t.oc('batch')
    
#     return t.summary()

# if __name__ == '__main__':
#     print(run_benchmark_cases(10,
#                               glue.st_runner_type_t.NATIVE,
#                               _STS.sun_datetime(2025, 6, 20, 12)))

#     # _case = benchmark_case(glue.st_runner_type_t.OPTIX,
#     #                        _STS.sun_datetime(2025, 6, 20, 12),
#     #                        123)
#     # # runner_type = glue.st_runner_type_t.OPTIX
#     # # dt          = _STS.sun_datetime(2025, 6, 20, 12)
#     # t = timer.timer()

#     # run_NSTTF(_case)
#     # for _ in range(10):
#     #     t.ic('not batch')
#     #     run_NSTTF(_case)
#     #     t.oc('not batch')
        
#     #     t.ic('batch')
#     #     batch_run_NSTTF(_case)
#     #     t.oc('batch')
#     # print(t.summary())


# profiling code


# import cProfile, os, sys, pstats
# import pandas as pd

# sys.path.insert(1, os.path.join(sys.path[0], '..', '..'))

# from pysoltrace import glue, soltrace_structs as _STS, api, soltrace_constants as _STC
# from batch_benchmark import run_NSTTF, batch_run_NSTTF, benchmark_case, LATITUDE, LONGITUDE, NSTTF_LOC, batch_make_NSTTF

# def profile_batch_run_NSTTF(bc: benchmark_case):
#     stapi = api(benchmarking = True)
#     if bc.verbose: print('Initialized api')

#     sim_params = _STS.simulation_parameters(latitude        = LATITUDE,
#                                             longitude       = LONGITUDE,
#                                             seed            = bc.seed,
#                                             number_of_rays  = bc.nrays)
#     stapi.batch.parameters.set(sim_params)
#     if bc.verbose: print(f'Batch set simulation parameters:\n{sim_params}')

#     calc = glue.st_spcm.SPA
#     # skip batching sun vector because needed beforehand
#     sun_pos = 1000 * stapi.data.sun.vector(calc, NSTTF_LOC, bc.dt)
#     buie = _STS.sun(*sun_pos, .05, _STC.sun_shape.BUIE_CSR.value)
#     stapi.batch.data.sun.add(buie)
#     if bc.verbose: print(f'Batch added sun: {buie}')

#     NSTTF = batch_make_NSTTF(stapi, sun_pos, False)
#     if bc.verbose: print('Batch added NSTTF geometry')

#     config = _STS.runner_configuration()
#     stapi.batch.runner.setup(bc.runner_type, config)

#     if bc.verbose: print(f'Batched running {bc.runner_type.name.title()} simulation...')
#     stapi.batch.runner.run()
#     stapi.batch.runner.report()

#     with cProfile.Profile() as batch_pr:
#         stapi.batch()

#     if bc.verbose: print(f'Simulated {len(stapi.result)} intersections.')

#     results = pd.DataFrame(stapi.result.get())

#     if bc.verbose: print(NSTTF['solar 1'][0])

#     rec_filter     = results['element_map'][1:] == NSTTF['solar 1'][0].value
#     not_sun_filter = results['element_map'][:-1] != 18446744073709551615
#     hit_filter     = rec_filter & not_sun_filter
#     hits           = results[hit_filter]

#     return pstats.Stats(batch_pr), len(hits)

# bc = benchmark_case(glue.st_runner_type_t.OPTIX,
#                     _STS.sun_datetime(2025, 6, 20, 12),
#                     123)

# # warm up
# run_NSTTF(bc)

# # print('\n\n\n\n normal run')
# # with cProfile.Profile() as normal_pr:
# #     run_NSTTF(bc)

# # stats = pstats.Stats(normal_pr)
# # stats.strip_dirs().sort_stats(pstats.SortKey.TIME).print_stats(.1)

# # print('\n\n\n\n batch run')
# # with cProfile.Profile() as batch_pr:
# #     batch_run_NSTTF(bc)

# # stats = pstats.Stats(batch_pr)
# stats, _ = profile_batch_run_NSTTF(bc)
# stats.strip_dirs().sort_stats(pstats.SortKey.TIME).print_stats()