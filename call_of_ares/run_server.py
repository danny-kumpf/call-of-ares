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
        '--players',
        metavar='<int>',
        type=int,
        default=3,
        help='Set the number of players (3 or 4). Default 3.')
    parser.add_argument(
        '--timer',
        metavar='<float>',
        type=float,
        help='Set the turn timer to this number of seconds. Default is no'
             ' timer.')
    parser.add_argument(
        '--increment',
        metavar='<float>',
        type=float,
        default=3.0,
        help='How much time players gain after succeeding a roll, failing a '
             'roll, or using a blessing/token/artifact/altar. Default 3.0. No'
             ' effect if --timer arg is not specified.')
    parser.add_argument(
        '--grace',
        metavar='<float>',
        type=float,
        default=10.0,
        help='Grace period (in seconds) added to the clock upon entering the'
             ' dice shop, whether by choice or after a turn timeout. Default'
             ' 10.0. No effect if --timer arg is not specified.')
    parser.add_argument(
        '--randomize',
        dest='randomize',
        action='store_true')
    parser.add_argument(
        '--no-randomize',
        dest='randomize',
        action='store_false',
        help='Include this arg to prevent randomization of player order.')
    parser.set_defaults(randomize=True)
    args = parser.parse_args()
    parser.print_help()

    s = Server(args)
    s.start()
