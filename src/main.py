"""
Main module, its the launcher
"""

from server import Server

if __name__ == '__main__':
    server = Server('id_rsa')
    server.start()
