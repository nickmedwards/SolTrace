import ctypes
from typing import Literal

from pysoltrace import glue_batch, soltrace_structs as _STS
from pysoltrace.api.batch.utils import batcher, generate_api_call

# short names
_SET = glue_batch.st_api_call.CALL_ST_SIM_SETUP
_RUN = glue_batch.st_api_call.CALL_ST_SIM_RUN_V2
_REP = glue_batch.st_api_call.CALL_ST_SIM_REPORT

############################################
# functions for SolTrace runner management #
############################################
class runner(batcher):
    def setup(self,
              runner_type: Literal[0, 1, 2],
              config: _STS.runner_configuration | None = None) -> None:
        _config = config if config != None else _STS.runner_configuration()
        return self.adder(generate_api_call(_SET,
                                            runner_type,
                                            ctypes.pointer(_config.ctype)))

    def run(self) -> None:
        return self.adder(generate_api_call(_RUN))

    def report(self, level: int = 0) -> None:
        return self.adder(generate_api_call(_REP, level))