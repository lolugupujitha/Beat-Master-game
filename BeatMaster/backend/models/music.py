class MusicTrack:
    def __init__(self, track_id, song_name, artist, difficulty, audio_path=None):
        self.track_id = track_id
        self.song_name = song_name
        self.artist = artist
        self.difficulty = difficulty
        self.audio_path = audio_path

# Demo tracks are available before you add audio files.
TRACKS = [
    {"id": 1, "name": "Starter Beat", "artist": "BeatMaster Demo",
     "difficulty": "easy", "audio": "/static/assets/music/starter-beat.mp3"}
]
