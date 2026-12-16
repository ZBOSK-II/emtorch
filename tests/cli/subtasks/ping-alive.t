`ping-alive` subtask.

Documentation.

  $ emtorch subtask ping-alive
  
  ping-alive
  ==========
  
  Uses 'ping' to check if given network end point is responding (is alive).
  
  
  Arguments
  ---------
    host                     - (string) host to be checked
    timeout                  - (float) timeout to wait for any response
    interval                 - (float) interval between pings, in seconds

Execution, using the loopback interface only.

  $ touch a.bin
  $ run() {
  >   prefix=$1; shift
  >   emtorch run --config "$TESTDIR/ping-alive.toml" --output-prefix "$prefix" "$@" a.bin > /dev/null 2>&1
  > }
  $ result() { grep -h '"setups.alive": ' "$1"-*.json | sed -E 's/^ +//'; }
  $ log() { grep -hE "$2" "$1"-*.log | sed -E 's/^[0-9-]+ [0-9:,]+ //'; }

Localhost responds: the subtask succeeds after a response and the next ping.

  $ run ok
  $ result ok
  "setups.alive": "success",
  $ log ok 'setups\.alive>: (Ping|Response)'
  [    INFO](        emtorch.subtasks)<            setups.alive>: Ping
  [    INFO](        emtorch.subtasks)<            setups.alive>: Response received
  [    INFO](        emtorch.subtasks)<            setups.alive>: Ping received

The subtask waits for the next ping after a response, so a timeout shorter than the
interval ends with `timeout`.

  $ run timeout --override setups.alive.timeout=0.1
  [1]
  $ result timeout
  "setups.alive": "timeout",
  $ log timeout 'timed out'
  [ WARNING](        emtorch.subtasks)<            setups.alive>: Ping timed out

A host that cannot be resolved (`.invalid` is reserved, RFC 6761) makes `ping` fail
right away.

  $ run bad --override setups.alive.host=nonexistent.invalid
  [1]
  $ result bad
  "setups.alive": "failure",
