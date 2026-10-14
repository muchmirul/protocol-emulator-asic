# Python version provenance

## Finding

The discrepancy is a **build-time banner, not a different runtime interpreter**. Cocotb 2.0.1's native `libcocotb.so` was compiled against Python 3.11.9 headers. Its `gpi_embed.cpp:93` logs the compile-time `PY_VERSION` macro, not `Py_GetVersion()`. The same simulator process that emits “Using Python 3.11.9” reports runtime `sys.version` and `Py_GetVersion()` as **3.11.16**, with the uv-managed 3.11.16 `libpython` loaded.

This is a compile-header/runtime patch-version difference within Python 3.11. It does not establish any dependency or ABI failure. No dependencies, design constants, or repository files were changed. The probe uses the existing compiled simulator artifact and exits before cocotb tests or waveform output; it is not a test/signoff run. Probe files are under `/tmp` only. This directly verifies the current environment; old logs alone do not prove the runtime used at their original timestamps.

## Commands and observed output

All commands run from `/home/dev/protocol-emulator-asic` through `scripts/run-tool.sh`.

### Project interpreter

```sh
scripts/run-tool.sh python -c 'import sys, sysconfig, cocotb; print("sys.executable:", sys.executable); print("sys.version:", sys.version); print("sysconfig LDVERSION:", sysconfig.get_config_var("LDVERSION")); print("cocotb.__version__:", cocotb.__version__); print("cocotb.__file__:", cocotb.__file__)'
```

```text
sys.executable: /home/dev/protocol-emulator-asic/.venv/bin/python
sys.version: 3.11.16 (main, Sep  1 2026, 14:18:37) [Clang 22.1.3 ]
sysconfig LDVERSION: 3.11
cocotb.__version__: 2.0.1
cocotb.__file__: /home/dev/protocol-emulator-asic/.venv/lib/python3.11/site-packages/cocotb/__init__.py
```

### Runtime libpython discovery

```sh
scripts/run-tool.sh cocotb-config --libpython
```

```text
/home/dev/.local/share/uv/python/cpython-3.11.16-linux-x86_64-gnu/lib/libpython3.11.so.1.0
```

### Banner implementation

Retrieved the exact release's upstream source (the installed wheel does not include `gpi_embed.cpp`):

```sh
scripts/run-tool.sh python -c 'import urllib.request; u="https://raw.githubusercontent.com/cocotb/cocotb/v2.0.1/src/cocotb/share/lib/embed/gpi_embed.cpp"; print("SOURCE_URL:",u); print(urllib.request.urlopen(u).read().decode())'
```

Relevant source output, file line numbers:

```cpp
88:     if (get_interpreter_path(interpreter_path, sizeof(interpreter_path))) {
89:         // LCOV_EXCL_START
90:         return;
91:         // LCOV_EXCL_STOP
92:     }
93:     LOG_INFO("Using Python %s interpreter at %ls", PY_VERSION,
94:              interpreter_path);
95: 
```

URL: https://raw.githubusercontent.com/cocotb/cocotb/v2.0.1/src/cocotb/share/lib/embed/gpi_embed.cpp

### Installed native library strings

```sh
scripts/run-tool.sh strings /home/dev/protocol-emulator-asic/.venv/lib/python3.11/site-packages/cocotb/libs/libcocotb.so
```

Relevant output selected for `3.11.9` or `Using Python`:

```text
Using Python %s interpreter at %ls
3.11.9
/opt/_internal/cpython-3.11.9/include/python3.11
/opt/_internal/cpython-3.11.9/include/python3.11/cpython
/opt/_internal/cpython-3.11.9/include/python3.11
```

### Same-process runtime probe

Created `/tmp/js-challenge-python-provenance/provenance_probe.py` (not a repository file):

```python
import ctypes
import os
import sys

def report(argv):
    print("embedded sys.executable:", sys.executable, flush=True)
    print("embedded sys.version:", sys.version, flush=True)
    api = ctypes.pythonapi.Py_GetVersion
    api.restype = ctypes.c_char_p
    print("embedded Py_GetVersion:", api().decode(), flush=True)
    for line in open("/proc/self/maps"):
        if "libpython" in line and "r-xp" in line:
            print("loaded libpython:", line.strip(), flush=True)
    os._exit(0)
```

```sh
scripts/run-tool.sh env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/js-challenge-python-provenance PYGPI_PYTHON_BIN=/home/dev/protocol-emulator-asic/.venv/bin/python LIBPYTHON_LOC=/home/dev/.local/share/uv/python/cpython-3.11.16-linux-x86_64-gnu/lib/libpython3.11.so.1.0 PYGPI_USERS=provenance_probe:report vvp -M /home/dev/protocol-emulator-asic/.venv/lib/python3.11/site-packages/cocotb/libs -m libcocotbvpi_icarus /home/dev/protocol-emulator-asic/test/sim_build/js-challenge/sim.vvp
```

Exit code: 0.

```text
-.--ns INFO     gpi                                ..mbed/gpi_embed.cpp:93   in _embed_init_python              Using Python 3.11.9 interpreter at /home/dev/protocol-emulator-asic/.venv/bin/python
     -.--ns INFO     gpi                                ../gpi/GpiCommon.cpp:79   in gpi_print_registered_impl       VPI registered
embedded sys.executable: /home/dev/protocol-emulator-asic/.venv/bin/python
embedded sys.version: 3.11.16 (main, Sep  1 2026, 14:18:37) [Clang 22.1.3 ]
embedded Py_GetVersion: 3.11.16 (main, Sep  1 2026, 14:18:37) [Clang 22.1.3 ]
loaded libpython: 7a0d2c3e2000-7a0d2ce35000 r-xp 001e2000 08:03 3049314                    /home/dev/.local/share/uv/python/cpython-3.11.16-linux-x86_64-gnu/lib/libpython3.11.so.1.0
```

The banner and runtime measurements above come from a single `vvp` process. `PYGPI_USERS` replaces normal cocotb startup with the read-only probe; `PYTHONDONTWRITEBYTECODE=1` prevents Python cache writes. `LIBPYTHON_LOC` is the actual result of `cocotb-config --libpython`, not an assumed library path.
