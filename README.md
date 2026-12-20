# Martin's Home Assistant Add-ons

A personal collection of Home Assistant add-ons, including a customized Icecast add-on.

## Icecast

The Icecast add-on relays internet-radio stations through a local Icecast server. Its primary purpose is to avoid intermittent playback interruptions on internet radios based on the **Frontier Silicon** platform by providing stable local stream URLs instead of relying on direct connections to upstream radio streams.

After configuring the streams in the add-on, each local Icecast URL must also be added manually to **airable.fm** as a **Personal Stream**. The add-on does not register streams with airable automatically.

The original use case includes KISS FM CADENA, KISS FM CANARIAS and HIT FM. See the [Icecast add-on README](icecast/README.md) and [documentation](icecast/DOCS.md) for configuration details.

## Installation

Go to **Settings** -> **Add-ons** -> **ADD-ON STORE**.

Click the three dots in the top-right corner and select **Repositories**.

Add this repository:

`https://github.com/shr3k/ha-addons`

Click **ADD**, then **CLOSE**.

## Credits

The Icecast logo comes from [the Icecast project](https://gitlab.xiph.org/xiph/icecast-server/).
