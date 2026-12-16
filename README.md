Emtorch
_experiments orchestrator for embedded systems_
============================================================

When executing experiments or tests on embedded environments,
one often faces the challenge of performing multiple tasks in a
repeatable and observable manner. For example: reset board,
ensure embedded software booted, send trigger data using a
selected link, monitor peripheral state to detect changes in
behaviour, etc.

This is what **emtorch** helps to orchestrate: it runs various
tools and scripts in a specific manner, then gathers their
results for further inspection.

**emtorch** (previously known as **emfuzzer**, renamed in v2.0.0)
is developed at the Warsaw University of Technology and licensed
under the MIT License.

Installation
------------------------------------------------------------
Emtorch requires **Python 3.14 or later** and is available on PyPI.
It is recommended to install it in an isolated environment using
Python `venv`, `pipx`, or `uv`.

**Using venv:**
``` shell
python -m venv .venv
source .venv/bin/activate
pip install emtorch
```

**Using pipx:**
``` shell
pipx install emtorch
```

**Using uv:**
``` shell
uv tool install emtorch
```

**Shell completion:**
``` shell
emtorch shell-completions
```

The shell is detected from `$SHELL`. To pick one explicitly, use
`--shell` (`bash`, `zsh`, `fish`, `tcsh`, or `powershell`). The script
is installed in a per-user location: `~/.local/share/bash-completion/completions/`
for bash, `~/.config/fish/completions/` for fish, and
`~/.local/share/zsh/site-functions/` for zsh (this directory must be
added to `$fpath`). Use `--path` to choose a different destination, or
`--print` to write the script to the standard output instead, e.g.
`source <(emtorch shell-completions --print)`.

Usage
------------------------------------------------------------
To run experiments, use the `run` subcommand:

``` shell
emtorch run --config=experiment.toml test1.bin test2.bin
```

For each specified data file, steps from `experiment.toml`
will be executed and gathered results stored in a file named
`emtorch-CURRENTDATE.json`. Application logs are output to
the console and also stored in a `.log` file next to the
`.json` results file. The prefix for output files can be
modified using the `--output-prefix` option.

See `default-config.toml` in the source directory for a
comprehensive example of experiment definition (this file can
be safely used - the experiment calls `cat` on each passed
file).

To obtain complete command line documentation, call:
``` shell
emtorch --help
emtorch run --help
```

Additional options include:
- `--repeats N` - repeat each test case N times
- `--repeat-mode {aabb,abab}` - control repetition order
- `--map KEY=VALUE` - introduces template variable (see below)
- `--override KEY=VALUE` - overrides configuration setting from TOML (e.g. `actions.NAME.cmd=...`)

Quick Start
------------------------------------------------------------
Create a simple test data file:
``` shell
echo "Hello from test case" > test_data.txt
```

Create a minimal configuration file (`config.toml`):
``` toml
[delays]
between_cases = 0.2

[actions.read_data]
type = "shell"
cmd = "cat $EMTORCH_DATA_PATH"
```

Run your first experiment:
``` shell
emtorch run test_data.txt --config config.toml
```

This will execute the configuration against the test data and
output results in JSON format.

For a comprehensive configuration example, see `default-config.toml`
in the repository. 

More examples of command line usage, together with their exact
output, can be found in the
[CLI tests](https://github.com/ZBOSK-II/emtorch/tree/master/tests/cli)
(e.g. [`run.t`](https://github.com/ZBOSK-II/emtorch/blob/master/tests/cli/run.t)
or [`values.t`](https://github.com/ZBOSK-II/emtorch/blob/master/tests/cli/values.t),
using [`experiment.toml`](https://github.com/ZBOSK-II/emtorch/blob/master/tests/cli/experiment.toml)
configuration). These are [prysk](https://github.com/prysk/prysk) test files:
lines starting with `$` are commands, and the indented lines following them
are the expected output. As they are verified on every change, they always
reflect the current behaviour.

Experiment Lifecycle
------------------------------------------------------------
Each data file passed to emtorch represents a single Test Case.
For each test case, the following experiment steps are performed:

1. **Setup tasks** are executed sequentially and their results stored.
2. **Monitoring tasks** are started (run concurrently in background).
3. Delay before actions (if configured).
4. **Case actions** are performed sequentially and their results stored.
5. **Monitoring tasks** finish when actions complete, results stored.
6. **Check tasks** are executed sequentially and their results stored.
7. Delay between cases (if more test cases remain).
8. Go to step 1 for the next Test Case.

Note: Failure of setup tasks does not interrupt test case execution -
it is logged and stored in results, and subsequent steps are still
executed for later analysis.

Configuration
------------------------------------------------------------
Experiment configuration is stored in **TOML format**.

The configuration file defines four types of subtasks:
- **setups** - pre-case configuration tasks (sequential)
- **monitoring** - background observation tasks (concurrent)
- **actions** - main experiment operations (sequential)
- **checks** - post-case verification tasks (sequential)

Example configuration structure:
``` toml
[delays]
between_cases = 0.2

[setups.check_host]
type = "ping-alive"
host = "192.168.1.100"
timeout = 10
interval = 1

[actions.run_test]
type = "shell"
cmd = "cat $EMTORCH_DATA_PATH"

[actions.run_test.delays]
before = 0.5
after = 0.1

[checks.verify_host]
type = "ping-stable"
host = "192.168.1.100"
count = 3
interval = 1
```

Each element of a sequence is a `[SEQUENCE.NAME]` table, where `NAME`
is used for results identification (and must consist only of letters,
digits, `_` and `-`).
Subtasks are executed in the order of their definition in the file.
The table holds:
 * `type` - type of the subtask (see Subtasks below)
 * `delays` - (optional) delays before and after execution of the subtask
 * `when` - (optional) `always|never|once|per-data`, controls when the subtask is executed
 * `on_failure` - (optional) `proceed|skip-phase|skip-case|end-experiment`, what happens when
   the subtask fails (any result other than `success`):
   * `proceed` (default) - nothing, execution continues
   * `skip-phase` - remaining subtasks of the same sequence are skipped (in `monitoring`, no
     further monitors are started, actions still run; a monitor failing after all monitors
     started has no effect)
   * `skip-case` - all remaining subtasks of the case are skipped, checks included
   * `end-experiment` - as `skip-case`, and no further cases are executed

   Skipped subtasks are recorded as skipped (`null`) and do not consume their `when` policy.
   A failed subtask with a reaction other than `proceed` does not wait its `after` delay.
   Running subtasks are never interrupted: a monitor failing while actions run prevents only
   the following actions from starting. A monitor holds back the following monitors and actions
   only when it signals readiness (e.g. `ready_pattern`), so set it to stop the case on
   a monitor that fails to start. A monitor stopped with `signal` should exit with 0,
   as otherwise it fails and its `on_failure` applies (e.g. skipping the checks).
 * all the remaining keys are arguments of the given subtask type

To validate a configuration without executing the experiment, use
the `config-check` subcommand:

``` shell
emtorch config-check --config=experiment.toml
```

It reports all found problems (unknown keys, unknown subtask types,
invalid or missing subtask arguments, etc.) and exits with a non-zero
status when the configuration is invalid. The `--override` option is
supported as well, so the configuration of a planned `run`, including
its overrides, can be checked. Mappings (`[mappings]` and `--map`) are
used only when `$`-strings are evaluated during the experiment, so
they do not affect the validation.

Editors supporting JSON Schema in TOML files (e.g. VS Code with the
Even Better TOML extension, or any other editor using Taplo or Tombi)
can provide completion, documentation and validation of the
configuration while it is written. Generate the schema with the
`config-schema` subcommand:

``` shell
emtorch config-schema --output emtorch.schema.json
```

and point to it in the first line of the configuration file:

``` toml
#:schema ./emtorch.schema.json
```

The schema describes the subtasks installed at the moment of its
generation - generate it again after installing subtask plugins
or upgrading emtorch.

The schema expects values of their proper TOML types (e.g. numbers
for timeouts and delays). Emtorch itself is more lenient and converts
some values (e.g. a string `"1.5"` to a number), so a configuration
flagged by the editor may still be accepted by `run` and `config-check`.

Template Variables
------------------------------------------------------------
Configuration values support **$-string interpolation** using
template variables. Both `$KEYWORD` and `${KEYWORD}` syntax
are supported. Use `$$` to escape the `$` character.

Available template variables:
- `$EMTORCH_CASE_ID` - unique identifier of the current case
- `$EMTORCH_DATA_PATH` - full path to the case data file
- `$EMTORCH_DATA_FILENAME` - filename only of the case data

Additional variables can be defined in the `[mappings]` table of
the configuration file. Values must be strings:
``` toml
[mappings]
TARGET_HOST = "192.168.1.10"
```

Mappings can also be provided (or the ones from the configuration
file overridden) using `--map KEY=VALUE` argument, e.g.
`--map TARGET_HOST=10.0.0.1`.

Example usage:
``` toml
[actions.process]
type = "shell"
cmd = "process_data --input $EMTORCH_DATA_PATH --id $EMTORCH_CASE_ID"
```

Subtasks
-------------------------------------------------------------
Subtasks are the building blocks of experiments. Each subtask
has a type, name, and type-specific arguments.

**Available subtask types:**

| Subtask | Purpose |
|----------|---------|
| `echo` | Print messages to logs |
| `exec` | Execute programs with arguments |
| `shell` | Execute shell commands |
| `remote` | Execute commands on remote hosts via SSH |
| `ping-alive` | Check network connectivity (flood ping until first response) |
| `ping-stable` | Verify stable network response (all pings must succeed) |
| `sftp-get` | Download files from remote hosts |
| `sftp-put` | Upload files to remote hosts |
| `file-write` | Write content to local files |
| `logger-int-matcher` | Extract integer values from logs using regex |
| `logger-float-matcher` | Extract float values from logs using regex |
| `coap-monitor` | Monitor CoAP protocol messages |
| `coap-send` | Send CoAP protocol messages |

**For detailed subtask documentation:**
- Run `emtorch subtasks` to list all available subtasks
- Run `emtorch subtask <NAME>` to see documentation for a specific subtask


Results
------------------------------------------------------------

Results include:
  * log file containing all messages captured during the experiment
  * JSON file with experiment summary

JSON file has following items:
 * info - general experiment information, including used emtorch version, configuration etc.
 * subtask - information on all subtasks, their names and possible results
 * values - list of values that can be captured during the experiment
 * cases - results of each tests case, including results of all subtasks and captured values.


Exporting values
------------------------------------------------------------

Results can contain "values" captured during the experiment (e.g. by using subtask
`logger-int-matcher` ). To extract those into more portable format use `values` command.

For example:

``` shell
$ emtorch values emtorch-20260706-114255.json --format=text --include .\*abc
+------------+-----------+-------------+
|    Case    | Iteration | counter-abc |
+------------+-----------+-------------+
| data-1.elf |     1     |   6413174   |
| data-1.elf |     2     |   6413134   |
| data-1.elf |     3     |   6413193   |
| data-1.elf |     4     |   6413100   |
| data-1.elf |     5     |   6413099   |
+------------+-----------+-------------+
```

Development
------------------------------------------------------------
Install development dependencies with `poetry install --with dev`.
Tests are run with `poetry run pytest`, which also measures coverage
and prints a per-file report with missing lines.

To inspect coverage in more detail:

``` shell
poetry run pytest --cov-report=html      # also writes htmlcov/index.html
poetry run coverage html                 # rebuild HTML from the last run, no re-run
poetry run coverage report -m --skip-covered  # terminal: only files with gaps
poetry run pytest --no-cov               # skip coverage for quick runs
```

The HTML report highlights uncovered lines and partially taken branches.

Project Information
------------------------------------------------------------
- **License:** MIT License
- **Institution:** Warsaw University of Technology
- **GitHub:** https://github.com/ZBOSK-II/emtorch
- **Changelog:** https://github.com/ZBOSK-II/emtorch/blob/master/CHANGELOG.md
- **Previous name:** emfuzzer (renamed in v2.0.0)
