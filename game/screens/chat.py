import pygame
import json
import threading
import requests
from websocket import create_connection
from ui.inputbox import InputBox
from ui.button import Button

class ChatScreen:
    def __init__(self, width, height, current_user, other_user):
        self.current_user = current_user
        self.other_user = other_user
        self.messages = []
        self.load_history()
        self.font = pygame.font.SysFont(None, 28)
        self.editing_message_id = None
        self.input = InputBox(40, height - 90, width - 180, 50)
        self.btn_send = Button(width - 130, height - 90, 90, 50, "Send")
        self.btn_back = Button(20, 20, 120, 40, "Back")

        url = f"ws://127.0.0.1:5000/ws/chat/{current_user['id']}/{other_user['id']}"
        self.ws = create_connection(url)

        self.running = True
        threading.Thread(target=self.receive_loop, daemon=True).start()
    
    def load_history(self):
        try:
            res = requests.get(
                f"http://127.0.0.1:5000/messages/{self.current_user['id']}/{self.other_user['id']}"
            )
            self.messages = res.json()
        except:
            self.messages = []
    
    def receive_loop(self):
        while self.running:
            try:
                data = json.loads(self.ws.recv())

                if data["type"] == "message":
                    self.messages.append(data["message"])

                elif data["type"] == "edit":
                    for m in self.messages:
                        if m["id"] == data["message"]["id"]:
                            m.update(data["message"])

                elif data["type"] == "delete":
                    self.messages = [
                        m for m in self.messages
                        if m["id"] != data["message_id"]
                    ]

            except:
                break

    def draw(self, screen):
        screen.fill((20,20,20))

        title = self.font.render(
            f"Chat with {self.other_user['username']}",
            True, (255,255,255)
        )
        screen.blit(title, (screen.get_width()//2 - title.get_width()//2, 80))

        y = 140
        for msg in self.messages[-10:]:

            sender = (
                "Me"
                if msg["sender_id"] == self.current_user["id"]
                else self.other_user["username"]
            )

            text = self.font.render(
                f"{sender}: {msg['content']}",
                True,
                (220,220,220)
            )

            screen.blit(text, (40, y))
            y += 30

        self.input.draw(screen)
        self.btn_send.draw(screen)
        self.btn_back.draw(screen)

        pygame.display.update()
    
    def get_message_at_pos(self, pos):
        y = 140
        for msg in self.messages[-10:]:
            msg_rect = pygame.Rect(40, y, 500, 30)

            if msg_rect.collidepoint(pos):
                return msg

            y += 30

        return None
    
    def handle_event(self, event):
        self.input.handle_event(event)

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            clicked_msg = self.get_message_at_pos(pos)

            if event.button == 3 and clicked_msg:
                if clicked_msg["sender_id"] == self.current_user["id"]:
                    res = requests.delete(
                        f"http://127.0.0.1:5000/messages/{clicked_msg['id']}"
                    )

                    if res.status_code == 200:

                        self.messages = [
                            m for m in self.messages
                            if m["id"] != clicked_msg["id"]
                        ]

                        self.ws.send(json.dumps({
                            "type": "delete",
                            "message_id": clicked_msg["id"]
                        }))
                        
            if event.button == 1 and clicked_msg:
                if clicked_msg["sender_id"] == self.current_user["id"]:
                    self.input.text = clicked_msg["content"]
                    self.editing_message_id = clicked_msg["id"]

            if self.btn_back.is_clicked(pos):
                self.running = False
                self.ws.close()
                return "BACK"

            if self.btn_send.is_clicked(pos) and self.input.text.strip():
                if self.editing_message_id:
                    res = requests.put(
                        f"http://127.0.0.1:5000/messages/{self.editing_message_id}",
                        json={"content": self.input.text}
                    )

                    if res.status_code == 200:
                        updated_msg = res.json()

                        for i, m in enumerate(self.messages):
                            if m["id"] == updated_msg["id"]:
                                self.messages[i] = updated_msg
                                break

                        self.ws.send(json.dumps({
                            "type": "edit",
                            "message": updated_msg
                        }))

                    self.editing_message_id = None

                else:
                    res = requests.post(
                        "http://127.0.0.1:5000/messages",
                        json={
                            "sender_id": self.current_user["id"],
                            "receiver_id": self.other_user["id"],
                            "content": self.input.text
                        }
                    )

                    if res.status_code == 201:
                        msg = res.json()

                        self.ws.send(json.dumps({
                            "type": "message",
                            "message": msg
                        }))

                        self.messages.append(msg)

                self.input.clear()
