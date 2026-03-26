import spotipy
from spotipy.oauth2 import SpotifyOAuth
import config


class SpotifyClient:
    def __init__(self):
        self._sp = spotipy.Spotify(
            auth_manager=SpotifyOAuth(
                client_id=config.SPOTIFY_CLIENT_ID,
                client_secret=config.SPOTIFY_CLIENT_SECRET,
                redirect_uri=config.SPOTIFY_REDIRECT_URI,
                scope="user-library-read user-follow-read",
            )
        )

    def get_saved_tracks(self):
        """Return list of {"title": str, "artist": str, "isrc": str|None}."""
        tracks = []
        limit = 50
        offset = 0
        while True:
            resp = self._sp.current_user_saved_tracks(limit=limit, offset=offset)
            for item in resp["items"]:
                track = item["track"]
                tracks.append({
                    "title": track["name"],
                    "artist": track["artists"][0]["name"] if track["artists"] else "",
                    "isrc": track.get("external_ids", {}).get("isrc"),
                })
            if resp["next"] is None:
                break
            offset += limit
        return tracks

    def get_saved_albums(self):
        """Return list of {"title": str, "artist": str, "upc": str|None}."""
        albums = []
        limit = 50
        offset = 0
        while True:
            resp = self._sp.current_user_saved_albums(limit=limit, offset=offset)
            for item in resp["items"]:
                album = item["album"]
                albums.append({
                    "title": album["name"],
                    "artist": album["artists"][0]["name"] if album["artists"] else "",
                    "upc": album.get("external_ids", {}).get("upc"),
                })
            if resp["next"] is None:
                break
            offset += limit
        return albums

    def get_followed_artists(self):
        """Return list of {"name": str}."""
        artists = []
        after = None
        while True:
            resp = self._sp.current_user_followed_artists(limit=50, after=after)
            data = resp["artists"]
            for artist in data["items"]:
                artists.append({"name": artist["name"]})
            if data["next"] is None:
                break
            after = data["cursors"]["after"]
        return artists
