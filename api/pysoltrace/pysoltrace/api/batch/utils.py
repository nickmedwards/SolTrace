import ctypes
from collections.abc import Callable
from pysoltrace import glue_batch

_STRIDE = ctypes.sizeof(glue_batch.st_api_call_args)

# enum value -> (union field name, args class); generated once, keyed by enum, not by position
_PAYLOAD = {int(t): f for t, f in zip(glue_batch.st_api_call,
                                      glue_batch.st_api_call_payload._fields_)}

def generate_api_call(call_type: int, *args):
    assert call_type < glue_batch.st_api_call.API_CALL_COUNT, \
        f'Invalid st_api_v2 batch call ({call_type}).'

    return (call_type, args)

    # rt = glue_batch.st_api_call_args()
    # rt.type = call_type
    # args_name, args_cls = rt.payload._fields_[call_type]
    # rt.payload = glue_batch.st_api_call_payload(**{
    #     args_name: args_cls(*args)
    # })
    # return rt

def marshal(records):
    n = len(records)
    buf = (glue_batch.st_api_call_args * n)()     # one allocation, zeroed

    for i, br in enumerate(records):
        t, args = br.batch_call
        name, cls = _PAYLOAD[t]
        slot = buf[i]                             # view into buf
        slot.type = t
        cls.__init__(getattr(slot.payload, name), *args)   # fill the union member in place
    return buf

class batcher:
    def __init__(self, adder: Callable):
        self.adder: Callable = adder