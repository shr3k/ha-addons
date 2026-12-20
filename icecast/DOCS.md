# Home Assistant Add-on: Icecast

## Purpose and example use case

This fork is used to relay internet-radio stations through a local Icecast server when their direct streams are unreliable or intermittently unavailable. Playback devices use the local Icecast mountpoints instead of connecting directly to the upstream providers. FFmpeg handles the upstream connection and publishes each station to Icecast.

The original use case is based on three Spanish stations:

- **KISS FM CADENA**
- **KISS FM CANARIAS**
- **HIT FM**

The station URLs below are examples from this setup, not mandatory defaults. Replace them with the current stream URLs available to you.

## Configuration

In addition to starting an Icecast server on port 8000, the add-on can push multiple input streams to the Icecast server using FFmpeg.

### Example configuration

~~~yaml
streams:
  - name: KISS FM CADENA
    mountpoint: kissfm.mp3
    stream_url: http://kissfm.kissfmradio.cires21.com/kissfm.mp3
    transcoding: copy
    genre: Pop
    website_url: https://www.kissfm.es/

  - name: KISS FM CANARIAS
    mountpoint: kissfmcanarias.mp3
    stream_url: http://kissfmcanarias.kissfmradio.cires21.com/kissfmcanarias.mp3
    transcoding: copy
    genre: Pop
    website_url: https://www.kissfm.es/

  - name: HIT FM
    mountpoint: hitfm.mp3
    stream_url: https://hitfm.kissfmradio.cires21.com/hitfm.mp3
    transcoding: copy
    genre: Dance / Pop
    website_url: https://www.hitfm.es/
~~~

### Audio handling

- **transcoding: copy** passes the incoming audio through without re-encoding. This minimizes CPU usage and preserves the source audio. Use it when the upstream codec is compatible with the MP3 Icecast output.
- **transcoding: mp3** encodes the audio as MP3 at 128 kbps. This is the default when the option is omitted and is useful when the input format needs conversion.

### Station metadata

The optional genre and website_url settings are sent to Icecast as station metadata (icy-genre and icy-url). The stream name is sent as icy-name.

These ICY fields describe the stream; they do not carry station artwork. In the setup described above, the radio's station logos are provided by the airable station catalogue, not by the locally relayed MP3 stream. A user-created Personal Stream in airable should therefore not be expected to inherit the catalogue station's logo.

### Local stream URLs

The mountpoint is the HTTP endpoint served by the local Icecast server. Clients on the home network play:

http://<HA_IP_ADDRESS>:8000/<MOUNTPOINT>

For example, if Home Assistant is at 192.168.50.101, the KISS FM CADENA endpoint is:

http://192.168.50.101:8000/kissfm.mp3

Each mountpoint must be unique and contain no spaces.

## Icecast administration

The admin/relay/source password in the default configuration is password.

Icecast documentation: https://www.icecast.org/docs/icecast-trunk/
