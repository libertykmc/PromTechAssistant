#!/bin/zsh
cd "${0:A:h}"
course=$(cat .course)
(for n in {1..60}; do if curl -sf http://127.0.0.1:8765/ >/dev/null; then open http://127.0.0.1:8765; break; fi; sleep 0.5; done) &
exec "$course/venv/bin/python" app.py
