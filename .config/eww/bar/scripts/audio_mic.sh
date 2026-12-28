#!/usr/bin/env bash

get_status() {
  audio_output=$(wpctl get-volume @DEFAULT_AUDIO_SINK@)
  if echo "$audio_output" | grep -q "MUTED"; then
    audio="muted"
  else
    audio="unmuted"
  fi

  mic_output=$(wpctl get-volume @DEFAULT_AUDIO_SOURCE@)
  if echo "$mic_output" | grep -q "MUTED"; then
    mic="muted"
  else
    mic="unmuted"
  fi

  printf '{"audio": "%s", "mic": "%s"}\n' "$audio" "$mic"
}

get_status

# A wpctl query creates client change events, so listen only for device and default changes.
LC_ALL=C pactl subscribe |
  grep -E --line-buffered "^Event '((new|change|remove)' on (sink|source)|change' on server) #[0-9]+$" |
  while IFS= read -r _; do
    get_status
  done
