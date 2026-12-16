`logger-int-matcher` subtask.

Documentation.

  $ emtorch subtask logger-int-matcher
  
  logger-int-matcher
  ==================
  
  Scans subtask logs for occurrence of integer value.
  
  
  Arguments
  ---------
    value                    - (string) name for the value to store
    pattern                  - (string) regular expression containing named group `value` used to extract the value (e.g. `prefix=(?P<value>\d+\.\d+)`)
    subtask                  - (string) subtask whose logs should be scanned
