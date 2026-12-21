# Home Assistant Add-on: Icecast

## Purpose and example use case

The primary reason for this fork is to work around intermittent playback interruptions experienced with internet-radio receivers based on the **Frontier Silicon** platform. Some upstream radio streams can be unreliable on these devices. This add-on relays the stations through a local Icecast server, so the receiver plays the local relay rather than connecting directly to the original provider.

The original use case is based on three Spanish stations:

- **KISS FM CADENA**
- **KISS FM CANARIAS**
- **HIT FM**

After configuring a stream in this add-on, you must also add its local Icecast URL manually to **airable.fm** as a **Personal Stream**. This makes the relay available in the airable interface on a compatible radio. The add-on does not automatically register streams with airable, and a Personal Stream is separate from the station's entry in the airable catalogue.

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

### Adding streams to airable.fm

For each configured stream:

1. Determine its local Icecast URL using the Home Assistant IP address, port, and mountpoint (for example, `http://192.168.50.101:8000/kissfm.mp3`).
2. Add that URL in airable.fm as a **Personal Stream**.
3. Select the Personal Stream on the radio through its airable interface.

This is a separate manual step; configuring the Home Assistant add-on alone does not make the stream appear in airable.

### Local stream URLs

FFmpeg starts on demand when the first player requests a configured mountpoint. This avoids continuously downloading and transcoding every source when nobody is listening. The first request waits for the source to connect and the Icecast mountpoint to become ready; this can take up to 20 seconds. If the source cannot be reached or the mountpoint does not become ready in that time, the request fails and can be retried after the source is available.

When the last listener disconnects, FFmpeg keeps the stream alive for 60 seconds. If no listener reconnects during that period, FFmpeg stops. A later request starts it again. The local stream URL and port do not change.

The mountpoint is the HTTP endpoint served by the local Icecast server. Clients on the home network play:

http://<HA_IP_ADDRESS>:8000/<MOUNTPOINT>

For example, if Home Assistant is at 192.168.50.101, the KISS FM CADENA endpoint is:

http://192.168.50.101:8000/kissfm.mp3

Each mountpoint must be unique and contain no spaces.

## Icecast administration

The admin/relay/source password in the default configuration is password.

Icecast documentation: https://www.icecast.org/docs/icecast-trunk/
