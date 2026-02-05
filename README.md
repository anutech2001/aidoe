# aidoe

clear data before re-test using these commands
rm -rf index/chroma
mkdir -p index/chroma

steps to test
python scripts/ingest.py
python scripts/run_test.py
