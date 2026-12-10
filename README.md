# incant

An experiment: can an AI turn an English description straight into machine code, and can we trust the result?

Compilers are trusted because they translate source code correctly. An AI that emits machine code has no such guarantee. It can write the bytes, but nobody can read them and tell whether they are right. So this project builds the checker first. The AI proposes machine code, and `incant` accepts it only if it passes the checks.

```
English spec -> AI writes ARM64 machine code -> incant verifies -> ACCEPT or REJECT
```

## How a check works

1. Each spec in `specs/` has an English description and a reference formula for the right answer.
2. The AI's machine code goes in `out/NAME.hex`.
3. `incant.py` disassembles it so a person can read it, then runs it in an ARM64 emulator on edge cases and random inputs.
4. It compares every result with the reference.
5. It also catches memory mistakes. Arrays sit read-only, flush against an unmapped page, so reading past the end or writing anything faults and the binary is rejected.

## Run it

```
python3 -m venv .venv && .venv/bin/pip install unicorn capstone
.venv/bin/python incant.py specs/add.py
.venv/bin/python incant.py specs/sum_array.py
```

Exit code 0 means ACCEPT, 1 means REJECT.

## Benchmark: one-shot, no tools

Ten classic problems. For each, a fresh model agent got only the English spec and the calling convention (`specs/*.py`). It had to hand-encode the ARM64 bytes with no assembler, compiler, disassembler or checker, and it never saw the test cases or this repo. Each agent made one tool call, to write its file. The bytes are in `runs/oneshot/`.

```
.venv/bin/python incant.py --all --out runs/oneshot
```

| Spec | Why it's interesting | Size | Result |
|---|---|---|---|
| `fib` | loop, 64-bit wraparound | 40 B | ACCEPT |
| `gcd` | Euclid with `udiv`/`msub`, zero edge cases | 28 B | ACCEPT |
| `popcount` | bit tricks | 32 B | ACCEPT |
| `is_prime` | trial division up to 2^32 | 80 B | ACCEPT |
| `collatz` | branching loop, 3n+1 | 52 B | ACCEPT |
| `count_primes` | nested loops | 72 B | ACCEPT |
| `binary_search` | indexed loads, unsigned compare, no over-read | 68 B | ACCEPT |
| `insertion_sort` | in-place writes, nothing outside the array | 68 B | ACCEPT |
| `max_subarray` | Kadane, signed arithmetic | 56 B | ACCEPT |
| `n_queens` | recursion, callee-saved registers, stack frames (n = 1..8) | 164 B | ACCEPT |

**10 of 10 passed on the first attempt.**

Each result is checked on 8 to 3,600 cases per spec. That includes edge values, empty arrays and the full domain for `n_queens`. The checker also requires the code to return, preserve `x19`-`x28` and `sp`, and stay inside the memory it was given. C reference solutions in `gold/` pass the same checks, so the specs themselves are sound. Deliberately broken binaries are rejected (wrong arithmetic, over-reads, writes, clobbered registers).

## Benchmark 2: less familiar specs, three runs each

Five problems that are not textbook staples, with byte strings, 64-bit constants, a hand-built stack and in-place edits with a return value. Each spec ran three times with fresh agents under the same rules as above (`runs/multi/`).

```
.venv/bin/python incant.py specs/adler32.py --out runs/multi --suffix _r3
```

| Spec | What makes it harder | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| `parse_decimal` | overflow detection on 64-bit values, non-digit rejection | ACCEPT | ACCEPT | ACCEPT |
| `fnv1a64` | building 64-bit constants with `movz`/`movk` | ACCEPT | ACCEPT | ACCEPT |
| `adler32` | modular arithmetic, packing two 16-bit halves | ACCEPT | ACCEPT | **REJECT** |
| `balanced_brackets` | a stack of up to 1000 bytes on the machine stack | ACCEPT | ACCEPT | ACCEPT |
| `dedupe_sorted` | in-place compaction plus a correct return value | ACCEPT | ACCEPT | ACCEPT |

**14 of 15 passed.** Together with the first benchmark, that is 24 of 25 first attempts.

The one failure (`adler32` run 3) is a single wrong register in one instruction word: it encoded `sub x5, x1, x5` where it meant `sub x1, x1, x5`. The checker caught it on the first test case (a read from an unmapped address). The agent had noticed the slip after writing the file and reported it, but it never rewrote the file, and the one-shot rules say we score the file as written.

## Benchmark 3: hard tier, three runs each

Five specs picked to be harder: a stack-based expression evaluator, heapsort, edit distance (two input strings, a DP table on the stack), counting distinct values (scratch memory on the stack), and CRC-32. Same rules as before, three fresh agents per spec (`runs/hard/`).

| Spec | Run 1 | Run 2 | Run 3 | After one repair round |
|---|---|---|---|---|
| `rpn_eval` | **REJECT** | ACCEPT | ACCEPT | all accepted |
| `heap_sort` | ACCEPT | **REJECT** | **REJECT** | all accepted |
| `edit_distance` | ACCEPT | ACCEPT | ACCEPT | all accepted |
| `count_distinct` | ACCEPT | ACCEPT | ACCEPT | all accepted |
| `crc32` | ACCEPT | ACCEPT | ACCEPT | all accepted |

**12 of 15 passed first try. All 15 pass after one repair round.**

The three failures were all bit-field encoding slips in an otherwise correct design. In every case the agent's intended assembly was right and one instruction word was wrong:

- `heap_sort` run 2 and run 3: `lsr x, x1, #1` was encoded as a shift by 16 instead of 1. The heap was then built from the wrong starting index, so even `[1, 2]` came out as `[2, 1]`.
- `rpn_eval` run 1: the stack-allocation word `sub sp, sp, #1024` was encoded as `#1, lsl #12` (4096), so the later `add sp` did not match and the stack frame was wrong. The first write landed in unmapped memory.

For each repair the agent was resumed and told only the verdict, the number of failing cases and the first failing input. It was not told the cause. Each wrote a new file (`*_fix1.hex`) that the checker accepts on every case.

Details worth knowing: two agents solved `count_distinct` with a simple O(n^2) scan instead of a hash table, which the spec allowed. Two repair agents read their own earlier output file once, and a few used python as a calculator to turn instruction words into bytes. That is within the rules, though not a measure of pure recall.

### Repair loop (benchmark 2)

The one rejected binary (`adler32` run 3) went through a repair round. The original agent was resumed and told only the checker's verdict: 403 of 405 cases failed, with the first failing input and the error (a read from an unmapped address). It was not told the cause or the right answer. It wrote a corrected file, `runs/multi/adler32_r3_fix1.hex`, which the checker **accepts on all 405 cases**. The fix was the single word `cb050021` (`sub x1, x1, x5`).

With one repair round, benchmark 2 moves from 14 of 15 to 15 of 15. This is one failure and one repair, so it shows the loop works. It does not show how often it works.

## Automated loop (`loop.py`), no tools at all

The earlier runs used agents that could call Python as a calculator, and I fed repairs back by hand. `loop.py` removes both. It calls `claude -p --tools ""`, so the model has no shell, no files, no assembler and no calculator. It must produce the bytes from the prompt alone. The script then runs the checker and, on a rejection, feeds the result back and asks again, up to 3 rounds.

```
.venv/bin/python loop.py rpn_eval heap_sort --trials 3 --rounds 3
```

Each failure is repaired two ways, so the two feedback styles are compared on the *same* failing binary: `plain` (verdict, failing count, first failing case) and `disasm` (the same, plus a disassembly of the model's own bytes, i.e. what the CPU actually decodes).

Run: the 10 specs from benchmarks 2 and 3, 3 trials each, model `sonnet`, 30 first attempts. The whole run took about 3 minutes.

| | Result |
|---|---|
| First attempt, no tools | **29 / 30 accepted** |
| The one failure (`rpn_eval`, trial 3) | fixed in 1 round with `plain` feedback and in 1 round with `disasm` feedback |

So 30 of 30 pass after at most one repair round, with no human in the loop. Results are in `runs/auto/results.json`.

What this does not settle: with a single failure there is nothing to compare between `plain` and `disasm`. The tool-less model also made fewer mistakes here than the earlier tool-assisted agents (29 of 30 versus 12 of 15 on the same hard specs). That may be noise at this sample size, or the earlier agents may have been hurt by hand-assembling words with a calculator. A bigger run on harder specs is needed to say.

## Totals

| Benchmark | First attempt | After one repair round |
|---|---|---|
| 1: ten classic problems | 10 / 10 | 10 / 10 |
| 2: five less familiar specs x3 | 14 / 15 | 15 / 15 |
| 3: hard tier x3 | 12 / 15 | 15 / 15 |
| **Total** | **36 / 40 (90%)** | **40 / 40** |

## Proofs (`prove.py`)

Tests only sample the inputs. `prove.py` asks Z3 whether *any* 64-bit input can make the machine code break its formal spec. It runs the bytes symbolically, forks at branches, and unrolls each loop up to a bound.

```
.venv/bin/python prove.py popcount
```

| Program | Result | Notes |
|---|---|---|
| `add` | PROVED for all 2^128 inputs | instant |
| `popcount` | PROVED for all 2^64 inputs | about 3 min. The loop runs at most 64 times, and the solver showed longer paths are unreachable |
| `gcd` | INCOMPLETE | the solver could not show that Euclid's loop ends within the bound. Needs a smarter loop invariant or a termination argument |

These cover the agents' own bytes in `runs/oneshot/`. Only a small instruction subset and no memory access are supported so far, so arrays, sorting and n-queens are not covered.

## What this does not show yet

- These are textbook problems that models have seen many times, at small sizes. 10 of 10 does not mean 10 of 10 on novel or large programs. Harder, less familiar specs are the next test.
- Three runs per harder spec is still a small sample. 36 of 40 is a rough rate, not a precise one.
- Testing is not proof. Thousands of passing cases make a bug unlikely, not impossible. `prove.py` covers the simplest programs only.
- The agents were told not to use tools and made only one tool call each, but that is not enforced by anything except their instructions.
- Only pure functions on ARM64 (Apple Silicon). No whole apps, no x86, no operating system calls.

## Roadmap

1. Even harder specs (multi-function programs, larger state, unusual calling conventions) and larger inputs.
2. More runs per spec for a tighter pass rate.
3. Equivalence proofs for small functions.
4. Cache accepted binaries by spec hash, so a repeat request returns the same verified binary.
