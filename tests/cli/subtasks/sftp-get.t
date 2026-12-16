`sftp-get` subtask.

Documentation.

  $ emtorch subtask sftp-get
  
  sftp-get
  ========
  
  Downloads file using SFTP.
  
  
  Arguments
  ---------
    local_path               - ($-string) path to the local file used in SFTP transfer
    remote_path              - ($-string) path to the remote file used in SFTP transfer
    connection               - (host: string, port: int (22), username: string, password: string) SFTP connection config
    timeout                  - (float) operation timeout (default: 5)
