---
name: python-performance
description: >
  Load when Python code is slow or uses too much memory: finding the bottleneck, profiling CPU or allocations,
  inspecting a running or hung process, benchmarking a change, or tracking a leak. Covers the profiling procedure
  and which tool answers which question. Not for asyncio concurrency design (python-async).
sources:
  - path: .reference/skills.sh/.agents/skills/python-performance-optimization
    date: 2026-12-22
    hash: 81a1369058d4089e208104bbfc384cd73eb6b62d654bda87cf33cb97ea296ccd
---

# Python performance

Targets Python 3.14. The standard-library tools (`timeit`, `cProfile`, `pstats`, `tracemalloc`) need no install.
py-spy, memray, line_profiler, and pytest-benchmark have no version target in this project: check each tool's
documentation for the installed version. Use memray for memory; memory-profiler is unmaintained and not used here.

## Procedure

1. **State the complaint as a number**: seconds for this input, peak megabytes, requests per second.
2. **Reproduce it with a fixed input** and record the baseline. Without a baseline, an improvement cannot be shown.
3. **Profile before changing anything.** Pick the tool from the table. Never optimize from reading the code.
4. **Fix the largest cost only**, in the order under "Fixes" below.
5. **Measure again with the same command.** Keep the change only if the number moved. Then profile again: the next
   bottleneck is usually somewhere else.
6. **Keep the benchmark** as a test when the path matters, so a regression is caught.

## Which tool

| Question | Tool |
| --- | --- |
| How long does this statement take, or which of two is faster? | `timeit` |
| Which functions take the time, in a run I can start myself? | `cProfile` with `pstats` |
| Which lines take the time inside one known function? | line_profiler |
| What is a running or production process doing? Where is it stuck? | py-spy |
| Where is the time going across threads, subprocesses, or native extensions? | py-spy |
| What allocates the memory, what is the peak, what leaks? | memray |
| Which lines grew between two points, with nothing installed? | `tracemalloc` |
| Did this change make a tested path slower? | pytest-benchmark |

`cProfile` instruments every Python call but not C functions, so it slows the program and makes call-heavy Python
code look worse than it is. py-spy samples from outside the process and is safe on a live service.

## Commands

Run every tool through `uv run` so it profiles the project's interpreter and dependencies. `--with` adds a tool
for one command without changing `pyproject.toml`.

```bash
# timing: -s is setup, run once; the statement is timed
uv run python -m timeit -s "items = list(range(1000))" "999 in items"

# CPU, deterministic: write a profile, then read it sorted by cumulative time
uv run python -m cProfile -o out.prof -m <package>
uv run python -c "import pstats; pstats.Stats('out.prof').strip_dirs().sort_stats('cumulative').print_stats(20)"

# CPU, sampling: a flame graph of a new process, or a live view and a stack dump of a running one
uv run --with py-spy py-spy record -o profile.svg -- python -m <package>
uv run --with py-spy py-spy top --pid <pid>
uv run --with py-spy py-spy dump --pid <pid>

# memory: record allocations, then report
uv run --with memray memray run -o out.bin -m <package>
uv run --with memray memray flamegraph out.bin
uv run --with memray memray summary out.bin
```

- `timeit`: in code, take `min(timeit.repeat(stmt, setup, repeat=5, number=n))`. The minimum is the measurement;
  the other runs show interference. For one-off timing inside a program use `time.perf_counter()`, never
  `time.time()`.
- `pstats`: sort by `cumulative` to find the expensive call tree and by `tottime` to find the function whose own
  body is slow. `print_callers()` shows who calls a hot function.
- `cProfile.Profile()` is a context manager, for profiling one block instead of the whole program.
- py-spy `record`: `--format speedscope` writes a profile for speedscope instead of an SVG; `--native` includes
  C extension frames; `--subprocesses` follows child processes; `--gil` keeps only threads holding the GIL;
  `--idle` includes idle threads. `dump --locals` prints local variables for a hung process.
- py-spy attaches by reading another process's memory. Attaching to a PID usually needs root on Linux, and in a
  container the `SYS_PTRACE` capability (`cap_add: [SYS_PTRACE]` in Compose). Launching the program under py-spy,
  as in the `record` line above, needs neither.
- memray reports the high-water mark by default. For leaks, run the program with `PYTHONMALLOC=malloc` and report
  with `memray flamegraph --leaks out.bin`; without that variable, pooled memory shows up as leaks.
  `--native` adds C frames, `--follow-fork` tracks child processes, and `memray run --live` shows a live view.
  `memray attach <pid>` starts tracking in a running process. memray must be installed in that process's
  environment, and the same ptrace rights apply. On Python 3.14 it attaches with `sys.remote_exec()`, which needs
  the same Python minor version on both sides; otherwise it needs gdb or lldb.
- line_profiler: decorate the function with `from line_profiler import profile` and run with the environment
  variable `LINE_PROFILE=1`.
- pytest-benchmark: a test takes the `benchmark` fixture and calls `benchmark(func, *args)`. Save a baseline with
  `--benchmark-autosave`, and fail on a regression with `--benchmark-compare --benchmark-compare-fail=mean:10%`.

`tracemalloc` when no tool can be installed:

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.take_snapshot()
run_the_suspect_code()
after = tracemalloc.take_snapshot()
for stat in after.compare_to(before, "lineno")[:10]:
    print(stat)
current, peak = tracemalloc.get_traced_memory()
```

Start it earlier with `python -X tracemalloc`, or `-X tracemalloc=25` to keep 25 frames per allocation.
`sys.getsizeof` is shallow: it does not count what a container refers to, so do not use it to compare designs.

## Fixes

Apply in this order, and stop when the target number is met.

1. **Do less work.** Remove repeated calls, repeated queries, and data that is loaded and not used.
2. **Change the algorithm or data structure.** Membership tests on a `set` or `dict`, not a `list`. Build strings
   with `"".join(parts)`, not `+=` in a loop.
3. **Stream.** Iterate a file or a generator instead of building the full list when the data is read once.
4. **Cache** a pure, expensive function with `functools.lru_cache(maxsize=N)`. Bound the size. Do not put it on a
   method: the cache holds `self` and keeps every instance alive. Use `weakref.WeakValueDictionary` for a cache
   that must not keep its values alive.
5. **Shrink many small objects** with `@dataclass(slots=True)` or `__slots__`. Measure with `tracemalloc`.
6. **Vectorize** numeric loops with an array library. Confirm it ships `linux/arm64` wheels before adding it.
7. **Parallelize.** I/O-bound work: `python-async`. CPU-bound work: `concurrent.futures.ProcessPoolExecutor`. On
   Python 3.14 the default start method on Linux is `forkserver`, not `fork`: workers do not inherit module state
   set at runtime, the worker function and its arguments must be picklable, and the entry point needs
   `if __name__ == "__main__":`.
8. **Micro-optimize last**, and only a loop the profile names: bind a global or attribute to a local, inline a
   tiny function. These cost readability and gain little elsewhere.

## Database access

No database is chosen for this project, so these are driver-neutral. When a profile shows time inside the driver:

- Count the queries per operation first. A query inside a loop (N+1) is the usual cause; fetch in one query.
- Write many rows with one batched statement (`executemany` in a DB-API driver) inside one transaction, not one
  commit per row.
- Ask the database for the query plan (`EXPLAIN` in most SQL databases) and index the columns it scans for.
- Select only the columns used, and reuse connections through a pool instead of opening one per call.

## Related skills

When the task touches one of these areas, load that skill by name instead of guessing.

- `python-async` (`.claude/skills/python-async/`): load when the fix is concurrent I/O or moving blocking work
  off the event loop.
- `python-testing` (`.claude/skills/python-testing/`): load when adding the benchmark to the test suite.
- `python-uv` (`.claude/skills/python-uv/`): load when adding a profiler as a development dependency.
