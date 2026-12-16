`exec` subtask.

Documentation.

  $ emtorch subtask exec
  
  exec
  ====
  
  Executes provided program as subprocess.
  
  
  Arguments
  ---------
    program                  - ($-string) program to be executed
    args                     - (list of $-string) program arguments
    timeout                  - (float) execution timeout (default: 1.0)
    signal                   - (string) signal name to be sent to the program at the end of monitoring (default: None)
    ready_pattern            - (regex) regular expression; the subtask is considered ready (next monitoring subtask is started) once an output line matches it, instead of right after start (default: None)
    ready_timeout            - (float) time to wait for `ready_pattern` to match, in seconds; when exceeded the program is killed and the subtask results in `not_ready`; no limit when not set (default: None)
