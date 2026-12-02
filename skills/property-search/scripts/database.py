from dataclasses import dataclass
from typing import Any, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

import os
from dotenv import load_dotenv
load_dotenv()

HOST = os.getenv("MYSQL_HOST")
USER = os.getenv('MYSQL_USER')
PASSWORD = os.getenv('MYSQL_PASSWORD')
DATABASE = os.getenv('MYSQL_DATABASE')



@dataclass
class PropertyFilters:
    city: Optional[str] = None
    max_price: Optional[float] = None
    beds: Optional[int] = None
    baths: Optional[float] = None
    sqft: Optional[int] = None
    type: Optional[str] = None
    pool: Optional[Any] = None      
    has_view: Optional[Any] = None


def search_active_listings(
    filters: PropertyFilters,
    page: int = 1,
    limit: int = 10,
) -> list[dict]:
    engine = create_engine(f"mysql+pymysql://{HOST}:{PASSWORD}@{HOST}/{DATABASE}")
    offset = (page - 1) * limit

    sql = """
        SELECT
            L_ListingID, L_DisplayId, L_Address, L_City, L_Zip,
            L_SystemPrice AS price,
            L_Keyword2 AS beds,
            LM_Dec_3 AS baths,
            LM_Int2_3 AS sqft,
            L_Type_ AS type,
            L_Status AS status,
            LMD_MP_Latitude AS lat,
            LMD_MP_Longitude AS lng,
            YearBuilt, AssociationFee, DaysOnMarket,
            PoolPrivateYN, ViewYN, FireplaceYN, PhotoCount,
            LA1_UserFirstName, LA1_UserLastName, LO1_OrganizationName
        FROM rets_property
        WHERE L_Status = 'Active'
    """
    params: dict[str, Any] = {}

    if filters.city:
        sql += " AND L_City = :city"
        params["city"] = filters.city
    if filters.maxPrice:
        sql += " AND L_SystemPrice <= :max_price"
        params["max_price"] = filters.maxPrice
    if filters.beds:
        sql += " AND L_Keyword2 >= :beds"
        params["beds"] = filters.beds
    if filters.baths:
        sql += " AND LM_Dec_3 >= :baths"
        params["baths"] = filters.baths
    if filters.sqft:
        sql += " AND LM_Int2_3 >= :sqft"
        params["sqft"] = filters.sqft
    if filters.type:
        sql += " AND L_Type_ = :type"
        params["type"] = filters.type
    if filters.pool:
        sql += " AND PoolPrivateYN = :pool"
        params["pool"] = filters.pool
    if filters.has_view:
        sql += " AND ViewYN = :has_view"
        params["has_view"] = filters.has_view

    sql += " ORDER BY L_SystemPrice ASC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = offset

    with engine.connect() as conn:
        result = conn.execute(text(sql), params)
        return [dict(row) for row in result.mappings()]