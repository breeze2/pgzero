import unittest
from unittest.mock import Mock
import pygame
from pgzero.game import PGZeroGame
from pgzero.constants import mouse


class Event:
    """Mock event."""
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class EventDispatchTest(unittest.TestCase):
    def setUp(self):
        self.game = PGZeroGame(Mock())

    def test_dispatch_handler(self):
        """The handler dispatch converts a button value to an enum."""
        presses = []
        h = self.game.prepare_handler(lambda button: presses.append(button))
        h(Event(button=3))  # Right mouse button
        self.assertEqual(presses, [mouse.RIGHT])

    def test_invalid_enum_value(self):
        """Invalid enum values are suppressed (the handler is not called).

        This case exists because Pygame can emit event codes that do not
        correspond to any of its defined constants, in the case of unusual
        mice or unusual keyboard combinations. Because these are edge cases
        we simply drop the event.

        """
        presses = []
        h = self.game.prepare_handler(lambda button: presses.append(True))
        h(Event(button=7))  # Extended mouse button
        self.assertEqual(presses, [])

    @unittest.skipUnless(hasattr(pygame, 'TEXTINPUT'), "pygame has no TEXTINPUT event")
    def test_text_input_event_is_dispatched(self):
        received = []
        self.game.mod.on_text_input = lambda text: received.append(text)
        self.game.load_handlers()

        self.game.dispatch_event(Event(type=pygame.TEXTINPUT, text='你'))

        self.assertEqual(received, ['你'])

    @unittest.skipUnless(hasattr(pygame, 'TEXTINPUT'), "pygame has no TEXTINPUT event")
    def test_text_input_alias_is_dispatched(self):
        received = []
        self.game.mod.on_text_input = lambda text_input: received.append(text_input)
        self.game.load_handlers()

        self.game.dispatch_event(Event(type=pygame.TEXTINPUT, text='你'))

        self.assertEqual(received, ['你'])

    @unittest.skipUnless(hasattr(pygame, 'TEXTEDITING'), "pygame has no TEXTEDITING event")
    def test_text_editing_event_is_dispatched(self):
        received = []
        self.game.mod.on_text_editing = (
            lambda text, start, length: received.append((text, start, length))
        )
        self.game.load_handlers()

        self.game.dispatch_event(
            Event(type=pygame.TEXTEDITING, text='ni', start=0, length=2)
        )

        self.assertEqual(received, [('ni', 0, 2)])


if __name__ == '__main__':
    unittest.main()
