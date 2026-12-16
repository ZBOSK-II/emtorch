`ping-stable` subtask.

Documentation.

  $ emtorch subtask ping-stable
  
  ping-stable
  ===========
  
  Uses 'ping' to check if given network end point responds stably.
  
  
  Arguments
  ---------
    host                     - (string) host to be checked
    count                    - (int) number of pings to be sent
    interval                 - (float) interval between pings, in seconds

Execution, using the loopback interface only.

  $ touch a.bin
  $ run() {
  >   prefix=$1; shift
  >   emtorch run --config "$TESTDIR/ping-stable.toml" --output-prefix "$prefix" "$@" a.bin > /dev/null 2>&1
  > }
  $ result() { grep -h '"checks.stable": ' "$1"-*.json | sed -E 's/^ +//'; }

Localhost responds to all pings: the subtask succeeds.

  $ run ok
  $ result ok
  "checks.stable": "success"

A host that cannot be resolved (`.invalid` is reserved, RFC 6761) makes `ping` fail
right away.

  $ run bad --override checks.stable.host=nonexistent.invalid
  [1]
  $ result bad
  "checks.stable": "failure"
