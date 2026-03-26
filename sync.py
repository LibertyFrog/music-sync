import argparse
from pathlib import Path
from spotify_client import SpotifyClient
from tidal_client import TidalClient
from matcher import Matcher

UNMATCHED_LOG = Path(__file__).parent / "unmatched.log"


def main():
    parser = argparse.ArgumentParser(description="Sync Spotify library to Tidal.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing to Tidal.")
    args = parser.parse_args()

    print("Authenticating with Spotify...")
    spotify = SpotifyClient()

    print("Authenticating with Tidal...")
    tidal = TidalClient(dry_run=args.dry_run)

    matcher = Matcher(tidal._session)

    if args.dry_run:
        print("\n[DRY RUN] No changes will be written to Tidal.\n")

    # Fetch existing Tidal favorites for skip checks
    print("Fetching existing Tidal favorites...")
    existing_tracks = tidal.get_favorite_track_ids()
    existing_albums = tidal.get_favorite_album_ids()
    existing_artists = tidal.get_followed_artist_ids()

    # Fetch Spotify library
    print("Fetching Spotify library...")
    spotify_tracks = spotify.get_saved_tracks()
    spotify_albums = spotify.get_saved_albums()
    spotify_artists = spotify.get_followed_artists()

    print(f"Found {len(spotify_tracks)} tracks, {len(spotify_albums)} albums, {len(spotify_artists)} artists on Spotify.\n")

    unmatched = []
    counts = {"tracks": 0, "albums": 0, "artists": 0}
    skipped = {"tracks": 0, "albums": 0, "artists": 0}

    # Sync artists
    print(f"Processing {len(spotify_artists)} artists...")
    for artist in spotify_artists:
        tidal_id = matcher.find_artist(artist)
        if tidal_id is None:
            unmatched.append(f'[ARTIST] "{artist["name"]}" — not found on Tidal')
        elif tidal_id in existing_artists:
            skipped["artists"] += 1
        else:
            tidal.follow_artist(tidal_id)
            counts["artists"] += 1

    # Sync albums
    print(f"Processing {len(spotify_albums)} albums...")
    for album in spotify_albums:
        tidal_id = matcher.find_album(album)
        if tidal_id is None:
            unmatched.append(f'[ALBUM] "{album["title"]}" by {album["artist"]} — not found on Tidal')
        elif tidal_id in existing_albums:
            skipped["albums"] += 1
        else:
            tidal.add_album(tidal_id)
            counts["albums"] += 1

    # Sync tracks
    print(f"Processing {len(spotify_tracks)} tracks...")
    for track in spotify_tracks:
        tidal_id = matcher.find_track(track)
        if tidal_id is None:
            unmatched.append(f'[TRACK] "{track["title"]}" by {track["artist"]} — not found on Tidal')
        elif tidal_id in existing_tracks:
            skipped["tracks"] += 1
        else:
            tidal.add_track(tidal_id)
            counts["tracks"] += 1

    # Write unmatched log
    if unmatched:
        UNMATCHED_LOG.write_text("\n".join(unmatched) + "\n")
        print(f"\nUnmatched items written to {UNMATCHED_LOG}")

    # Summary
    action = "Would add" if args.dry_run else "Added"
    print(
        f"\n{action}: {counts['artists']} artists, {counts['albums']} albums, {counts['tracks']} tracks."
    )
    print(
        f"Skipped (already in Tidal): {skipped['artists']} artists, {skipped['albums']} albums, {skipped['tracks']} tracks."
    )
    if unmatched:
        print(f"Unmatched: {len(unmatched)} items (see unmatched.log)")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted.")
