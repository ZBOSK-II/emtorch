Ping subtasks (`ping-alive` and `ping-stable`), using the loopback interface only.

  $ touch a.bin
  $ run() {
  >   prefix=$1; shift
  >   emtorch run --config "$TESTDIR/ping.toml" --output-prefix "$prefix" "$@" a.bin > /dev/null 2>&1
  > }
  $ results() { grep -hE '^ +"(setups\.alive|checks\.stable)": ' "$1"-*.json | sed -E 's/^ +//'; }
  $ log() { grep -hE "$2" "$1"-*.log | sed -E 's/^[0-9-]+ [0-9:,]+ //'; }

Localhost responds: both subtasks succeed.

  $ run ok
  $ results ok
  "setups.alive": "success",
  "checks.stable": "success"
  $ log ok 'setups\.alive>: (Ping|Response)'
  [    INFO](        emtorch.subtasks)<            setups.alive>: Ping
  [    INFO](        emtorch.subtasks)<            setups.alive>: Response received
  [    INFO](        emtorch.subtasks)<            setups.alive>: Ping received

`ping-alive` waits for the next ping after a response, so a timeout shorter than the
interval ends with `timeout`.

  $ run timeout --override setups.alive.timeout=0.1
  [1]
  $ results timeout
  "setups.alive": "timeout",
  "checks.stable": "success"
  $ log timeout 'timed out'
  [ WARNING](        emtorch.subtasks)<            setups.alive>: Ping timed out

A host that cannot be resolved (`.invalid` is reserved, RFC 6761) makes `ping` fail
right away: both subtasks fail.

  $ run bad --override setups.alive.host=nonexistent.invalid --override checks.stable.host=nonexistent.invalid
  [2]
  $ results bad
  "setups.alive": "failure",
  "checks.stable": "failure"
