from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from ..db import db

if TYPE_CHECKING:
    from .card import Card

class Board(db.Model):
    board_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str]
    owner: Mapped[str]

    cards: Mapped[list["Card"]] = relationship(
        back_populates="board",
        cascade="all, delete-orphan",
    )

    def to_dict(self, with_cards=False):
        board_dict = dict(
            board_id=self.board_id,
            title=self.title,
            owner=self.owner,
        )

        if with_cards:
            board_dict["cards"] = [
                card.to_dict() for card in self.cards
            ]

        return board_dict

    @classmethod
    def from_dict(cls, board_data):
        if "title" not in board_data:
            raise ValueError("Title is required")
        if "owner" not in board_data:
            raise ValueError("Owner is required")

        title = board_data["title"]
        owner = board_data["owner"]

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Title cannot be empty")
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Owner cannot be empty")

        return cls(title=title.strip(), owner=owner.strip())
    