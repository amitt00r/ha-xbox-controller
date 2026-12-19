"""Constants for Xbox Controller Pairing."""

DOMAIN = "xbox_controller"
NAME = "Xbox Wireless Controller"

# An Xbox controller advertises openly whenever it is on and looking for its host: after a plain press of the Xbox
# button (slow flash) as well as in pairing mode (fast flash); both look the same here (measured 2026-12-19). Connected
# or off, it is silent. With its host (the PC) on it connects in ~3 s; with the host off it searches ~2.4 min, then
# switches itself off. So "heard after a silence" == "the controller was just switched on".
# A session ends this long after the last advertisement. 2026-12-19: 20 s (was 300 s, which swallowed a retry: off,
# on again within 5 min = no trigger). Five test presses that day showed no silence over ~12 s while searching.
# 2026-12-18 had gaps of 16-157 s in one press (gaming mode ran 3 times with 10 s); if that comes back, raise this.
OFF_AFTER_S = 20
FRESH_S = 10  # advertisements older than this are replayed history (e.g. at startup), not live
ON_FOR_S = 2  # the sensor is a pulse: on at the start of a session, off this long after (user 2026-12-18)
CHECK_EVERY_S = 2
EVENT = "xbox_controller_pairing"
