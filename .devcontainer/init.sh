#!/bin/bash
set -e

# checkout the submodules
git submodule update --init --recursive

# restore tools
dotnet tool restore

# install the npm dependencies the git hooks shell out to
for dir in . projects/dotnet/*/; do
  if [ -f "$dir/package.json" ]; then
    (cd "$dir" && npm ci)
  fi
  if [ -d "$dir/.husky" ]; then
    (cd "$dir" && dotnet husky install)
  fi
done
