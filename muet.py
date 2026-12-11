"""Serveur muet (TP10) : accepte les connexions sur le port 8998 mais ne repond jamais."""
import socket
import time

s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 8998))
s.listen()
print("serveur muet sur 127.0.0.1:8998", flush=True)
ouvertes = []
while True:
    conn, _ = s.accept()                       # on accepte ...
    ouvertes.append(conn)                      # ... et on garde la connexion sans rien envoyer
    time.sleep(0.01)
