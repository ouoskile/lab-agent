from datetime import datetime
import json

from langchain_core.tools import tool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.common.exception import BusinessException
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationCreateRequest
from app.services import kb_service, lab_service, equipment_service, reservation_service


def build_tools(db: AsyncSession, current_user: User):
    @tool
    async def search_lab_docs(query: str) -> str:
        """根据用户检索知识库"""
        try:
            return kb_service.search(query) or "没有检索到相关资料"
        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    @tool
    async def list_open_labs(keywords: str = "") -> str:
        """查询开放的实验室"""
        try:
            keywords = keywords.strip() or None
            page = await lab_service.get_lab_page_list(db, page=1, page_size=10, keywords=keywords, status=1)
            row = [{"id": item.id,
                    "name": item.name,
                    "location": item.location,
                    "capacity": item.capacity,
                    "open_time": item.open_time,
                    "close_time": item.close_time, }
                   for item in page.list]
            return json.dumps({"total": page.total, "labs": row}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    @tool
    async def list_lab_equipments(lab_id: int, keywords: str = "") -> str:
        """查询实验室设备列表"""
        try:
            keywords = keywords.strip() or None
            page = await equipment_service.get_equipment_page_list(db, page=1, page_size=10, lab_id=int(lab_id),
                                                                   keywords=keywords)
            row = [{"id": item.id,
                    "name": item.name,
                    "lab_id": item.lab_id,
                    "lab_name": item.lab_name,
                    "spec": item.spec,
                    "quantity": item.quantity,
                    "status": item.status,
                    }
                   for item in page.list]
            return json.dumps({"total": page.total, "equipments": row}, ensure_ascii=False)


        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    @tool
    async def create_lab_reservation(lab_id: int, date: str, start_time: str, end_time: str,
                                     equipment_id: int | None = None, remark: str | None = None) -> str:
        """创建预约单"""
        try:
            data = ReservationCreateRequest(
                lab_id=int(lab_id),
                equipment_id=int(equipment_id) if equipment_id is not None else None,
                date=date, start_time=start_time, end_time=end_time, remark=remark,
            )
            await reservation_service.create_reservation(db,current_user,data)
            return json.dumps({"ok": True, "message": "预约已提交，请等待管理员审核","lab_id":lab_id,"equipment_id":equipment_id,"date":date,"start_time":start_time,"end_time":end_time}, ensure_ascii=False)
        except BusinessException as exc:
            return json.dumps({"ok": False, "error": exc.message}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    @tool
    async def cancel_lab_reservation(reservation_id: int | None = None, lab_id: int | None = None,
                                     date: str | None = None, start_time: str | None = None) -> str:
        """取消本人还没审核通过的预约。知道预约ID就直接传 reservation_id；不知道ID可以传 lab_id/date/start_time 让系统匹配。"""
        try:
            if reservation_id is not None:
                await reservation_service.cancel_reservation(db, current_user, int(reservation_id))
                return json.dumps({"ok": True, "message": "预约已取消", "reservation_id": int(reservation_id)}, ensure_ascii=False)

            stmt = select(Reservation).options(selectinload(Reservation.lab)).where(
                Reservation.user_id == current_user.id,
                Reservation.status == 0,
            )
            if lab_id is not None:
                stmt = stmt.where(Reservation.lab_id == int(lab_id))
            if date:
                stmt = stmt.where(Reservation.date == date)
            if start_time:
                stmt = stmt.where(Reservation.start_time == start_time)
            rows = (await db.scalars(stmt.order_by(Reservation.date, Reservation.start_time))).all()

            if not rows:
                return json.dumps({"ok": False, "error": "没有找到可取消的预约（只有待审核的预约能取消）"}, ensure_ascii=False)
            if len(rows) > 1:
                return json.dumps({
                    "ok": False,
                    "error": "匹配到多条预约，请向用户确认要取消哪一条，再带 reservation_id 调用",
                    "reservations": [{"reservation_id": r.id, "lab_id": r.lab_id,
                                      "lab_name": r.lab.name if r.lab else None, "date": r.date,
                                      "start_time": r.start_time, "end_time": r.end_time} for r in rows],
                }, ensure_ascii=False)

            target = rows[0]
            await reservation_service.cancel_reservation(db, current_user, target.id)
            return json.dumps({"ok": True, "message": "预约已取消", "reservation_id": target.id,
                               "lab_id": target.lab_id, "lab_name": target.lab.name if target.lab else None,
                               "date": target.date, "start_time": target.start_time, "end_time": target.end_time},
                              ensure_ascii=False)
        except BusinessException as exc:
            return json.dumps({"ok": False, "error": exc.message}, ensure_ascii=False)
        except Exception as exc:
            return json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)

    @tool
    def get_today()->str:
        """获得服务器当前返回的日期"""
        return datetime.now().strftime("%Y-%m-%d %H:%M")

    return [
        search_lab_docs,
        list_open_labs,
        list_lab_equipments,
        create_lab_reservation,
        cancel_lab_reservation,
        get_today
    ]