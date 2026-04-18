from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Spec(BaseModel):
    codename: str
    value_text: str | None = None

    @classmethod
    def from_raw(cls, codename: str, value_text) -> "Spec":
        if isinstance(value_text, list):
            value_text = ", ".join(str(v) for v in value_text) if value_text else None
        return cls(codename=codename, value_text=value_text)


class Region(BaseModel):
    id: str | None = None
    name: str | None = None
    slug: str | None = None


class City(BaseModel):
    id: str | None = None
    name: str | None = None
    slug: str | None = None
    region: Region | None = None


class RawListing(BaseModel):
    id: str
    title: str | None = None
    slug: str | None = None
    description: str | None = None
    price: float | None = None
    price_unit: str | None = None
    price_type: str | None = None
    exchange_type: str | None = None
    status: str | None = None
    created_at: str | None = None
    is_from_store: bool = False
    cities: list[City] = Field(default_factory=list)
    specs: list[Spec] = Field(default_factory=list)
    photos_count: int = 0
    user_id: str | None = None
    category_slug: str | None = None
    like_count: int = 0
    scraped_at: datetime = Field(default_factory=datetime.utcnow)
    raw_payload: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_api(cls, item: dict, scraped_at: float) -> "RawListing":
        specs = [
            Spec.from_raw(s["specification"]["codename"], s.get("valueText"))
            for s in (item.get("smallDescription") or [])
            if s.get("specification")
        ]
        cities = [
            City(
                id=c.get("id"),
                name=c.get("name"),
                slug=c.get("slug"),
                region=Region(**c["region"]) if c.get("region") else None,
            )
            for c in (item.get("cities") or [])
        ]
        return cls(
            id=str(item["id"]),
            title=item.get("title"),
            slug=item.get("slug"),
            description=item.get("description"),
            price=item.get("price"),
            price_unit=item.get("priceUnit"),
            price_type=item.get("priceType"),
            exchange_type=item.get("exchangeType"),
            status=item.get("status"),
            created_at=item.get("createdAt"),
            is_from_store=bool(item.get("isFromStore")),
            cities=cities,
            specs=specs,
            photos_count=len(item.get("medias") or []),
            user_id=str(item["user"]["id"]) if item.get("user") else None,
            category_slug=item.get("category", {}).get("slug") if item.get("category") else None,
            like_count=item.get("likeCount") or 0,
            scraped_at=datetime.utcfromtimestamp(scraped_at),
            raw_payload=item,
        )
