from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String
from typing import TYPE_CHECKING
from ..db import db

if TYPE_CHECKING:
    from .board import Board


class Card(db.Model):
    card_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    message: Mapped[str] = mapped_column(String(40))
    likes_count: Mapped[int] = mapped_column(default=0)
    image_url: Mapped[str | None] = mapped_column(String, nullable=True)

    board_id: Mapped[int] = mapped_column(
        ForeignKey("board.board_id"),
        nullable=False,
    )

    board: Mapped["Board"] = relationship(back_populates="cards")

    def to_dict(self):
        return dict(
            card_id=self.card_id,
            message=self.message,
            likes_count=self.likes_count,
            board_id=self.board_id,
            image_url=self.image_url
        )

    @classmethod
    def from_dict(cls, card_data):
        if "message" not in card_data:
            raise KeyError("Message is required")

        message = card_data["message"]

        if not isinstance(message, str):
            raise ValueError("Message must be text")

        if message == "":
            raise ValueError("Message cannot be empty")

        if not message.strip():
            raise ValueError("Please enter a valid message")

        message = message.strip()

        if len(message) > 40:
            raise ValueError("Message cannot contain more than 40 characters")

        image_url = card_data.get("image_url")
        if image_url is not None:
            if not isinstance(image_url, str) or not image_url.strip():
                raise ValueError("Image URL must be a non-empty string")
            image_url = image_url.strip()

        new_card = cls(
            message=message,
            board_id=card_data["board_id"],
            likes_count=0,
            image_url=image_url
        )

        return new_card