from __future__ import annotations

from typing import TYPE_CHECKING, final

from cartographer.adapters.k2.mcu_platform import K2McuPlatform
from cartographer.adapters.k2.warnings import clear_disconnected_warning_from_printer
from cartographer.adapters.klipper.axis_twist_compensation import KlipperAxisTwistCompensationAdapter
from cartographer.adapters.klipper.bed_mesh import KlipperBedMesh
from cartographer.adapters.klipper.configuration import KlipperConfiguration
from cartographer.adapters.klipper.gcode import KlipperGCodeDispatch
from cartographer.adapters.klipper.toolhead import KlipperToolhead
from cartographer.adapters.klipper_like.scheduler import KlipperScheduler
from cartographer.config.fields import parse
from cartographer.interfaces.configuration import GeneralConfig
from cartographer.mcu.mcu import CartographerMcu
from cartographer.runtime.adapters import Adapters

if TYPE_CHECKING:
    from configfile import ConfigWrapper as KlipperConfigWrapper


@final
class K2Adapters(Adapters):
    def __init__(self, config: KlipperConfigWrapper) -> None:
        self.printer = config.get_printer()
        self.scheduler = KlipperScheduler(self.printer.get_reactor(), self.printer.is_shutdown)

        general = parse(GeneralConfig, config)
        platform = K2McuPlatform(config, general.mcu)
        self.mcu = CartographerMcu(platform, self.scheduler)
        self.config = KlipperConfiguration(config, self.mcu, general)

        self.toolhead = KlipperToolhead(config, self.mcu)
        self.bed_mesh = KlipperBedMesh(config)
        self.gcode = KlipperGCodeDispatch(self.printer)

        self.axis_twist_compensation = None
        if config.has_section("axis_twist_compensation"):
            self.axis_twist_compensation = KlipperAxisTwistCompensationAdapter(
                config, x_offset=general.x_offset, y_offset=general.y_offset
            )

    def on_reconnect_models_validated(self) -> None:
        clear_disconnected_warning_from_printer(self.printer)
