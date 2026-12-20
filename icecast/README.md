# Home Assistant Add-on: Icecast

Installs the Icecast streaming server as a Home Assistant add-on.

![Supports aarch64 Architecture][aarch64-shield] ![Supports amd64 Architecture][amd64-shield]

## About

This fork is used to relay radio stations through a locally hosted Icecast server when their direct internet-radio streams are unreliable or intermittently unavailable. The local Icecast URLs provide a stable endpoint for playback devices on the home network while FFmpeg reconnects to the upstream station streams.

The original use case includes these Spanish radio stations:

- KISS FM CADENA
- KISS FM CANARIAS
- HIT FM

The add-on can pass through compatible audio streams without re-encoding (transcoding: copy), keeping CPU usage low. Optional Icecast station metadata can also be configured per stream.

This is a personal-use example; the station list and stream URLs are not built into the add-on. Configure your own sources in the Home Assistant add-on options.

## Features

- runs an Icecast server
- exposes Icecast's dashboard/admin page through the Home Assistant sidebar
- relays multiple configurable input streams to local Icecast mountpoints
- supports audio passthrough (copy) or MP3 transcoding (mp3)
- supports optional per-stream genre and website metadata

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg
