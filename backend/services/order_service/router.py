"""订单支付API路由"""
from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.database.session import get_session
from services.order_service.service import OrderService

router = APIRouter(prefix="/api/v1/orders", tags=["订单支付"])


@router.post("")
async def create_order(
    user_id: UUID,
    avatar_id: UUID,
    product_type: str,
    amount: float,
    product_name: str | None = None,
    session: AsyncSession = Depends(get_session),
):
    """创建订单"""
    service = OrderService(session)
    order = await service.create_order(user_id, avatar_id, product_type, amount, product_name)
    return {
        "code": 0,
        "message": "success",
        "data": {
            "order_id": str(order.id),
            "order_no": order.order_no,
            "amount": float(order.amount),
            "pay_status": order.pay_status,
            "product_type": order.product_type,
            "created_at": order.created_at.isoformat(),
        },
    }


@router.post("/{order_id}/pay")
async def initiate_payment(
    order_id: UUID,
    pay_channel: str = "wechat",
    session: AsyncSession = Depends(get_session),
):
    """发起支付"""
    service = OrderService(session)
    result = await service.initiate_payment(order_id, pay_channel)
    return {"code": 0, "message": "success", "data": result}


@router.post("/{order_id}/mock-callback")
async def mock_pay_callback(
    order_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    """模拟支付回调（开发环境使用）"""
    service = OrderService(session)
    order = await service.get_order(order_id)
    order = await service.confirm_payment(order.order_no, f"MOCK_{order.order_no}")
    return {
        "code": 0,
        "message": "success",
        "data": {
            "order_id": str(order.id),
            "order_no": order.order_no,
            "pay_status": order.pay_status,
            "pay_time": order.pay_time.isoformat() if order.pay_time else None,
        },
    }


@router.post("/pay-callback")
async def pay_callback(
    channel: str = "wechat",
    data: dict = {},
    session: AsyncSession = Depends(get_session),
):
    """支付回调（微信/支付宝通知）"""
    service = OrderService(session)
    result = await service.handle_pay_callback(channel, data)
    return result


@router.get("/{order_id}")
async def get_order(order_id: UUID, session: AsyncSession = Depends(get_session)):
    """查询订单"""
    service = OrderService(session)
    order = await service.get_order(order_id)
    return {
        "code": 0,
        "message": "success",
        "data": {
            "id": str(order.id),
            "order_no": order.order_no,
            "product_type": order.product_type,
            "amount": float(order.amount),
            "pay_channel": order.pay_channel,
            "pay_status": order.pay_status,
            "pay_time": order.pay_time.isoformat() if order.pay_time else None,
            "split_status": order.split_status,
            "split_amount": float(order.split_amount) if order.split_amount else None,
            "created_at": order.created_at.isoformat(),
        },
    }


@router.get("")
async def list_orders(
    user_id: UUID,
    page: int = 1,
    size: int = 20,
    session: AsyncSession = Depends(get_session),
):
    """用户订单列表"""
    service = OrderService(session)
    orders, total = await service.get_user_orders(user_id, page, size)
    return {
        "code": 0,
        "message": "success",
        "data": [
            {
                "id": str(o.id),
                "order_no": o.order_no,
                "product_type": o.product_type,
                "product_name": o.product_name,
                "amount": float(o.amount),
                "pay_status": o.pay_status,
                "pay_time": o.pay_time.isoformat() if o.pay_time else None,
                "created_at": o.created_at.isoformat(),
            }
            for o in orders
        ],
        "total": total,
    }


@router.post("/{order_id}/settle")
async def settle_order(order_id: UUID, session: AsyncSession = Depends(get_session)):
    """结算分账"""
    service = OrderService(session)
    result = await service.settle_revenue(order_id)
    return {"code": 0, "message": "success", "data": result}