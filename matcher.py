import re
import tidalapi


def _normalize(s):
    """Lowercase and strip punctuation for loose name comparison."""
    return re.sub(r"[^\w\s]", "", s.lower()).strip()


class Matcher:
    def __init__(self, tidal_session):
        self._session = tidal_session

    def find_track(self, spotify_track):
        """Return Tidal track ID or None."""
        isrc = spotify_track.get("isrc")
        if isrc:
            try:
                results = self._session.get_tracks_by_isrc(isrc)
                if results:
                    return results[0].id
            except Exception:
                pass

        query = f"{spotify_track['title']} {spotify_track['artist']}"
        try:
            results = self._session.search(query, models=[tidalapi.media.Track])
            tracks = results.get("tracks", [])
            if tracks:
                return tracks[0].id
        except Exception:
            pass

        return None

    def find_album(self, spotify_album):
        """Return Tidal album ID or None."""
        query = f"{spotify_album['title']} {spotify_album['artist']}"
        try:
            results = self._session.search(query, models=[tidalapi.album.Album])
            albums = results.get("albums", [])
            if albums:
                return albums[0].id
        except Exception:
            pass

        return None

    def find_artist(self, spotify_artist):
        """Return Tidal artist ID or None."""
        name = spotify_artist["name"]
        try:
            results = self._session.search(name, models=[tidalapi.artist.Artist])
            artists = results.get("artists", [])
            for artist in artists:
                if _normalize(artist.name) == _normalize(name):
                    return artist.id
            if artists:
                return artists[0].id
        except Exception:
            pass

        return None
