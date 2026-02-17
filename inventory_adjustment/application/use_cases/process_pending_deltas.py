"""Use case: ProcessPendingDeltasUseCase. Deps: domain + ports only."""

from rage_business_core.core_types.result import Result
from rage_business_core.event_bus import EventBus
from application.commands.process_deltas_command import ProcessDeltasCommand
from application.ports.inventory_api_port import InventoryApiPort
from application.ports.delta_repository_port import DeltaRepositoryPort
from application.use_cases.verify_blackout_period import VerifyBlackoutPeriodUseCase
from domain.events.deltas_processed import DeltasProcessed
from domain.events.adjustment_failed import AdjustmentFailed


class ProcessPendingDeltasUseCase:
    """Use case: ProcessPendingDeltas. Process all pending deltas one by one."""

    def __init__(
        self,
        inventory_api: InventoryApiPort,
        delta_repo: DeltaRepositoryPort,
        event_bus: EventBus,
        verify_blackout: VerifyBlackoutPeriodUseCase,
    ):
        """Inject ports only."""
        self._inventory_api = inventory_api
        self._delta_repo = delta_repo
        self._event_bus = event_bus
        self._verify_blackout = verify_blackout

    def execute(self, command: ProcessDeltasCommand) -> Result[dict, str]:
        """Process all pending deltas one by one. Returns Result[dict, str] with counts."""
        # Verify we're not in blackout (cron should only run when blackout ends)
        blackout_result = self._verify_blackout.execute()
        if blackout_result.is_err():
            return blackout_result

        if blackout_result.unwrap():
            return Result.err("Cannot process deltas during blackout period")

        # Get all pending deltas
        deltas_result = self._delta_repo.get_all_pending()
        if deltas_result.is_err():
            return deltas_result

        deltas = deltas_result.unwrap()
        processed_count = 0
        failed_count = 0

        # Process one by one (API doesn't support batch)
        for delta in deltas:
            # Get current quantity from API
            item_result = self._inventory_api.get_item(delta.item_id)
            if item_result.is_err():
                failed_count += 1
                error_event = AdjustmentFailed(item_id=delta.item_id, error_message=f"Failed to get item: {item_result.unwrap_err()}")
                self._event_bus.emit(error_event)
                continue

            current_item = item_result.unwrap()
            new_quantity = current_item.current_quantity + delta.delta

            # Update quantity
            update_result = self._inventory_api.update_quantity(delta.item_id, new_quantity)
            if update_result.is_err():
                failed_count += 1
                error_event = AdjustmentFailed(item_id=delta.item_id, error_message=f"Failed to update: {update_result.unwrap_err()}")
                self._event_bus.emit(error_event)
                continue

            # Delete processed delta
            delete_result = self._delta_repo.delete(delta.id)
            if delete_result.is_err():
                # Log but don't fail - adjustment is applied
                pass

            processed_count += 1

        # Emit event
        event = DeltasProcessed(processed_count=processed_count, failed_count=failed_count)
        self._event_bus.emit(event)

        return Result.ok({"processed": processed_count, "failed": failed_count})
