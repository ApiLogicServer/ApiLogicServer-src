import logging
import sys


class ConsoleHandler(logging.StreamHandler):
    """
    Console output (used in logging.yml): normal messages to stdout, warnings and errors to stderr.

    IDEs show stderr in red, so with the standard StreamHandler every startup message looks like an error.

    Between messages the stream is stderr: api_utils.add_file_handler looks for that name, to keep the console.
    """

    def __init__(self):
        super().__init__(sys.stderr)

    def emit(self, record: logging.LogRecord):
        self.stream = sys.stderr if record.levelno >= logging.WARNING else sys.stdout
        try:
            super().emit(record)
        finally:
            self.stream = sys.stderr
