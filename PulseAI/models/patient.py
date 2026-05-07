"""患者数据模型"""

from models.database import db


class Patient(db.Model):
    """患者信息表"""

    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(4))
    pulse_type = db.Column(db.String(32))  # 中医脉象分类
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    records = db.relationship("PulseRecord", backref="patient", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "pulse_type": self.pulse_type,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class PulseRecord(db.Model):
    """脉搏波记录表"""

    __tablename__ = "pulse_records"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    signal_data = db.Column(db.Text, nullable=False)  # JSON 序列化的波形数据
    sample_rate = db.Column(db.Integer, default=500)
    duration = db.Column(db.Float)  # 记录时长(秒)
    analysis_result = db.Column(db.Text)  # JSON 分析结果
    recorded_at = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "sample_rate": self.sample_rate,
            "duration": self.duration,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
        }
