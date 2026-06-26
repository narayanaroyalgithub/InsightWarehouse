.PHONY: install prepare etl upload-s3 load-snowflake test

install:
	pip install -r requirements.txt

prepare:
	python scripts/prepare_data.py "$(ZIP_PATH)"

etl:
	python -m etl.run_pipeline

upload-s3:
	python -m etl.run_pipeline --upload-s3

load-snowflake:
	python -m etl.run_pipeline --upload-s3 --load-snowflake

test:
	pytest
