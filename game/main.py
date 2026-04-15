import pygame
import requests
from screens.register import RegisterScreen
from screens.menu import MenuScreen
from screens.login import LoginScreen
from screens.game_screen import GameScreen
from screens.game_over import GameOverScreen
from screens.lobby import LobbyScreen
from screens.account import AccountScreen
from screens.user_browser import UsersBrowserScreen
from screens.user_profile import UserProfileScreen
from screens.chat import ChatScreen
WIDTH = 540
ROWS = COLS = 8
SQUARE_SIZE = WIDTH // COLS
TOP_UI = 60 
BOTTOM_UI = 60
HEIGHT = 520 + TOP_UI + BOTTOM_UI
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Checkers")

menu = MenuScreen(WIDTH)
login = LoginScreen(WIDTH)
register = RegisterScreen(WIDTH)
game_over = GameOverScreen(WIDTH)

ACCOUNT = "account"
MENU = "menu"
LOGIN = "login"
REGISTER = "register"
PLAYING = "playing"
GAME_OVER = "game_over"
LOBBY = "lobby"
USERS = "users"
CHAT = "chat"
USER_PROFILE = "user_profile"

current_user = None
state = MENU
running = True


while running:
    screen.fill((0,0,0))
    if state == MENU:
        menu.draw(screen)

    elif state == LOGIN:
        login.draw(screen)

    elif state == REGISTER:
        register.draw(screen)
    
    elif state == USERS:
        users_browser.draw(screen)
    
    elif state == USER_PROFILE:
        user_profile.draw(screen)
    
    elif state == CHAT:
        chat.draw(screen)
           
    elif state == LOBBY:  
        lobby.draw(screen)
    
    elif state == ACCOUNT:
        account.draw(screen)

    elif state == PLAYING:
        game.draw(screen)

    elif state == GAME_OVER:
        game_over.draw(screen)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if state == MENU:
            action = menu.handle_event(event)
            
            if action == "PLAY_LOCAL": 

                if not current_user:
                    print("You must login first!")
                    state = LOGIN
                    continue

                lobby = LobbyScreen(WIDTH, HEIGHT, current_user["id"])
                state = LOBBY

            elif action == "LOGIN":
                state = LOGIN
            
            elif action == "USERS":
                users_browser = UsersBrowserScreen(WIDTH, HEIGHT)
                users_browser.fetch_users()
                state = USERS
            
            elif action == "ACCOUNT":
                if not current_user:
                    state = LOGIN
                else:
                    account = AccountScreen(WIDTH, current_user)
                    state = ACCOUNT


            elif action == "QUIT":
                running = False
        
        elif state == USERS:
            action = users_browser.handle_event(event)

            if action == "BACK":
                users_browser.search_box.text = ""
                users_browser.users = []
                state = MENU

            elif action and action[0] == "OPEN_USER":
                _, user = action
                user_profile = UserProfileScreen(WIDTH, user)
                state = USER_PROFILE
        
        elif state == USER_PROFILE:
            action = user_profile.handle_event(event)

            if action == "BACK":
                state = USERS

            elif action and action[0] == "MESSAGE":
                if not current_user:
                    print("You must login first!")
                    state = LOGIN
                    continue
                _, other_user = action
                chat = ChatScreen(WIDTH, HEIGHT, current_user, other_user)
                state = CHAT
        
        elif state == CHAT:
            action = chat.handle_event(event)

            if action == "BACK":
                state = USERS
        
        elif state == LOGIN:
            action = login.handle_event(event)
            if action == "BACK":
                state = MENU
            
            elif action == "REGISTER":
                state = REGISTER

            elif action and action[0] == "LOGIN_SUBMIT":
                username, password = action[1], action[2]

                try:
                    res = requests.post(
                        "http://127.0.0.1:5000/auth/login",
                        json={
                            "username": username,
                            "password": password
                        }
                    )

                    if res.status_code == 200:
                        data = res.json()
                        current_user = data["user"]

                        print("Logged in as:", current_user["username"])

                        login.username.text = ""
                        login.password.text = ""
                        state = MENU

                    else:
                        print("Login failed:", res.json()["msg"])

                except Exception as e:
                    print("Backend error:", e)
        
        elif state == REGISTER:
            action = register.handle_event(event)
            
            if action == "BACK":
                state = MENU

            elif action and action[0] == "REGISTER_SUBMIT":
                username, email, password = action[1], action[2], action[3]

                try:
                    res = requests.post(
                        "http://127.0.0.1:5000/auth/register",
                        json={
                            "username": username,
                            "email": email,
                            "password": password
                        }
                    )

                    if res.status_code == 201:
                        print("Registered successfully!")

                        register.username.text = ""
                        register.email.text = ""
                        register.password.text = ""

                        state = LOGIN
                    else:
                        print("Register failed:", res.json()["msg"])

                except Exception as e:
                    print("Backend error:", e)

        elif state == PLAYING:
            action = game.handle_event(event)

            if action == "RED_WIN":
                game_over.set_winner("RED")
                state = GAME_OVER

            elif action == "BLUE_WIN":
                game_over.set_winner("BLUE")
                state = GAME_OVER
                
            if action == "LOBBY":
                lobby = LobbyScreen(WIDTH, HEIGHT, current_user["id"])
                state = LOBBY
            
            elif action == "OPPONENT_LEFT":
                game_over.set_winner("You")
                state = GAME_OVER
        
        elif state == ACCOUNT:
            action = account.handle_event(event)

            if action == "BACK":
                state = MENU

            elif action == "LOGOUT":
                current_user = None
                state = MENU

            elif action == "DELETE":
                try:
                    requests.delete(
                        f"http://127.0.0.1:5000/users/{current_user['id']}"
                    )
                    current_user = None
                    state = MENU
                except Exception as e:
                    print("Delete failed:", e)

            elif action and action[0] == "SAVE":
                _, username, email = action

                try:
                    res = requests.patch(
                        f"http://127.0.0.1:5000/users/{current_user['id']}",
                        json={
                            "username": username,
                            "email": email
                        }
                    )

                    if res.status_code == 200:
                        data = res.json()
                        current_user = data["user"]

                        account.user = current_user
                        account.username_box.text = current_user["username"]
                        account.email_box.text = current_user["email"] or ""

                        print("Account updated")
                    else:
                        print(res.json()["msg"])

                except Exception as e:
                    print("Update failed:", e)
        
        elif state == LOBBY:
            action = lobby.handle_event(event)

            if action and action[0] == "GAME":
                _, game_id, color = action

                game = GameScreen(
                    ROWS,
                    COLS,
                    SQUARE_SIZE,
                    WIDTH,
                    game_id,
                    color,
                    top_ui=TOP_UI,
                    bottom_ui=BOTTOM_UI
                )
                state = PLAYING
            if action == "BACK":
                state = MENU
        
        elif state == GAME_OVER:
            action = game_over.handle_event(event)

            if action == "LOBBY":
                state = LOBBY

            elif action == "MENU":
                state = MENU


pygame.quit()
