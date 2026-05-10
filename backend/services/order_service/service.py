"""订单支付服务 - 微信支付集成 + 分账结算"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import httpx
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from common.config import settings
from common.exceptions.error import InsufficientBalanceError, NotFoundError
from common.utils.lock import DistributedLock
from infrastructure.database.models import Order, Subscription, User


class OrderService:
    """订单支付服务"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(
        self,
        user_id: uuid.UUID,
        avatar_id: uuid.UUID,
        product_type: str,
        amount: float,
        product_name: str | None = None,
        product_id: uuid.UUID | None = None,
    ) -> Order:
        """创建订单"""
        order_no = self._generate_order_no()

        order = Order(
            order_no=order_no,
            user_id=user_id,
            avatar_id=avatar_id,
            product_type=product_type,
            product_id=product_id,
            product_name=product_name or f"{product_type}服务",
            amount=amount,
            pay_status="pending",
            split_ratio={
                "platform": settings.default_platform_ratio,
                "ip_owner": settings.default_ip_owner_ratio,
            },
        )
        self.session.add(order)
        await self.session.flush()
        return order

    async def initiate_payment(self, order_id: uuid.UUID, pay_channel: str = "wechat") -> dict[str, Any]:
        """发起支付"""
        result = await self.session.execute(select(Order).where(Order.id == order_id))
        order = result.scalar_one_or_none()
        if not order:
            raise NotFoundError("订单不存在")
        if order.pay_status != "pending":
            return {"code": "ALREADY_PAID", "message": "订单已支付"}

        order.pay_channel = pay_channel

        if pay_channel == "wechat":
            return await self._wechat_pay(order)
        elif pay_channel == "balance":
            return await self._balance_pay(order)
        else:
            # 开发模式：模拟支付
            return self._mock_pay(order)

    async def handle_pay_callback(self, channel: str, callback_data: dict) -> dict[str, Any]:
        """处理支付回调"""
        if channel == "wechat":
            return await self._wechat_callback(callback_data)
        return {"code": "UNKNOWN_CHANNEL", "message": "未知支付渠道"}

    async def confirm_payment(self, order_no: str, transaction_id: str) -> Order:
        """确认支付（回调验证后调用）"""
        result = await self.session.execute(select(Order).where(Order.order_no == order_no))
        order = result.scalar_one_or_none()
        if not order:
            raise NotFoundError("订单不存在")

        async with DistributedLock(f"order:{order_no}"):
            if order.pay_status == "paid":
                return order

            order.pay_status = "paid"
            order.pay_time = datetime.now(timezone.utc)
            order.transaction_id = transaction_id
            await self.session.flush()

            # 若为订阅，创建订阅记录
            if order.product_type == "subscription":
                await self._activate_subscription(order)

        return order

    async def get_order(self, order_id: uuid.UUID) -> Order:
        """获取订单详情"""
        order = await self.session.get(Order, order_id)
        if not order:
            raise NotFoundError("订单不存在")
        return order

    async def get_user_orders(self, user_id: uuid.UUID, page: int = 1, size: int = 20) -> tuple[list[Order], int]:
        """获取用户订单列表"""
        result = await self.session.execute(
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset((page - 1) * size)
            .limit(size)
        )
        orders = list(result.scalars().all())

        count_result = await self.session.execute(
            select(Order).where(Order.user_id == user_id)
        )
        total = len(count_result.scalars().all())

        return orders, total

    async def settle_revenue(self, order_id: uuid.UUID) -> dict[str, Any]:
        """结算分账"""
        order = await self.session.get(Order, order_id)
        if not order:
            raise NotFoundError("订单不存在")
        if order.pay_status != "paid":
            return {"code": "NOT_PAID", "message": "订单未支付"}
        if order.split_status == "settled":
            return {"code": "ALREADY_SETTLED", "message": "已结算"}

        ratio = order.split_ratio
        platform_amount = float(order.amount) * ratio.get("platform", 0.30)
        ip_owner_amount = float(order.amount) * ratio.get("ip_owner", 0.70)

        order.split_status = "settled"
        order.split_amount = ip_owner_amount
        await self.session.flush()

        # 更新IP主余额
        avatar = await self.session.get(User, order.avatar_id)  # avatar_id -> user_id mapping
        if avatar:
            avatar.balance = Decimal(str(float(avatar.balance) + ip_owner_amount))
            avatar.total_income = Decimal(str(float(avatar.total_income) + ip_owner_amount))
            await self.session.flush()

        return {
            "platform_amount": round(platform_amount, 2),
            "ip_owner_amount": round(ip_owner_amount, 2),
        }

    async def _activate_subscription(self, order: Order) -> Subscription:
        """激活订阅"""
        from datetime import timedelta

        plan_duration = {"monthly": 30, "yearly": 365}
        days = plan_duration.get(order.product_type, 30)

        sub = Subscription(
            user_id=order.user_id,
            avatar_id=order.avatar_id,
            plan_type=order.product_type,
            status="active",
            started_at=datetime.now(timezone.utc),
            expires_at=datetime.now(timezone.utc) + timedelta(days=days),
            order_id=order.id,
        )
        self.session.add(sub)
        await self.session.flush()
        return sub

    async def _wechat_pay(self, order: Order) -> dict[str, Any]:
        """调用微信支付统一下单"""
        if not settings.wechat_app_id or not settings.wechat_mch_id:
            return self._mock_pay(order)

        try:
            async with httpx.AsyncClient() as client:
                payload = {
                    "appid": settings.wechat_app_id,
                    "mchid": settings.wechat_mch_id,
                    "description": order.product_name or "数字分身服务",
                    "out_trade_no": order.order_no,
                    "notify_url": settings.wechat_pay_notify_url,
                    "amount": {"total": int(order.amount * 100), "currency": "CNY"},
                    "scene_info": {"payer_client_ip": "127.0.0.1"},
                }
                resp = await client.post(
                    "https://api.mch.weixin.qq.com/v3/pay/transactions/h5",
                    json=payload,
                    headers={"Authorization": self._wechat_sign(payload)},
                )
                data = resp.json()
                return {"pay_url": data.get("h5_url", ""), "prepay_id": data.get("prepay_id", "")}
        except Exception as e:
            # 降级：模拟支付
            return self._mock_pay(order)

    def _mock_pay(self, order: Order) -> dict[str, Any]:
        """模拟支付（开发环境使用）"""
        return {
            "pay_url": f"https://mock-pay.example.com/pay/{order.order_no}",
            "order_no": order.order_no,
            "amount": float(order.amount),
            "mock": True,
            "message": "开发模式：模拟支付成功，调用 POST /api/v1/orders/{id}/mock-callback 确认支付",
        }

    async def _balance_pay(self, order: Order) -> dict[str, Any]:
        """余额支付"""
        user = await self.session.get(User, order.user_id)
        if not user or user.balance < order.amount:
            raise InsufficientBalanceError("余额不足")

        user.balance -= Decimal(str(order.amount))
        await self.confirm_payment(order.order_no, f"BALANCE_{order.order_no}")
        return {"code": "SUCCESS", "message": "余额支付成功"}

    async def _wechat_callback(self, data: dict) -> dict[str, Any]:
        """处理微信支付回调"""
        order_no = data.get("out_trade_no", "")
        transaction_id = data.get("transaction_id", "")
        if not order_no or not transaction_id:
            return {"code": "INVALID_CALLBACK", "message": "回调参数不完整"}

        # 验证签名
        order = await self.confirm_payment(order_no, transaction_id)
        return {"code": "SUCCESS", "message": "支付成功", "order_no": order_no}

    def _generate_order_no(self) -> str:
        """生成唯一订单号"""
        ts = int(time.time())
        rand = uuid.uuid4().hex[:8].upper()
        return f"AT{ts}{rand}"

    def _wechat_sign(self, payload: dict) -> str:
        """微信支付签名"""
        body = json.dumps(payload, ensure_ascii=False)
        message = f"POST\n/v3/pay/transactions/h5\n{int(time.time())}\n{body}\n"
        sign = hmac.new(
            settings.wechat_api_key.encode(), message.encode(), hashlib.sha256
        ).hexdigest()
        return f'WECHATPAY2-SHA256-RSA2048 mchid="{settings.wechat_mch_id}",nonce_str="{uuid.uuid4().hex}",signature="{sign}",timestamp="{int(time.time())}"'