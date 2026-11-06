# A limited series stopped before first attempt

Scalar-smoke outer runner PID161222 exited **1**. All five later cases were not invoked.

Failure: `freeze.py::tool_files()` includes the directory `ivl/include` in its glob, then requires every entry to be a file. It raises before permit validation, attempt creation or any producer/native/checker command. Root-bound source/tool file hashes still match.

No attempt directory or single-use claim exists for any of the six cases. No manifest, checker-input receipt, checker-command receipt or checker-result was produced. Native cases and corrected independent acceptance: **0**.

Exact outer argv/cwd/start/exit/stdout/stderr hashes and all planned commands are in `results-handoff.json`, SHA256 `30e7f7fd4abd0461b3fc9132cc255b0206378a782e6a712c28e26762e31287e0`. End time is recorded as notification-observed, not an invented process timestamp.

No source, hardware, tool, constants or root authority changed. No retry, continuation or refreeze. Preserve the guard failure and wait for root disposition.
