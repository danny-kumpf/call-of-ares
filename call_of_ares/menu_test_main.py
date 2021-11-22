from call_of_ares.graphics.menus.GameMenu import GameMenu
import call_of_ares.graphics.graphics_constants as gc
import threading
import sys
import os
import time
import argparse
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame
import ctypes
ctypes.windll.user32.SetProcessDPIAware()


class EventOwner:
    name = "MAIN"

    def switch_to(self, name):
        self.name = name


def main_game_thread(menu):
    going = True
    while going:
        for event in pygame.fastevent.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                obj_list = menu.get_clicked(event.pos)
                for obj in obj_list:
                    if hasattr(obj, 'on_click'):
                        # Note: some on_click() functions will temporarily
                        #       take control of the event loop. This is ok;
                        #       when the function returns, control will be
                        #       returned here.
                        obj.on_click()


if __name__ == '__main__':
    # Start pygame
    pygame.init()
    pygame.fastevent.init()
    pygame.display.set_caption('Call of Ares')
    print(str(pygame.K_k))
    menu = GameMenu()

    game_thread = threading.Thread(target=main_game_thread,
                                   args=(menu,),
                                   daemon=False)
    game_thread.start()
    exited = False

    i = 0
    while not exited:
        i += 1
        pygame.display.update()
        # Run the event loop so pygame doesnt crash
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                print("****QUIT****")
                exited = True
            elif event.type in {pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN}:#, pygame.MOUSEMOTION}:
                pygame.fastevent.post(event)

    pygame.quit()
    sys.exit()
