"""Constants for Xbox Controller Pairing."""

DOMAIN = "xbox_controller"
NAME = "Xbox Wireless Controller"

# An Xbox controller advertises over Bluetooth only while in pairing mode
# (1-6 advertisements a second, measured 2026-12-18). A normal power-on calls
# its bonded host with directed advertising, which no other receiver reports.
# So "seen recently" == "in pairing mode".
# Pairing session ends this long after the last advertisement. Was 10 s: one press of the pair button kept the controller
# advertising for minutes with gaps of 16-157 s (2026-12-18), and each gap made a "new press" (gaming mode ran 3 times).
OFF_AFTER_S = 300
FRESH_S = 10  # advertisements older than this are replayed history (e.g. at startup), not live
ON_FOR_S = 2  # the sensor is a pulse: on at the start of a session, off this long after (user 2026-12-18)
CHECK_EVERY_S = 2
EVENT = "xbox_controller_pairing"
