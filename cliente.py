import flet as ft
import socket
import threading

HOST = "127.0.0.1"
PORT = 5001

def main(page: ft.Page):
    page.title = "Cliente de Socket"
    page.window.min_width = 500
    page.window.min_height = 400

    # Estado
    conectado = False
    client_socket = None

    # Widgets dinámicos
    estado_icon = ft.Icon(ft.Icons.CIRCLE, color=ft.Colors.RED)
    estado_text = ft.Text("Desconectado", color=ft.Colors.RED)

    chat = ft.Column(expand=True, scroll="auto")
    input_msg = ft.TextField(
        label="Mensaje al servidor",
        border_width=1,
        border_radius=20,
        expand=1,
        disabled=True
    )

    # -------------------------------
    #  Desconectar correctamente
    # -------------------------------
    def desconectar():
        nonlocal conectado, client_socket

        if client_socket:
            try:
                client_socket.shutdown(socket.SHUT_RDWR)
            except:
                pass
            try:
                client_socket.close()
            except:
                pass

        conectado = False
        client_socket = None

        estado_icon.color = ft.Colors.RED
        estado_text.value = "Desconectado"
        estado_text.color = ft.Colors.RED
        input_msg.disabled = True
        page.update()

    # -------------------------------
    #  Conectar al servidor
    # -------------------------------
    def conectar():
        nonlocal conectado, client_socket

        # Si ya estaba conectado, cerramos primero
        if conectado:
            desconectar()

        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((HOST, PORT))

            conectado = True
            estado_icon.color = ft.Colors.GREEN
            estado_text.value = "Conectado"
            estado_text.color = ft.Colors.GREEN
            input_msg.disabled = False
            page.update()

            # Lanzar hilo receptor
            hilo = threading.Thread(target=recibir, daemon=True)
            hilo.start()

        except:
            conectado = False
            estado_icon.color = ft.Colors.RED
            estado_text.value = "Servidor apagado"
            estado_text.color = ft.Colors.RED
            input_msg.disabled = True
            page.update()

    # -------------------------------
    #  Enviar mensaje
    # -------------------------------
    def send_message(e):
        if not conectado:
            return

        message = input_msg.value.strip()
        if message != "":
            client_socket.send(message.encode())
            chat.controls.append(ft.Text(f"Cliente envía: {message}"))
            input_msg.value = ""
            page.update()

    # -------------------------------
    #  Recibir mensajes
    # -------------------------------
    def recibir():
        while True:
            if not conectado or client_socket is None:
                break
            try:
                data = client_socket.recv(1024)
                if not data:
                    break
                chat.controls.append(ft.Text(f"Servidor responde: {data.decode()}"))
                page.update()
            except:
                break

        # Si sale del bucle, marcar desconexión
        desconectar()

    # -------------------------------
    #  UI Layout
    # -------------------------------
    btn_reconnect = ft.TextButton("Reconectar", on_click=lambda e: conectar())
    btn_send = ft.IconButton(icon=ft.Icons.SEND, on_click=send_message)

    layout = ft.Container(
        expand=True,
        border=ft.border.all(1, ft.Colors.GREY_400),
        border_radius=20,
        padding=15,
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Text("Socket Cliente", weight="bold", size=20),
                    btn_reconnect
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Divider(height=1),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Estado del servidor", weight="bold", size=15),
                        ft.Row([estado_icon, estado_text]),
                    ]
                ),
                ft.Container(expand=True, content=chat),
                ft.Row([input_msg, btn_send]),
            ]
        )
    )

    page.add(layout)

    # Conexión automática
    conectar()


ft.app(target=main)
