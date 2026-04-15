import websocket
import json
import threading


class WSClient:
    def __init__(self, game_id, on_move_callback, on_state_callback,on_players_callback, on_opponent_left_callback=None):
        self.game_id = game_id
        self.on_move_callback = on_move_callback
        self.on_state_callback = on_state_callback
        self.on_players_callback = on_players_callback
        self.on_opponent_left_callback = on_opponent_left_callback
        self.ws = None

    def connect(self):
        url = f"ws://127.0.0.1:5000/ws/{self.game_id}"
        self.ws = websocket.WebSocket()
        self.ws.connect(url)

        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        while True:
            try:
                msg = self.ws.recv()

                if not msg:
                    continue  

                data = json.loads(msg)

                if data["type"] == "state":
                    self.on_state_callback(data)

                elif data["type"] == "move":
                    self.on_move_callback(data)
                
                elif data["type"] == "players":
                    self.on_players_callback(data)
                
                elif data["type"] == "opponent_left":
                    if self.on_opponent_left_callback:
                        self.on_opponent_left_callback()

            except Exception as e:
                print("WS error:", e)
                break

    def send_move(self, move):
        self.ws.send(json.dumps(move))
    
    def close(self):
        self.running = False
        if self.ws:
            try:
                self.ws.close()
            except:
                pass
            self.ws = None
    
    def send_leave(self):
        self.ws.send(json.dumps({
            "type": "leave",
            "game_id": self.game_id
        }))
