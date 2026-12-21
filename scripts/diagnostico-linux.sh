#!/bin/sh
# Diagnóstico de solo lectura. Muestra si el touchpad cuelga de un bus I2C (HID sobre I2C).
cat /proc/bus/input/devices | grep -i -B2 -A6 -E "touchpad|synaptics|elan"
