import socket

def start_server():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    host = "127.0.0.1"
    port = 5001

    server_socket.bind((host, port))
    server_socket.listen(1)
    print("Servidor escuchando en 127.0.0.1:5001...")

    conn, addr = server_socket.accept()
    print("Cliente conectado:", addr)

    while True:
        data = conn.recv(1024)
        if not data:
            break

        msg = data.decode()
        print("Cliente dice:", msg)

        # Respuesta continua
        respuesta = f"Servidor recibió: {msg}"
        conn.send(respuesta.encode())

    conn.close()

if __name__ == "__main__":
    start_server()
