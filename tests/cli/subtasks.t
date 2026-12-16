Listing available subtasks.

  $ emtorch subtasks
  Known subtasks:
  
  \tcoap-monitor (esc)
  \tcoap-send (esc)
  \techo (esc)
  \texec (esc)
  \tfile-write (esc)
  \tlogger-float-matcher (esc)
  \tlogger-int-matcher (esc)
  \tping-alive (esc)
  \tping-stable (esc)
  \tremote (esc)
  \tsftp-get (esc)
  \tsftp-put (esc)
  \tshell (esc)
  
  Type 'emtorch subtask <NAME>' to get help on the given subtask's arguments

Missing or unknown subtask name.

  $ emtorch subtask
  usage: emtorch subtask [-h] name
  emtorch subtask: error: the following arguments are required: name
  [2]

  $ emtorch subtask unknown
  ERROR: Unknown subtask type 'unknown' [UnknownSubTaskTypeError]
  [255]
