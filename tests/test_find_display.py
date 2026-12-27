import pathlib
import socket
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))

import find_display


class Answer(unittest.TestCase):
    def test_open_and_closed_ports(self):
        with socket.create_server(("127.0.0.1", 0)) as server:
            port = server.getsockname()[1]
            self.assertEqual(find_display.answer("127.0.0.1", port), "open")
        self.assertNotEqual(find_display.answer("127.0.0.1", port, 3), "open")


if __name__ == "__main__":
    unittest.main()
