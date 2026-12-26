#!/bin/zsh
# Double-click to play HOTEL NEBELQUELL. Serves web/ to this Mac only and opens it in the browser.
# The port stays the same, because the browser keeps saved games per address.
cd "${0:A:h}/web"
PORT=8640
URL=http://localhost:$PORT/

play() { open -a "Google Chrome" $URL 2>/dev/null || open $URL }
ours() { curl -s -m 3 $URL | grep -qE '<title>(Hotel )?Nebelquell' }

if ours; then play; exit; fi
if ! python3 -c "" 2>/dev/null; then
  echo "Falta Python. Escribe esto una vez, espera a que termine y abre el juego otra vez:  xcode-select --install"
  echo "Python is missing. Run the line above once, then start the game again."; exit 1
fi

# no-cache: the browser asks for every file whether it has changed, so that an update by git pull is seen at once
python3 -c "
from http.server import *
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *args): pass
ThreadingHTTPServer(('127.0.0.1', $PORT), Handler).serve_forever()" 2>/dev/null &
SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT
trap 'exit 1' HUP INT TERM
until ours; do
  if ! kill -0 $SERVER 2>/dev/null; then
    echo "Otro programa usa el puerto $PORT. Ciérralo o reinicia el Mac, y abre el juego otra vez."
    echo "Another program uses port $PORT. Close it or restart the Mac, then start the game again."; exit 1
  fi
  sleep .2
done
play
echo "HOTEL NEBELQUELL está en marcha. Deja esta ventana abierta mientras juegas; ciérrala para terminar."
wait $SERVER
