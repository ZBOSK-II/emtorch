`echo` subtask.

Documentation.

  $ emtorch subtask echo
  
  echo
  ====
  
  Writes the provided message to the log.
  
  
  Arguments
  ---------
    message                  - ($-string) message to write to log

Execution.

  $ touch a.bin
  $ run() {
  >   prefix=$1; shift
  >   emtorch run --config "$TESTDIR/echo.toml" --output-prefix "$prefix" "$@" a.bin > /dev/null 2>&1
  > }
  $ result() { grep -h '"actions.echo": ' "$1"-*.json | sed -E 's/^ +//'; }
  $ log() { grep -hE "$2" "$1"-*.log | sed -E 's/^[0-9-]+ [0-9:,]+ //'; }

The message is written to the log, with mappings and case variables substituted.

  $ run ok
  $ result ok
  "actions.echo": "success"
  $ log ok 'actions\.echo>: hello'
  [    INFO](        emtorch.subtasks)<            actions.echo>: hello from a.bin (a.bin)

Undefined variables are left as they are and `$$` escapes the dollar sign.

  $ run undefined --override 'actions.echo.message=$UNDEFINED costs $$5'
  $ log undefined 'actions\.echo>: \$UNDEFINED'
  [    INFO](        emtorch.subtasks)<            actions.echo>: $UNDEFINED costs $5
