from datetime import datetime, timedelta
from types import SimpleNamespace
from app.services.gamification import level_from_xp, update_streak


def test_level_curve_progressive():
    assert level_from_xp(0) == 1
    assert level_from_xp(100) >= 2


def test_streak_increment_and_reset():
    s = SimpleNamespace(last_activity_at=None, streak_days=0)
    update_streak(s)
    assert s.streak_days == 1
    s.last_activity_at = datetime.utcnow() - timedelta(days=1)
    update_streak(s)
    assert s.streak_days == 2
    s.last_activity_at = datetime.utcnow() - timedelta(days=3)
    update_streak(s)
    assert s.streak_days == 1
