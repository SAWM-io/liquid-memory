#!/usr/bin/env bash
# For an isolated, disposable Linux CI runner with Docker and free loopback ports.
set -euo pipefail
umask 077
folder=$(mktemp -d)
pg=""
mongo=""
cleanup() {
  if [[ -n "$pg" ]]; then docker rm -f "$pg" >/dev/null || true; fi
  if [[ -n "$mongo" ]]; then docker rm -f "$mongo" >/dev/null || true; fi
  rm -f "$folder"/{sqlite,postgres,mongo}.json
  rmdir "$folder"
}
trap cleanup EXIT
export POSTGRES_PASSWORD
POSTGRES_PASSWORD=$(openssl rand -hex 24)
pg=$(docker run -d --rm -p 127.0.0.1:15432:5432 -e POSTGRES_PASSWORD -e POSTGRES_DB=recovery postgres:17)
mongo=$(docker run -d --rm -p 127.0.0.1:27017:27017 mongo:8.0 --replSet rs0 --bind_ip_all)
ready() {
  for attempt in {1..60}; do
    if "$@" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo 'Database startup timed out' >&2
  return 1
}
ready docker exec "$pg" pg_isready -h 127.0.0.1 -U postgres -d recovery
ready docker exec "$mongo" mongosh --quiet --eval 'db.adminCommand({ping:1})'
docker exec "$mongo" mongosh --quiet --eval 'rs.initiate({_id:"rs0", members:[{_id:0,host:"127.0.0.1:27017"}]})'
ready docker exec "$mongo" mongosh --quiet --eval 'quit(db.hello().isWritablePrimary ? 0 : 1)'
export LIQUID_POSTGRES_DSN="postgresql://postgres:$POSTGRES_PASSWORD@127.0.0.1:15432/recovery"
unset POSTGRES_PASSWORD
export LIQUID_MONGO_URI='mongodb://127.0.0.1:27017/recovery?replicaSet=rs0&directConnection=true'
python -m unittest discover -s tests -p test_stores.py -v
for backend in sqlite postgres mongo; do
  python check_recovery.py "$backend" --out "$folder/$backend.json"
  python verify_recovery.py "$folder/$backend.json"
done
