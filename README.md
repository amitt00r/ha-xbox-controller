# Xbox Controller Pairing

A Home Assistant integration with one binary sensor, **Pairing mode**, that pulses
on for 2 seconds when an Xbox Wireless Controller enters Bluetooth pairing mode
(attribute `in_pairing_mode` stays true for the whole session), and an
`xbox_controller_pairing` event when it starts. Use it as a trigger: press the
controller's pair button to start a gaming setup.

Why pairing mode: the controller advertises openly only then. At a normal
power-on it calls its paired host with directed advertising, which other
receivers do not report.

One press is one trigger: a session lasts until 5 minutes without an advertisement,
because after one press the controller keeps advertising for minutes, with gaps.

Needs a Bluetooth adapter or proxy in Home Assistant. Controllers are discovered
automatically; the sensor matches one controller by its address.
