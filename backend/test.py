import websocket
import json
import threading
import time

def on_message(ws, message):
    print("Move received:", message)

def on_open(ws):
    print("Connected!")

ws = websocket.WebSocketApp(
    "ws://127.0.0.1:5000/ws/1",
    on_message=on_message,
    on_open=on_open
)

threading.Thread(target=ws.run_forever).start()

input("Press ENTER to send move...")

move = {
    "from_row": 0,
    "from_col": 1,
    "to_row": 1,
    "to_col": 2,
    "player": "RED"
}

ws.send(json.dumps(move))

input("Press ENTER to quit...")
ws.close()
