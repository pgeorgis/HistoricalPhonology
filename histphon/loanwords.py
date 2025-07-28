import functools


class BorrowingEvent(Exception):
    def __init__(self, source_form):
        self.source_form = source_form


def loanword_source(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except BorrowingEvent as borrowing:
            return borrowing.source_form
    return wrapper
