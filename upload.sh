#!/bin/bash

SOURCE_DIR="output-prod/Final_Output"
GCS_BUCKET="gs://bfdaf-dags-intldlsadev-catalog/"

# Upload all .py files from source directory to GCS bucket
gsutil -m cp "$SOURCE_DIR"/*/*/*.py "$GCS_BUCKET"
