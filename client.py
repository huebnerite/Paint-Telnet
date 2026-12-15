import socket, re, threading

# IMPORTANT!
# - Please make sure you are using putty with Telnet connection on otherwise it will NOT work as intended neither will it if you connect via sockets from a script.
# - Make sure to connect using `127.0.0.1`:`65535`

IAC, WILL = 255, 251
ECHO, SGA = 1, 3

def clean(data):

    data = re.sub(rb"\xff[\xfb-\xfe].", b"", data)
    data = re.sub(rb"\xff\xfa.*?\xff\xf0", b"", data, flags=re.S)

    return data.decode(errors="ignore")



s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 65535))
s.listen()

def draw_paint_select(con):
    con.send(b"\x1b[18t")

def listen(con):
    pressed_dict = {"RED": False, "GREEN": False}
    r = 0
    c = 0
    draw_paint_select(con)
    while True:
        data = con.recv(1024)
        decode = repr(clean(data)).replace("'\\x1b[", "")
        if not data:
            break
        for part in clean(data).split("\x1b[")[1:]:
            decode = repr(part)[1:]
            arg = decode.split(";")
            if arg[0] == "8":
                rows = arg[1]
                columns = arg[2].replace("t'", "")
                if (int(rows)) >= 5:
                    r = int(rows)
                    c = int(columns)
                    con.send(f"\x1b[38;2;255;255;255m" .encode("utf-8"))
                    for i in range(int(rows)-2):
                        con.send(f"\x1b[{i};1H{"█" * (int(columns))}" .encode("utf-8"))
                    con.send(f"\x1b[38;2;0;0;0m" .encode("utf-8"))
                    con.send(f"\x1b[{rows};1H{"█" * (int(columns))}" .encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-1};1H{"█" * (int(columns))}" .encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-2};1H{"█" * (int(columns))}" .encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-3};1H{"█" * (int(columns))}" .encode("utf-8"))

                    #Colour Pallete

                    #RED
                    con.send(f"\x1b[38;2;255;0;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-2};2H{"█" * 2}" .encode("utf-8"))

                    #GREEN
                    con.send(f"\x1b[38;2;0;255;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-2};4H{"█" * 2}" .encode("utf-8"))

                    #CLEAR
                    con.send(f"\x1b[38;2;255;255;255m".encode("utf-8"))
                    con.send(f"\x1b[{int(rows)-2};{int(columns)-7}H{"CLEAR"}".encode("utf-8"))
                
                print(f"Rows {arg[1]} | Columns {arg[2]}")
            elif arg[0].replace("<", "") == "0":
                rows = arg[1]
                columns = arg[2].strip("Mm'")
                if (2 <= int(rows) <= 3 and int(columns) == 33):
                    pressed_dict["RED"] = True
                    pressed_dict["GREEN"] = False
                    # if "m" in arg[2]:
                    #     con.send(f"\x1b[38;2;255;0;0m" .encode("utf-8"))
                    #     con.send(f"\x1b[{int(r)-2};2H{"█" * 2}" .encode("utf-8"))
                    #     continue
                    con.send(f"\x1b[38;2;255;0;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(r)-2};2H{"■" * 2}" .encode("utf-8"))

                    con.send(f"\x1b[38;2;0;255;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(r)-2};4H{"█" * 2}" .encode("utf-8"))
                if (4 <= int(rows) <= 5 and int(columns) == 33):
                    pressed_dict["GREEN"] = True
                    pressed_dict["RED"] = False
                    con.send(f"\x1b[38;2;0;255;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(r)-2};4H{"■" * 2}" .encode("utf-8"))

                    con.send(f"\x1b[38;2;255;0;0m" .encode("utf-8"))
                    con.send(f"\x1b[{int(r)-2};2H{"█" * 2}" .encode("utf-8"))
                if(93 <= int(rows) <= 97 and int(columns) == 33):
                    con.send(f"\x1b[38;2;255;255;255m" .encode("utf-8"))
                    for i in range(int(r)-3):
                        con.sendall(f"\x1b[{i};1H{"█" * (int(c))}" .encode("utf-8"))
            elif arg[0].replace("<", "") == "32":
                print(arg[1])
                print(arg[2].strip("Mm'"))
                row = arg[2].strip("Mm'")
                if int(row) >= 32:
                    continue
                RED = pressed_dict["RED"]
                GREEN = pressed_dict["GREEN"]

                
                if RED:
                    con.sendall(f"\x1b[38;2;255;0;0m\x1b[{arg[2].strip("Mm'")};{arg[1]}H{"█"}" .encode("utf-8"))
                if GREEN:
                    con.sendall(f"\x1b[38;2;0;255;0m\x1b[{arg[2].strip("Mm'")};{arg[1]}H{"█"}" .encode("utf-8"))
        print(data)

while True:
    connection, address = s.accept()
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    print(address)
    connection.send(bytes([IAC, WILL, ECHO, IAC, WILL, SGA]))
    connection.send(b"\x1b[8;35;100t\r\n") # This is used to set the terminal size, very useful in many applications
    # connection.send(b"\x1b[18t \r\n")# Reports the terminal size. You could loop this command with the previous one and force the terminal size IF its changed
    connection.send(b"\x1b[?1002h\x1b[?1006h")# Mouse tracking Events, Clicks (LMB, RMB) | Mouse Movement | Mouse scroll | Drag select. usefull for games and tools
    connection.send(f"\x1b[?7l".encode("utf-8")) # to make it so cursor doesnt just stay on the last line (prevents the visual gitch of missing a chacter at the end of * columns for example)
    connection.send(f"\x1b[?25l".encode("utf-8")) # to remove cursor

    threading.Thread(target=listen, args=(connection,)).start() # Starts an independent threat for each user connected, this makes it so multiple users can connect at the same time