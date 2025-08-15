#!/bin/bash

set -e  # Exit on error

echo "🧹 Cleaning old report (if any)..."
rm -f Reports/report.html || true

echo "🐳 Building Docker image for Behave BDD..."
docker build -t cascade-bdd .

echo "🚀 Running Behave tests inside Docker..."
docker run --rm \
  -v $(pwd):/app \
  cascade-bdd

echo "✅ Tests completed!"
echo "📄 You can open the report at: $(pwd)/Reports/report.html"
