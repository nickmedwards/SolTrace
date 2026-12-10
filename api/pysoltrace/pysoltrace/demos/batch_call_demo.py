# Load the pysoltrace api from the parent directory ---
import ctypes, os, sys
sys.path.insert(1, os.path.join(sys.path[0], '../..'))

from pysoltrace import api, glue

from pysoltrace.timer import timer

t = timer()

if __name__ == '__main__':
    stapi = api()
    print('timing comparison')
    for _ in range(10):
        t.ic('NO batch')
        stapi.data.json.load('../sample.json')
        count = len(stapi.data.element)
        stapi.runner.setup(glue.st_runner_type_t.OPTIX)
        stapi.runner.run()
        stapi.runner.report()
        t.oc('NO batch')

    for _ in range(10):
        t.ic('batch')

        stapi.batch.data.json.load('../sample.json')
        rec = stapi.batch.data.element.num()
        stapi.batch.runner.setup(glue.st_runner_type_t.OPTIX)
        stapi.batch.runner.run()
        stapi.batch.runner.report()

        stapi.batch()
        pcount = ctypes.c_uint64()
        t.oc('batch')

    print(count)
    print(rec.value)
    print(t)