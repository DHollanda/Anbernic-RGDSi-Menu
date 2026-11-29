#!/bin/bash
# SPDX-License-Identifier: GPL-2.0
# Copyright (C) 2026 ROCKNIX (https://github.com/ROCKNIX)
# Anbernic RGDSi Menu: battery LED for the RG DS, based on ROCKNIX's battery_led_status.
# Replaces it through /storage/.config/system.d/batteryledstatus.service.d/rgdsi-menu.conf.
#
# Upper LED (green:power + red:status), discharging:
#   > 20%      green
#   20%..16%   red
#   15%..11%   red, slow blink   (500 ms)
#   10%..6%    red, faster blink (250 ms)
#   5%..3%     red, fastest blink (100 ms)
#   2%..0%     red, steady
# Charging: no blinking (red at 20% or less, green above). Full / not charging: green.
# Lower LED (amber:charging): on while charging.
#
# Blinking uses the kernel's "timer" LED trigger, so its rhythm does not depend on this loop.

. /etc/profile.d/001-functions

LED=/sys/class/leds
BAT=/sys/class/power_supply/battery

THRESHOLD_LOW=${THRESHOLD_LOW:-20}
BLINK_SLOW=${BLINK_SLOW:-15}
BLINK_FAST=${BLINK_FAST:-10}
BLINK_FASTEST=${BLINK_FASTEST:-5}
STEADY_RED=${STEADY_RED:-2}
POLL_INTERVAL=${POLL_INTERVAL:-0.25}

get_brightness() {
  case $(get_setting led.brightness) in
    mid) echo 63 ;;
    min) echo 15 ;;
    *)   echo 255 ;;
  esac
}

# $1 = green | red | blink:<ms>
led_upper() {
  case ${1} in
    green)
      echo none   > ${LED}/red:status/trigger
      echo 0      > ${LED}/red:status/brightness
      echo ${BRI} > ${LED}/green:power/brightness
    ;;
    red)
      echo 0      > ${LED}/green:power/brightness
      echo none   > ${LED}/red:status/trigger
      echo ${BRI} > ${LED}/red:status/brightness
    ;;
    blink:*)
      local ms=${1#blink:}
      echo 0      > ${LED}/green:power/brightness
      echo none   > ${LED}/red:status/trigger
      echo ${BRI} > ${LED}/red:status/brightness   # the timer blinks at the current brightness
      echo timer  > ${LED}/red:status/trigger
      echo ${ms}  > ${LED}/red:status/delay_on
      echo ${ms}  > ${LED}/red:status/delay_off
    ;;
  esac
}

led_lower() {
  echo ${1} > ${LED}/amber:charging/brightness
}

upper_for() {
  local cap=${1}
  if   (( cap <= STEADY_RED ));    then echo red
  elif (( cap <= BLINK_FASTEST )); then echo blink:100
  elif (( cap <= BLINK_FAST ));    then echo blink:250
  elif (( cap <= BLINK_SLOW ));    then echo blink:500
  elif (( cap <= THRESHOLD_LOW )); then echo red
  else echo green
  fi
}

PREV_UPPER=""
PREV_LOWER=""
PREV_BRI=""
LOOP=0

while true; do
  # led.brightness lives in system.cfg: read it every ~2 s, not on every poll
  if (( LOOP % 8 == 0 )); then BRI=$(get_brightness); fi
  LOOP=$(( LOOP + 1 ))

  read -r CAP  < ${BAT}/capacity
  read -r STAT < ${BAT}/status
  UPPER=$(upper_for ${CAP:-100})
  LOWER=0

  case ${STAT} in
    Charging)
      [[ ${UPPER} == blink:* ]] && UPPER=red
      LOWER=${BRI}
    ;;
    Discharging) : ;;
    *) UPPER=green ;;   # Full, Not charging, unknown
  esac

  if [ "${UPPER}" != "${PREV_UPPER}" ] || [ "${BRI}" != "${PREV_BRI}" ]; then
    led_upper ${UPPER}
    PREV_UPPER=${UPPER}
  fi
  if [ "${LOWER}" != "${PREV_LOWER}" ] || [ "${BRI}" != "${PREV_BRI}" ]; then
    led_lower ${LOWER}
    PREV_LOWER=${LOWER}
  fi
  PREV_BRI=${BRI}

  sleep ${POLL_INTERVAL}
done
