import time
import tidalapi
from pathlib import Path

SESSION_FILE = Path(__file__).parent / "tidal_session.json"


class TidalClient:
    def __init__(self, dry_run=False):
        self.dry_run = dry_run
        self._session = tidalapi.Session()
        if SESSION_FILE.exists():
            try:
                self._session.load_oauth_session(*self._load_session())
                if not self._session.check_login():
                    self._authenticate()
            except Exception:
                self._authenticate()
        else:
            self._authenticate()

    def _authenticate(self):
        login, future = self._session.login_oauth()
        print(f"Open this URL to log in to Tidal:\n{login.verification_uri_complete}\n")
        future.result()
        self._save_session()

    def _save_session(self):
        import json
        data = {
            "token_type": self._session.token_type,
            "access_token": self._session.access_token,
            "refresh_token": self._session.refresh_token,
            "expiry_time": self._session.expiry_time.isoformat() if self._session.expiry_time else None,
        }
        SESSION_FILE.write_text(json.dumps(data))

    def _load_session(self):
        import json
        from datetime import datetime
        data = json.loads(SESSION_FILE.read_text())
        expiry = datetime.fromisoformat(data["expiry_time"]) if data["expiry_time"] else None
        return data["token_type"], data["access_token"], data["refresh_token"], expiry

    def _with_backoff(self, fn, *args, **kwargs):
        for attempt in range(3):
            try:
                return fn(*args, **kwargs)
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    raise

    # --- Read methods ---

    def get_favorite_track_ids(self):
        """Return set of Tidal track IDs already in favorites."""
        tracks = self._session.user.favorites.tracks()
        return {t.id for t in tracks}

    def get_favorite_album_ids(self):
        """Return set of Tidal album IDs already in favorites."""
        albums = self._session.user.favorites.albums()
        return {a.id for a in albums}

    def get_followed_artist_ids(self):
        """Return set of Tidal artist IDs already followed."""
        artists = self._session.user.favorites.artists()
        return {a.id for a in artists}

    # --- Write methods ---

    def add_track(self, tidal_id):
        if self.dry_run:
            print(f"  [dry-run] Would add track {tidal_id}")
            return
        self._with_backoff(self._session.user.favorites.add_track, tidal_id)

    def add_album(self, tidal_id):
        if self.dry_run:
            print(f"  [dry-run] Would add album {tidal_id}")
            return
        self._with_backoff(self._session.user.favorites.add_album, tidal_id)

    def follow_artist(self, tidal_id):
        if self.dry_run:
            print(f"  [dry-run] Would follow artist {tidal_id}")
            return
        self._with_backoff(self._session.user.favorites.add_artist, tidal_id)
