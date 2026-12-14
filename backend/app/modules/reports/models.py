from sqlalchemy import BigInteger, Column, Date, MetaData, Numeric, String, Table

current_guests_view = Table(
    "view_current_guests",
    MetaData(),
    Column("hotel_name", String(100)),
    Column("room_number", String(20)),
    Column("client_name", String(255)),
    Column("client_phone", String(50)),
    Column("actual_check_in", Date),
    Column("actual_check_out", Date),
)

hotel_load_mat_view = Table(
    "mat_view_hotel_load",
    MetaData(),
    Column("hotel_name", String(100)),
    Column("room_type_name", String(100)),
    Column("total_stays", BigInteger),
    Column("avg_days", Numeric(10, 2)),
    Column("total_days", BigInteger),
)
