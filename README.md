# Xbox Controller Pairing

A Home Assistant integration with one binary sensor, **Pairing mode**, that pulses
on for 2 seconds when an Xbox Wireless Controller is switched on (attribute
`in_pairing_mode` stays true while it advertises), and an `xbox_controller_pairing`
event at the same moment. Use it as a trigger: press the Xbox button to start a
gaming setup. (The names are from 1.x, when it was thought to need pairing mode.)

The controller advertises over Bluetooth while it searches for its host, after a
plain press of the Xbox button (slow flash) as well as in pairing mode (fast
flash); once connected, or off, it is silent. With its host on it connects within
a few seconds; with the host off it searches for about 2.4 minutes, then switches
itself off.

One press is one trigger: a session lasts until 20 seconds without an advertisement.
To trigger again, switch the controller off, wait 20 seconds, and press the Xbox button.

Needs a Bluetooth adapter or proxy in Home Assistant. Controllers are discovered
automatically; the sensor matches one controller by its address.
