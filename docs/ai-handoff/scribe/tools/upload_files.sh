#!/usr/bin/env bash
# POST many files to the upload URLs made by notion-create-file-upload.
#
# Input: a TSV in your scratchpad, NEVER in the repo (it holds short-lived tokens):
#   file_upload_id <TAB> token <TAB> path relative to BASE <TAB> mime type
# The token is the part after "Bearer " in the result's upload_headers.authorization.
# Use image/png, image/jpeg, or video/mp4 (create the upload with content_type
# "video/mp4" too, or the clip shows as a file link instead of a player).
#
# Usage (Git Bash):
#   bash upload_files.sh /path/to/scratchpad/uploads.tsv /c/Users/xbox/Desktop/xsphere-daq/runs/labbook_YYYYMMDD
#
# Each upload expires about 10 min after it was created: place them on the page
# (file-upload://<id>) right after this runs.
set -u
tsv=$1
base=$2
while IFS=$'\t' read -r id token rel type; do
  [ -z "${id:-}" ] && continue
  dir=$(dirname "$rel")
  name=$(basename "$rel")
  # curl from inside the folder: Git Bash's curl can't read /c/... paths in -F file=@...
  ( cd "$base/$dir" && curl -s -X POST "https://api.notion.com/v1/mcp/file_uploads/$id/send" \
      -H "authorization: Bearer $token" -F "file=@$name;type=$type" ) \
    | grep -o '"filename":"[^"]*"\|"status":"[^"]*"\|"message":"[^"]*"' | tr '\n' ' '
  echo   # expect "status":"uploaded" on every line
done < "$tsv"
