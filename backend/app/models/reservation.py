

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, relationship,mapped_column



from app.database import Base
from app.models.equipment import Equipment
from app.models.lab import Lab
from app.models.user import User


class Reservation(Base):
    __tablename__ = "reservations"
    __table_args__ = {"comment":"预约信息"}
    lab: Mapped[Lab] = relationship()
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"),comment="预约人",nullable=False)
    lab_id:Mapped[int]=mapped_column(ForeignKey("labs.id"),comment="实验室",nullable=False)
    equipment_id:Mapped[int]=mapped_column(ForeignKey("equipments.id"),comment="设备,空表示预约实验室",nullable=True)
    date:Mapped[str]=mapped_column(String(20),comment="预约日期",nullable=False)
    start_time:Mapped[str]=mapped_column(String(20),comment="开始时间",nullable=False)
    end_time:Mapped[str]=mapped_column(String(20),comment="结束时间",nullable=False)
    remark:Mapped[str]=mapped_column(String(255),comment="备注",nullable=True)
    status:Mapped[int]=mapped_column(comment="预约状态，0待审核，1已通过，2不通过，3已取消",default=0,nullable=False)
    user:Mapped[User]=relationship()
    equipment:Mapped[Equipment]=relationship()


