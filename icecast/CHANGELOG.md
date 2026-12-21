# Changelog

## 0.3.1

- Start FFmpeg only when a configured stream is requested, then stop it after 60 seconds with no listeners.
- Keep the existing Icecast stream URL and port unchanged.

## 0.3.0

- Add optional per-stream Icecast genre and website URL metadata.

## 0.2.0

- Add optional per-stream audio transcoding mode (`copy` or `mp3`).

## 0.1.0

- initial version
