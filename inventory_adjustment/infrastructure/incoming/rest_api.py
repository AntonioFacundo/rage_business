"""Incoming adapter: REST API using FastAPI."""

# from fastapi import FastAPI, HTTPException, Depends
# from pydantic import BaseModel
# from application.use_cases.adjust_inventory import AdjustInventoryUseCase
# from application.use_cases.process_pending_deltas import ProcessPendingDeltasUseCase
# from application.commands.adjust_inventory_command import AdjustInventoryCommand
# from application.commands.process_deltas_command import ProcessDeltasCommand
# from kernel.container import get_adjust_inventory_use_case, get_process_deltas_use_case


# class AdjustInventoryRequest(BaseModel):
#     item_id: str
#     current_quantity: int
#     new_quantity: int
#
#
# class AdjustInventoryResponse(BaseModel):
#     success: bool
#     message: str
#
#
# def create_app() -> FastAPI:
#     """Create FastAPI app with routes."""
#     app = FastAPI(title="Inventory Adjustment API")
#
#     @app.post("/inventory/adjust", response_model=AdjustInventoryResponse)
#     def adjust_inventory(
#         request: AdjustInventoryRequest,
#         use_case: AdjustInventoryUseCase = Depends(get_adjust_inventory_use_case)
#     ):
#         """Adjust inventory endpoint."""
#         command = AdjustInventoryCommand(
#             item_id=request.item_id,
#             current_quantity=request.current_quantity,
#             new_quantity=request.new_quantity
#         )
#         result = use_case.execute(command)
#         if result.is_err():
#             raise HTTPException(status_code=400, detail=result.unwrap_err())
#         return AdjustInventoryResponse(success=True, message="Adjustment processed")
#
#     @app.post("/deltas/process")
#     def process_deltas(
#         use_case: ProcessPendingDeltasUseCase = Depends(get_process_deltas_use_case)
#     ):
#         """Process pending deltas endpoint (for cron)."""
#         command = ProcessDeltasCommand()
#         result = use_case.execute(command)
#         if result.is_err():
#             raise HTTPException(status_code=400, detail=result.unwrap_err())
#         counts = result.unwrap()
#         return {"processed": counts["processed"], "failed": counts["failed"]}
#
#     return app

# Placeholder - implement when FastAPI is available
pass
