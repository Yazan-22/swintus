import unittest
import wave
from io import BytesIO
from unittest.mock import Mock, patch

from src import sound


class TestSound(unittest.TestCase):
    def test_distinct_short_pcm_cues(self):
        waves = {sound.make_wave(name) for name in sound.NOTES}
        self.assertEqual(len(waves), 5)
        for data in waves:
            with wave.open(BytesIO(data), "rb") as stream:
                self.assertEqual(stream.getnchannels(), 1)
                self.assertEqual(stream.getsampwidth(), 2)
                self.assertLess(stream.getnframes() / stream.getframerate(), 0.6)
                self.assertTrue(any(stream.readframes(stream.getnframes())))

    @patch.object(sound, "winsound", None)
    def test_fallback(self):
        root = Mock()
        sound.play_sound(root, "draw")
        root.bell.assert_called_once_with()

    def test_missing_device(self):
        with patch.object(sound, "winsound", Mock(SND_MEMORY=4, SND_NODEFAULT=2)) as device:
            device.PlaySound.side_effect = RuntimeError("No audio device")
            sound._play("deal")
            device.PlaySound.assert_called_once()
