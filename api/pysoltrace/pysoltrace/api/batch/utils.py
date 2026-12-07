from collections.abc import Callable
from pysoltrace import glue_batch

def generate_api_call(call_type: int, *args):
    assert call_type < glue_batch.st_api_call.API_CALL_COUNT, \
        f'Invalid st_api_v2 batch call ({call_type}).'

    rt = glue_batch.st_api_call_args()
    rt.type = call_type
    args_name, args_cls = rt.payload._fields_[call_type]
    rt.payload = glue_batch.st_api_call_payload(**{
        args_name: args_cls(*args)
    })
    return rt

class batcher:
    def __init__(self, adder: Callable):
        self.adder: Callable = adder