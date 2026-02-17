"""Use case: CreateOrderUseCase. Creates a new Order."""

from rage_business_core.bases.use_case_base import UseCaseBase
from rage_business_core.core_types.result import Result
from rage_business_core.interfaces.id_generator_port import IdGeneratorPort
from rage_business_core.event_bus import EventBus
from application.commands.create_order_command import CreateOrderCommand
from application.ports.order_repository_port import OrderRepositoryPort
from domain.entities.order import Order
from domain.events.order_created import OrderCreated


class CreateOrderUseCase(UseCaseBase):
    """Creates a new Order. Validates, saves, and emits event."""

    def __init__(
        self,
        repo: OrderRepositoryPort,
        id_generator: IdGeneratorPort,
        event_bus: EventBus,
    ):
        self._repo = repo
        self._id_gen = id_generator
        self._event_bus = event_bus

    def _execute(self, command: CreateOrderCommand) -> Result:
        entity = Order(
            id=self._id_gen.generate(),
            name=command.name.strip(),
        )

        save_result = self._repo.save(entity)
        if save_result.is_err():
            return save_result

        self._event_bus.emit(OrderCreated(order_id=entity.id, name=entity.name))
        return Result.ok(entity)
