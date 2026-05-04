from sqlalchemy import Column, Integer, String, Boolean, Text
from app.database import Base


class Device(Base):
    """
    Represents a network device stored in the DB.

    Columns:
        id             : Primary key
        device_ip      : IP address of the device
        device_details : Free-form text with device metadata
        config_changed : Boolean flag set by batch jobs when config changes
    """

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_ip = Column(String(45), nullable=False, unique=True, index=True)  # supports IPv6
    device_details = Column(Text, nullable=True)
    config_changed = Column(Boolean, default=False, nullable=False)

    def __repr__(self):
        return (
            f"<Device(id={self.id}, ip={self.device_ip}, "
            f"config_changed={self.config_changed})>"
        )
