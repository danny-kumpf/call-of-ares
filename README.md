
# Call Of Ares

This project is a digitized version of the board game Call Of Ares by Soaring Rhino. The project is written in Python, uses pygame for graphics, and is compiled into an exe using pyinstaller. 

[[_TOC_]]

# Playing the Game

## Installing
- Download the `call_of_ares/dist` folder from this repo to your computer. This is sufficient to play the game; there is no installation.
    - Note: This directory contains the `main.exe` and `run_server.exe` files referenced below.
    - Note: You can place the `dist` folder anywhere on your computer, and you can rename it to anything you want. But don't rename, move, or delete any files from inside of it.
    - Exception to the above: `game_logs` and `server_game_logs` directories get created while playing, and removing/modifying these files won't break the game. These files are used to load existing/past games.

## Starting a Singleplayer Game
- Run `main.exe` with the `--singleplayer` command-line argument. You don't need this argument if there is no server running; it will just time out when looking for a server, and then start a singleplayer game by default. But you might as well skip the timeout if you know you want singleplayer.
- Note: run `main.exe` with the `-h` argument to see a list of other arguments you can include (number of players, turn timer, existing game to load)
- Note: In singleplayer mode, you have control of every player, and there is no hidden information.

## Hosting a Multiplayer Game
- Set up port forwarding for port 62714 (instructions TODO, but you can google how to do this)
- Run `run_server.exe` to start the server. As soon as the server is running, the players can run their `main.exe` executables to connect (see below).
- Tell the other players the public IP address of the host machine. They will need this in order to connect. (if you're plaing on LAN, as opposed to over the broader internet, then you can use the local ip, eg something that looks like `192.168.1.199`)
- Note: run `run_server.exe` with the `-h` argument to see a list of optional command-line args (number of players, turn timer, loading existing game). The server controls these settings in multiplayer mode; the players' verisons of these arguments have no effect.
- Note: the server can handle a single disconnect at a time. That is, if a single player disconnects or exits their game, then they can just rejoin the game using the same command they used to join it originally, and they'll load right back in. But if two players disconnect at the same time, you'll need to restart the server and re-load the game (see below).


## Joining a Multiplayer Game
- Wait until the server is running (see above)
- If Danny is hosting the game from his desktop PC, then you can just double-click `main.exe`.
- Otherwise, you need to know the public IP of the host machine, and you need to include this as a command-line argument. Run `main.exe` with the `--ip` command-line argument, using the public IP for the host machine. 
- Eg: `main.exe --ip 96.248.86.254`
- Note: None of the other command-line args for `main.exe` have any effect in multiplayer mode; the server handles those settings.
- Note: The turn order is the order that players connect to the server. TODO is to randomize this, or to allow control via arguments.

## Saving/Loading Games
- Games are saved via an "input log", which contains the game's random seed and the list of user inputs. This small text file is sufficient to allow full game replay
- The game logs are stored in a `game_logs` or `server_game_logs` directory at the same level as the `main.exe` and `run_server.exe` files, respectively. 
- The logs are automatically updated after each user input.
- To load a game, run with the `--load <name of log file>` command-line argument. If the game is multiplayer, then only the server needs to use this argument. The server will send its loaded game log over to the individual player clients.
- Make sure to include the number of players when loading; this info is not stored in the input log (but maybe should be in the future)
- Eg: `main.exe --load Alice_Bob_Charles_2021_07_25_11_24_02 --players 3`
- Note: You can close the game, edit the game log by hand, and then load the game if you want to undo a player action.

## Game Interface
- When you run `main.exe`, two windows will pop up: a command terminal, and the main game window labeled "Call of Ares".
- The first thing that must be done to start a game is giving each player a name. This is done in the terminal: click the terminal window, type a name when prompted to do so, and hit enter
- After each player has a name, you won't need to enter anything else into the terminal. Leave it open in the background, and switch to the main game window
    - Note: user inputs were originally text-based, and you still *can* use the text terminal for all necessaray game inputs. However, this is not recommended, as the graphical interface is much easier to use. The text terminal does print out detailed information about the game state, so it can be useful for reference if you don't understand what just happened in the game.
- On the right of the main graphics window is the board, and on the left are the player panels
- Click anywhere in the empty white space of the left panel to switch between different players' panels
- Hover the mouse over any object/action in the left panel to see a tooltip
- On your turn, available actions will be highlighted in green. Actions that are in the processs of resolving are highlighted orange.
- Whenever the "Back" button is highlighted in green, clicking it will have no permanent effect. When this button shows different text, eg "End", clicking it will cause a permanent effect (usually the cancelling/failing of an unfinished action). If clicking this button would have a permanent effect, you will be prompted an additional time to confirm.
- The Info box in the bottom-left contains information about the most recent actions and/or current prompt.
- Some actions require you to pick a target on the baord. Available targets' tiles will be highlighted in green, and each available target will have a number overlayed. Click targets on the board to select them. The numbers can be ignored - they are a holdover from when the text terminal was used for user inputs. 

## Rules
Find the rules here (may be outdated; this document was created for the print version):

# For Developers

## Installation
If all you want to do is play the game, there is no need to install anything. Just download the entire `call_of_ares/dist` folder, and follow the instructions above to play.

If you want to make changes to the source code, you'll need to:
- Check out the project
- Run `pip install -e .` from the top-level `call_of_ares` directory, ie the one that contains `setup.py`

## Compiling
The game is compiled using `pyinstaller`. If you installed this project via the above instructions, pyinstaller will be installed for you. If not, then install it using: `pip install pyinstaller`. Once it's installed, compile the `main.exe` and `run_server.exe` executables with the following commands (executed from the `call_of_ares/call_of_ares` directory, ie the directory containing `main.py`):

```
pyinstaller --onefile -c main.py
pyinstaller --onefile -c run_server.py
```

Each command creates a `main.spec` file and a `build` directory, both of which can be deleted. These commands overwite the `dist/main.exe` and `dist/run_server.exe` files with the newly compiled versions.

