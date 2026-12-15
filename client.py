import socket, re, threading

# IMPORTANT!
# - Please make sure you are using putty with Telnet connection on otherwise it will NOT work as intended neither will it if you connect via sockets from a script.
# - Make sure to connect using `127.0.0.1`:`65535`

IAC, WILL = 255, 251
ECHO, SGA = 1, 3


s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 65535))
s.listen()

def listen(con):
    while True:
        data = con.recv(1024)
        print(data)

while True:
    connection, address = s.accept()
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    print(address)
    connection.send(bytes([IAC, WILL, ECHO, IAC, WILL, SGA]))
    connection.send(b"\x1b[8;35;100t\r\n") # This is used to set the terminal size, very useful in many applications
    connection.send(b"\x1b[18t \r\n")# Reports the terminal size. You could loop this command with the previous one and force the terminal size IF its changed
    connection.send(b"\x1b[?1003h\x1b[?1006h")# Mouse tracking Events, Clicks (LMB, RMB) | Mouse Movement | Mouse scroll | Drag select. usefull for games and tools

    threading.Thread(target=listen)