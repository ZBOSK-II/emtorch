`sftp-put` subtask.

Documentation.

  $ emtorch subtask sftp-put
  
  sftp-put
  ========
  
  Uploads file using SFTP.
  
  
  Arguments
  ---------
    local_path               - ($-string) path to the local file used in SFTP transfer
    remote_path              - ($-string) path to the remote file used in SFTP transfer
    connection               - (host: string, port: int (22), username: string, password: string) SFTP connection config
    timeout                  - (float) operation timeout (default: 5)
