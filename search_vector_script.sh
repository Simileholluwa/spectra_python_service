#!/bin/bash

curl -X POST "http://localhost:8000/api/search_vector?content_type=video" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/C:/Users/hp/Downloads/test.mp4"
