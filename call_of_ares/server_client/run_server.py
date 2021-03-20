from call_of_ares.server_client.Server import Server
import argparse


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Start Call of Ares Server')
    parser.add_argument(
        '--load',
        metavar='<file>',
        type=str,
        help='Load the game log with the given file name (from server_game_logs'
             ' directory). All newly-connecting players will load the game.')
    parser.add_argument(
        '--timer',
        metavar='<float>',
        type=float,
        help='Set the turn timer to this number of seconds.')
    parser.add_argument(
        '--num-players',
        metavar='<int>',
        type=int,
        help='Set the number of players (3 [NOT SUPPORTED] or 4)')
    args = parser.parse_args()
    parser.print_help()

    s = Server(args)
    s.start()
