#!/bin/sh
# Packages the API for Lambda (Python 3.14, arm64, Amazon Linux 2023) into build/api.
set -eu
cd "$(dirname "$0")/.."
rm -rf build/api
mkdir -p build/api/data
(cd apps/api && uv export --quiet --frozen --no-dev --no-hashes --no-emit-project -o ../../build/requirements.txt)
uv pip install --quiet -r build/requirements.txt --target build/api \
  --python-platform aarch64-manylinux_2_28 --python-version 3.14 --only-binary :all:
cp -R apps/api/app build/api/app
cp -R data/seed build/api/data/seed
cp infra/run.sh build/api/run.sh
find build/api -name "__pycache__" -type d -prune -exec rm -rf {} +
echo "built build/api ($(du -sh build/api | cut -f1))"
