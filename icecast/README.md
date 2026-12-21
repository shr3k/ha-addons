# Home Assistant Add-on: Icecast

Installs the Icecast streaming server as a Home Assistant add-on.

![Supports aarch64 Architecture][aarch64-shield] ![Supports amd64 Architecture][amd64-shield]

## About

The primary reason for this fork is to work around intermittent playback interruptions experienced with internet-radio receivers based on the **Frontier Silicon** platform. Some upstream radio streams can be unreliable on these devices. The add-on relays the stations through a locally hosted Icecast server, giving the receiver a stable local stream endpoint instead of connecting directly to the original provider.

The original use case includes these Spanish radio stations:

- KISS FM CADENA
- KISS FM CANARIAS
- HIT FM

After configuring the streams in this add-on, each local Icecast stream must also be added manually to **airable.fm** as a **Personal Stream** so it can be selected on an airable-enabled radio. Adding a stream here does not automatically add it to the airable catalogue.

The add-on can pass through compatible audio streams without re-encoding (transcoding: copy), keeping CPU usage low. Optional Icecast station metadata can also be configured per stream.

This is a personal-use example; the station list and stream URLs are not built into the add-on. Configure your own sources in the Home Assistant add-on options.

## Features

- runs an Icecast server
- exposes Icecast's dashboard/admin page through the Home Assistant sidebar
- relays multiple configurable input streams to local Icecast mountpoints
- starts FFmpeg on the first listener and stops it after 60 seconds without listeners
- supports audio passthrough (copy) or MP3 transcoding (mp3)
- supports optional per-stream genre and website metadata

[aarch64-shield]: https://img.shields.io/badge/aarch64-yes-green.svg
[amd64-shield]: https://img.shields.io/badge/amd64-yes-green.svg
