"""Incoming adapter: Order Console. Interactive menu for Order."""

from rage_business_core.mocks.console_runner import ConsoleRunner
from rage_business_core.mocks.console_presenter import ConsolePresenter
from application.commands.create_order_command import CreateOrderCommand
from application.queries.list_orders_query import ListOrdersQuery
from application.queries.get_order_query import GetOrderQuery


def register_order_actions(runner: ConsoleRunner, container) -> None:
    """Register Order actions in the console runner.

    Call from main.py:
        from platform.incoming.order_console import register_order_actions
        register_order_actions(runner, container)
    """
    presenter = runner.presenter

    def create_order():
        name = ConsoleRunner.prompt("Name")
        if not name:
            presenter.warning("Name is required.")
            return
        command = CreateOrderCommand(name=name)
        result = container.get_create_order_use_case().execute(command)
        if result.is_ok():
            entity = result.unwrap()
            presenter.success("Order created", {"id": entity.id, "name": entity.name})
        else:
            presenter.error("Failed to create Order", result.unwrap_err())

    def list_orders():
        query = ListOrdersQuery()
        result = container.get_list_orders_use_case().execute(query)
        if result.is_ok():
            data = result.unwrap()
            items = data.items if hasattr(data, "items") else data
            if not items:
                presenter.info("No orders found.")
                return
            rows = [[str(getattr(i, "id", "")), str(getattr(i, "name", ""))] for i in items]
            presenter.table(["ID", "Name"], rows)
        else:
            presenter.error("Failed to list orders", result.unwrap_err())

    def get_order_by_id():
        order_id = ConsoleRunner.prompt("Order ID")
        if not order_id:
            presenter.warning("ID is required.")
            return
        query = GetOrderQuery(order_id=order_id)
        result = container.get_get_order_use_case().execute(query)
        if result.is_ok():
            entity = result.unwrap()
            presenter.success("Order found", {"id": entity.id, "name": entity.name})
        else:
            presenter.error("Order not found", result.unwrap_err())

    def delete_order():
        order_id = ConsoleRunner.prompt("Order ID to delete")
        if not order_id:
            presenter.warning("ID is required.")
            return
        if ConsoleRunner.prompt_confirm(f"Delete Order '{order_id}'?"):
            repo = container.get_order_repository()
            result = repo.delete(order_id)
            presenter.result(result, "Order deleted")

    runner.register_action("Create Order", create_order)
    runner.register_action("List Orders", list_orders)
    runner.register_action("Get Order by ID", get_order_by_id)
    runner.register_action("Delete Order", delete_order)
