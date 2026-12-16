`file-write` subtask.

Documentation.

  $ emtorch subtask file-write
  
  file-write
  ==========
  
  Writes specified contents to a selected file.
  
  
  Arguments
  ---------
    path                     - ($-string) path to the file to save
    append                   - (boolean) append to the file if true, overwrite it otherwise (default: False)
    contents                 - ($-string) contents of the file to write
    encoding                 - (string) encoding of the file (default: utf-8)
