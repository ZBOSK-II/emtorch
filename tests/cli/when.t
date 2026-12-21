Subtask execution policy across test cases, configured with `when`.

  $ touch a.bin b.bin
  $ run() {
  >   prefix=$1; shift
  >   emtorch run --config "$TESTDIR/when.toml" --output-prefix "$prefix" "$@" > /dev/null 2>&1
  >   grep -hE 'Progress|Skipping' "$prefix"-*.log | sed -E 's/^[0-9-]+ [0-9:,]+ //'
  > }

`always` runs in every case, `never` in none, `once` in the first case only, and
`per-data` once for every data file, so repeated cases of the same data skip it.

  $ run aabb --repeats 2 a.bin b.bin
  [    INFO](      emtorch.experiment)<------------------------>: Progress [1/4] - a.bin[1]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](      emtorch.experiment)<------------------------>: Progress [2/4] - a.bin[2]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](        emtorch.subtasks)<         checks.per-data>: Skipping checks.per-data
  [    INFO](      emtorch.experiment)<------------------------>: Progress [3/4] - b.bin[1]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](      emtorch.experiment)<------------------------>: Progress [4/4] - b.bin[2]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](        emtorch.subtasks)<         checks.per-data>: Skipping checks.per-data

The same holds regardless of the order of repeated cases.

  $ run abab --repeats 2 --repeat-mode abab a.bin b.bin
  [    INFO](      emtorch.experiment)<------------------------>: Progress [1/4] - a.bin[1]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](      emtorch.experiment)<------------------------>: Progress [2/4] - b.bin[1]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](      emtorch.experiment)<------------------------>: Progress [3/4] - a.bin[2]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](        emtorch.subtasks)<         checks.per-data>: Skipping checks.per-data
  [    INFO](      emtorch.experiment)<------------------------>: Progress [4/4] - b.bin[2]
  [    INFO](        emtorch.subtasks)<            checks.never>: Skipping checks.never
  [    INFO](        emtorch.subtasks)<             checks.once>: Skipping checks.once
  [    INFO](        emtorch.subtasks)<         checks.per-data>: Skipping checks.per-data

Results count only executed subtasks.

  $ emtorch run --config "$TESTDIR/when.toml" --output-prefix results --repeats 2 a.bin b.bin 2>&1 | grep -A1 '^checks\.'
  checks.always:
  \tsuccess: 4 (esc)
  --
  checks.never:
  \tsuccess: 0 (esc)
  --
  checks.once:
  \tsuccess: 1 (esc)
  --
  checks.per-data:
  \tsuccess: 2 (esc)
