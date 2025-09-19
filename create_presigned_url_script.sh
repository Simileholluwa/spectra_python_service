#!/bin/bash

curl -X POST "http://localhost:8000/api/presigned_url" \
  -H "Content-Type: application/json" \
  -d '{
        "files": [
          { "fileName": "test.txt", "contentType": "test/jpg" },
          { "fileName": "test.mp4", "contentType": "video/mp4" },
          { "fileName": "arts/test.mp3", "contentType": "audio/mp3" }
        ]
      }' \
  -H "accept: application/json"