#!/bin/bash
set -e

host="$1"
shift
cmd="$@"

until pg_isready -h "$host" -p 5432 -U hive; do
  echo "🕐 Esperando Postgres ($host:5432)..."
  sleep 2
done

echo "✅ Postgres está pronto!"
exec $cmd