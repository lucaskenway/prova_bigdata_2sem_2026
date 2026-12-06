#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if [ $# -lt 1 ]; then
echo "Erro: nome do estágio não informado." >&2
exit 1
fi
ESTAGIO="$1"
shift
case "$ESTAGIO" in
wordcount) exec python3 "$SCRIPT_DIR/src/wordcount.py" "$@" ;;
stream) exec python3 "$SCRIPT_DIR/src/stream.py" "$@" ;;
nosql) exec python3 "$SCRIPT_DIR/src/nosql.py" "$@" ;;
rdd) exec python3 "$SCRIPT_DIR/src/rdd.py" "$@" ;;
sql) exec python3 "$SCRIPT_DIR/src/sql.py" "$@" ;;
ml) exec python3 "$SCRIPT_DIR/src/ml.py" "$@" ;;
nlp) exec python3 "$SCRIPT_DIR/src/nlp.py" "$@" ;;
dw) exec python3 "$SCRIPT_DIR/src/dw.py" "$@" ;;
viz) exec python3 "$SCRIPT_DIR/src/viz.py" "$@" ;;
pipeline) exec python3 "$SCRIPT_DIR/src/pipeline.py" "$@" ;;
api) exec python3 "$SCRIPT_DIR/src/api.py" "$@" ;;
*)
echo "Erro: estágio desconhecido '$ESTAGIO'." >&2
exit 1
;;
esac