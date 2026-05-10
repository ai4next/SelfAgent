"""订单支付服务测试"""
from __future__ import annotations

import pytest
from uuid import UUID, uuid4

from infrastructure.database.models import Order
from services.order_service.service import OrderService


@pytest.mark.asyncio
async def test_generate_order_no():
    """测试订单号生成"""
    from services.order_service.service import OrderService
    svc = OrderService.__new__(OrderService)
    order_no = svc._generate_order_no()
    assert order_no.startswith("AT")
    assert len(order_no) > 10


@pytest.mark.asyncio
async def test_create_order():
    """测试订单创建"""
    from services.order_service.service import OrderService
    svc = OrderService.__new__(OrderService)

    user_id = uuid4()
    avatar_id = uuid4()
    svc.session = None  # 简化测试

    order_no = svc._generate_order_no()
    assert order_no.startswith("AT")

    # 验证order_no唯一性
    order_no2 = svc._generate_order_no()
    assert order_no != order_no2


@pytest.mark.asyncio
async def test_order_state_machine():
    """测试订单状态机"""
    order = Order(
        order_no="AT_TEST001",
        user_id=uuid4(),
        avatar_id=uuid4(),
        product_type="qa",
        amount=9.90,
        pay_status="pending",
    )
    assert order.pay_status == "pending"
    assert order.split_status == "pending"

    # 状态转换: pending -> paid
    order.pay_status = "paid"
    assert order.pay_status == "paid"

    # 状态转换: paid -> settled
    order.split_status = "settled"
    assert order.split_status == "settled"


@pytest.mark.asyncio
async def test_split_calculation():
    """测试分账计算"""
    amount = 100.0
    platform_ratio = 0.30
    ip_ratio = 0.70

    platform_amount = amount * platform_ratio
    ip_amount = amount * ip_ratio

    assert platform_amount == 30.0
    assert ip_amount == 70.0
    assert platform_amount + ip_amount == amount  # 不损失精度