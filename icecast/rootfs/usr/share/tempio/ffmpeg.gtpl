#!/usr/bin/with-contenv bashio

bashio::net.wait_for 8000
ffmpeg -hide_banner -loglevel error -nostats -re -i {{ .STREAM_URL }} {{ if eq .TRANSCODING "copy" }}-c:a copy{{ else }}-c:a libmp3lame -b:a 128k{{ end }} -ice_name "{{ .STREAM_NAME }}" -ice_description {{ .STREAM_URL }} -ice_genre "{{ .GENRE }}" -ice_url "{{ .WEBSITE_URL }}" -content_type audio/mpeg -f mp3 icecast://source:password@localhost:8000/{{ .MOUNTPOINT }}
