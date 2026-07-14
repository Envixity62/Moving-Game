import socket
import json
import threading

class SpaceServer:
    def __init__(self, host="0.0.0.0", port=5555):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server.bind((host, port))
        except socket.error as e:
            print(f"[Server Error] Binding failure: {e}")
            return
        
        self.server.listen(5)
        print(f"[LAN Server] Online. Listening for crew on port {port}...")
        
        # Shared game state dictionary
        self.game_state = {
            "players": {}, # format: {id: {x, y, scrap, name}}
            "scrap_x": 300,
            "scrap_y": 200
        }
        self.lock = threading.Lock()
        self.current_id = 0

    def handle_client(self, conn, player_id):
        conn.send(str(player_id).encode())
        
        while True:
            try:
                # Receive client data chunk
                data = conn.recv(2048).decode()
                if not data:
                    break
                
                client_package = json.loads(data)
                
                with self.lock:
                    # Update this player's vector
                    self.game_state["players"][str(player_id)] = client_package["player"]
                    # If a client syncs a new scrap collection state, update global map coords
                    if client_package.get("scrap_collected"):
                        self.game_state["scrap_x"] = client_package["new_scrap_x"]
                        self.game_state["scrap_y"] = client_package["new_scrap_y"]
                
                # Echo current planetary system universe back to client
                conn.sendall(json.dumps(self.game_state).encode())
            except Exception:
                break
                
        print(f"[LAN Server] Connection severed for Pilot #{player_id}")
        with self.lock:
            if str(player_id) in self.game_state["players"]:
                del self.game_state["players"][str(player_id)]
        conn.close()

    def start(self):
        while True:
            try:
                conn, addr = self.server.accept()
                self.current_id += 1
                print(f"[LAN Server] Sector connection secured from endpoint: {addr}")
                threading.Thread(target=self.handle_client, args=(conn, self.current_id), daemon=True).start()
            except Exception:
                break

class SpaceClient:
    def __init__(self, server_ip="127.0.0.1", port=5555):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_ip = server_ip
        self.port = port
        self.player_id = None

    def connect(self):
        try:
            self.client.connect((self.server_ip, self.port))
            self.player_id = self.client.recv(1024).decode()
            return True
        except Exception as e:
            print(f"[Client] Link to Sector IP failed: {e}")
            return False

    def send_and_receive(self, data_dict):
        try:
            self.client.send(json.dumps(data_dict).encode())
            reply = self.client.recv(2048).decode()
            return json.loads(reply)
        except Exception:
            return None
