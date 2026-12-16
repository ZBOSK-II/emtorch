`remote` subtask.

Documentation.

  $ emtorch subtask remote
  
  remote
  ======
  
  Executes command on remote machine connected via SSH.
  
  
  Arguments
  ---------
    connection               - (host: string, port: int (22), username: string, password: string) SSH connection configuration
    cmd                      - ($-string) command to be executed remotely
    timeout                  - (float) operation timeout (default: 5)
    signal                   - (string) signal name to be sent to the program at the end of monitoring (default: None)
    ready_pattern            - (regex) regular expression; the subtask is considered ready (next monitoring subtask is started) once an output line matches it, instead of right after start (default: None)
    ready_timeout            - (float) time to wait for `ready_pattern` to match, in seconds; when exceeded the program is killed and the subtask results in `not_ready`; no limit when not set (default: None)
