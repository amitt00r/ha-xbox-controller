"""Binary sensor: a pulse when the controller is switched on (starts advertising after a silence)."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.components import bluetooth
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.util import dt as dt_util

from .const import CHECK_EVERY_S, DOMAIN, EVENT, FRESH_S, NAME, OFF_AFTER_S, ON_FOR_S

try:
    from homeassistant.components.bluetooth import MONOTONIC_TIME as _now
except ImportError:  # older cores
    from bluetooth_data_tools import monotonic_time_coarse as _now

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, add: AddEntitiesCallback
) -> None:
    add([PairingSensor(entry.data[CONF_ADDRESS])])


class PairingSensor(BinarySensorEntity):
    """A pulse: on for ON_FOR_S at the start of a session, then off.

    A session runs from the first advertisement until OFF_AFTER_S after the
    last one (attribute `in_pairing_mode`, kept for its name; it means "advertising":
    switched on and searching, or pairing); the sensor turns on again only for
    a new session, so one press of the Xbox button is one trigger.
    Start and end are also decided by polling the last advertisement's time, not only by
    callbacks, because HA skips callbacks for advertisements whose data did not
    change (only RSSI), while it still updates the history time. The controller sends
    the same data every time it is switched on, so a callback alone could miss a new session.
    Advertisements older than FRESH_S are ignored, so the history HA replays
    when the callback is registered (e.g. at startup) never turns it on.
    """

    _attr_has_entity_name = True
    _attr_translation_key = "pairing"
    _attr_icon = "mdi:microsoft-xbox-controller"
    _attr_should_poll = False

    def __init__(self, address: str) -> None:
        self._address = address
        self._attr_unique_id = f"{address}_pairing"
        self._attr_is_on = False
        self._rssi: int | None = None
        self._source: str | None = None
        self._last_seen = None
        self._active = False  # in a pairing session
        self._pulse_cancel = None
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, address)},
            identifiers={(DOMAIN, address)},
            name=NAME,
            manufacturer="Microsoft",
            model="Xbox Wireless Controller",
        )

    @property
    def extra_state_attributes(self):
        return {
            "address": self._address,
            "rssi": self._rssi,
            "source": self._source,
            "last_seen": self._last_seen,
            "in_pairing_mode": self._active,
        }

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            bluetooth.async_register_callback(
                self.hass,
                self._on_advertisement,
                bluetooth.BluetoothCallbackMatcher(
                    address=self._address, connectable=False
                ),
                bluetooth.BluetoothScanningMode.ACTIVE,
            )
        )
        self.async_on_remove(
            async_track_time_interval(
                self.hass, self._check, timedelta(seconds=CHECK_EVERY_S)
            )
        )

    @callback
    def _on_advertisement(
        self,
        info: bluetooth.BluetoothServiceInfoBleak,
        change: bluetooth.BluetoothChange,
    ) -> None:
        if _now() - info.time > FRESH_S:
            return  # replayed history, not a live advertisement
        self._rssi, self._source = info.rssi, info.source
        self._last_seen = dt_util.utcnow().isoformat()
        if not self._active:
            self._start(info)

    @callback
    def _start(self, info: bluetooth.BluetoothServiceInfoBleak) -> None:
        self._active = True
        self._attr_is_on = True
        self._pulse_cancel = async_call_later(
            self.hass, ON_FOR_S, self._pulse_end
        )
        _LOGGER.info("%s switched on (rssi %s)", self._address, info.rssi)
        self.hass.bus.async_fire(
            EVENT,
            {"address": self._address, "rssi": info.rssi, "source": info.source},
        )
        self.async_write_ha_state()  # once per session; _check keeps rssi fresh

    async def async_will_remove_from_hass(self) -> None:
        if self._pulse_cancel:
            self._pulse_cancel()

    @callback
    def _pulse_end(self, _now_dt=None) -> None:
        self._pulse_cancel = None
        self._attr_is_on = False
        self.async_write_ha_state()

    @callback
    def _check(self, _now_dt=None) -> None:
        info = bluetooth.async_last_service_info(
            self.hass, self._address, connectable=False
        )
        if not self._active:
            if info is not None and _now() - info.time <= FRESH_S:
                self._rssi, self._source = info.rssi, info.source
                self._last_seen = dt_util.utcnow().isoformat()
                self._start(info)  # live again, but HA sent no callback (same data)
            return
        if info is None or _now() - info.time > OFF_AFTER_S:
            self._active = False
            self.async_write_ha_state()
        elif info.rssi != self._rssi:
            self._rssi = info.rssi
            self._last_seen = dt_util.utcnow().isoformat()
            self.async_write_ha_state()
