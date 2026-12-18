"""Constants for Xbox Controller Pairing."""

DOMAIN = "xbox_controller"
NAME = "Xbox Wireless Controller"

# An Xbox controller advertises over Bluetooth only while in pairing mode
# (1-6 advertisements a second, measured 2026-12-18). A normal power-on calls
# its bonded host with directed advertising, which no other receiver reports.
# So "seen recently" == "in pairing mode".
OFF_AFTER_S = 10  # pairing session ends this long after the last advertisement
ON_FOR_S = 2  # the sensor is a pulse: on at the start of a session, off this long after (user 2026-12-18)
CHECK_EVERY_S = 2
EVENT = "xbox_controller_pairing"
