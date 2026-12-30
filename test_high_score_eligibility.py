import unittest
from unittest.mock import Mock, patch

import pygame

from game_board.zone_level_wrapper import ZoneLevelWrapper
from game_state import GameState
from start_screen import StartMenu


class HighScoreEligibilityTests(unittest.TestCase):
    def setUp(self):
        # Use the real zone transitions without opening a window.
        first = Mock(no_of_zone_levels=2, no_of_tutorial_levels=1)
        last = Mock(no_of_zone_levels=1)
        with patch('game_board.zone_level_wrapper.ZoneOne', return_value=first), \
                patch('game_board.zone_level_wrapper.ZoneTwo', return_value=last):
            self.zone = ZoneLevelWrapper(None)
        self.state = GameState(self.zone)
        self.state.game = True
        self.scores = Mock()
        self.scores.is_high_score.return_value = True
        self.scores.get_initials.return_value = 'ABC'

    def finish(self, count=1):
        with patch('pygame.time.wait'):
            for _ in range(count):
                self.state.handle_level_complete(self.scores)

    def test_last_level_alone_still_shows_scores_without_adding_one(self):
        self.zone.switch_to_next_zone()
        self.state.update_zone_tiles()
        self.finish()
        self.assertFalse(self.state.is_playing)
        self.scores.display_scores.assert_called_once_with()
        self.scores.get_initials.assert_not_called()
        self.scores.add_score.assert_not_called()

    def test_replaying_a_level_cannot_replace_a_skipped_level(self):
        self.finish()
        self.state.current_level = 0
        self.finish()
        self.zone.switch_to_next_zone()
        self.state.update_zone_tiles()
        self.finish()
        self.scores.add_score.assert_not_called()

    def test_all_zones_qualify_without_tutorials(self):
        self.state.total_moves = 42
        self.finish(3)
        self.scores.add_score.assert_called_once_with(42, 'ABC')

    def test_tutorial_does_not_count_as_a_zone_level(self):
        self.state.game = False
        self.finish()
        self.state.current_level = 1
        self.finish(2)
        self.scores.add_score.assert_not_called()

    def test_start_game_discards_previous_progress(self):
        self.finish()
        with patch('pygame.font.SysFont'):
            menu = StartMenu(self.zone, self.state)
        menu.e_position = (0, 0)
        menu.selected_level = 1
        click = pygame.event.Event(pygame.MOUSEBUTTONDOWN)
        with patch('pygame.event.get', return_value=[click]), \
                patch('pygame.mouse.get_pos', return_value=(300, 260)):
            self.assertEqual(menu.handle_events(), 'start_game')
        self.finish(2)
        self.scores.add_score.assert_not_called()
