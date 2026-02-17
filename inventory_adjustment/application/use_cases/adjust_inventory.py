"""Use case: AdjustInventoryUseCase. Deps: domain + ports only."""

from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.clock_port import ClockPort
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort
from rage_business_core.event_bus import EventBus
from application.commands.adjust_inventory_command import AdjustInventoryCommand
from application.ports.inventory_api_port import InventoryApiPort
from application.ports.delta_repository_port import DeltaRepositoryPort
from application.ports.notification_port import NotificationPort
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase
from domain.entities.pending_delta import PendingDelta
from domain.events.inventory_adjusted import InventoryAdjusted
from domain.events.delta_saved import DeltaSaved
from domain.events.adjustment_failed import AdjustmentFailed


class AdjustInventoryUseCase:
    """Use case: AdjustInventory. Adjust inventory quantity."""

    def __init__(
        self,
        inventory_api: InventoryApiPort,
        delta_repo: DeltaRepositoryPort,
        notification: NotificationPort,
        clock: ClockPort,
        id_generator: IdGeneratorPort,
        event_bus: EventBus,
        verify_blackout: VerifyBlackoutPeriodUseCase,
    ):
        """Inject ports only."""
        self._inventory_api = inventory_api
        self._delta_repo = delta_repo
        self._notification = notification
        self._clock = clock
        self._id_generator = id_generator
        self._event_bus = event_bus
        self._verify_blackout = verify_blackout

    def execute(self, command: AdjustInventoryCommand) -> Result[bool, str]:
        """Execute inventory adjustment. Returns Result[bool, str]."""
        # Check if in blackout period
        blackout_result = self._verify_blackout.execute()
        if blackout_result.is_err():
            return blackout_result

        in_blackout = blackout_result.unwrap()

        if in_blackout:
            # Save delta and notify UI
            delta = command.new_quantity - command.current_quantity
            delta_id = self._id_generator.generate()

            pending_delta = PendingDelta(
                id=delta_id,
                item_id=command.item_id,
                delta=delta,
                created_at=self._clock.now_utc(),
            )

            save_result = self._delta_repo.save(pending_delta)
            if save_result.is_err():
                error_event = AdjustmentFailed(item_id=command.item_id, error_message=f"Failed to save delta: {save_result.unwrap_err()}")
                self._event_bus.emit(error_event)
                self._notification.notify_error(command.item_id, save_result.unwrap_err())
                return save_result

            # Notify UI
            notify_result = self._notification.notify_delta_saved(command.item_id, delta)
            if notify_result.is_err():
                # Log but don't fail - delta is saved
                pass

            # Emit event
            event = DeltaSaved(item_id=command.item_id, delta=delta, delta_id=delta_id)
            self._event_bus.emit(event)

            return Result.ok(True)

        else:
            # Not in blackout - update directly
            update_result = self._inventory_api.update_quantity(command.item_id, command.new_quantity)
            if update_result.is_err():
                error_event = AdjustmentFailed(item_id=command.item_id, error_message=update_result.unwrap_err())
                self._event_bus.emit(error_event)
                self._notification.notify_error(command.item_id, update_result.unwrap_err())
                return update_result

            # Notify UI
            notify_result = self._notification.notify_adjustment_applied(command.item_id, command.new_quantity)
            if notify_result.is_err():
                # Log but don't fail - adjustment is applied
                pass

            # Emit event
            event = InventoryAdjusted(item_id=command.item_id, old_quantity=command.current_quantity, new_quantity=command.new_quantity)
            self._event_bus.emit(event)

            return Result.ok(True)
